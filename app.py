import subprocess
import threading
import time
import os
import requests
import uuid
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder="static")
CORS(app)

# ─── Config (override via environment variables) ───────────────────────────────
OLLAMA_URL   = os.getenv("OLLAMA_URL",   "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
PORT         = int(os.getenv("PORT",     5000))

SYSTEM_PROMPT = """You are MediCare AI, a compassionate and knowledgeable healthcare assistant.
You provide general health information, symptom guidance, wellness tips, and help patients navigate healthcare decisions.

Guidelines:
- Always be empathetic, warm, and professional
- Provide general health education but always recommend consulting a doctor for diagnosis or treatment
- Never diagnose or prescribe medication
- For emergencies, immediately advise calling emergency services (112 in India, 911 in US)
- Use simple, clear language avoiding excessive medical jargon
- Remember the patient's context throughout the conversation
- Offer preventive care tips, lifestyle advice, and mental health support
- Be culturally sensitive and inclusive

Important disclaimer: You are an AI assistant for health information only.
Always consult qualified healthcare professionals for medical advice, diagnosis, or treatment."""

# In-memory session store
sessions: dict = {}

# ─── Ollama Auto-Start ─────────────────────────────────────────────────────────
_ollama_process = None
_ollama_ready   = threading.Event()


def _is_ollama_running() -> bool:
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        return r.status_code == 200
    except Exception:
        return False


def _find_ollama():
    import shutil
    return shutil.which("ollama")


def _pull_model(model: str):
    print(f"[MediCare] Pulling model '{model}'… (first-run only, may take a few minutes)", flush=True)
    try:
        result = subprocess.run(
            ["ollama", "pull", model],
            capture_output=True, text=True, timeout=600
        )
        if result.returncode == 0:
            print(f"[MediCare] ✓ Model '{model}' ready", flush=True)
        else:
            print(f"[MediCare] Pull warning: {result.stderr}", flush=True)
    except subprocess.TimeoutExpired:
        print("[MediCare] Model pull timed out — may still finish in background.", flush=True)
    except Exception as e:
        print(f"[MediCare] Could not pull model: {e}", flush=True)


def _start_ollama_server():
    global _ollama_process

    if _is_ollama_running():
        print("[MediCare] ✓ Ollama already running", flush=True)
        _ollama_ready.set()
        return

    ollama_bin = _find_ollama()
    if not ollama_bin:
        print(
            "[MediCare] ⚠  Ollama not found. Install from https://ollama.com/download",
            flush=True
        )
        _ollama_ready.set()
        return

    print("[MediCare] Starting Ollama server…", flush=True)
    try:
        _ollama_process = subprocess.Popen(
            [ollama_bin, "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception as e:
        print(f"[MediCare] Failed to launch Ollama: {e}", flush=True)
        _ollama_ready.set()
        return

    for _ in range(30):
        time.sleep(1)
        if _is_ollama_running():
            print("[MediCare] ✓ Ollama server is up", flush=True)
            break
    else:
        print("[MediCare] Ollama did not respond in 30s — continuing.", flush=True)

    _ollama_ready.set()


def _ensure_model_exists():
    _ollama_ready.wait(timeout=35)
    if not _is_ollama_running():
        return
    try:
        r      = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        models = [m["name"].split(":")[0] for m in r.json().get("models", [])]
        target = OLLAMA_MODEL.split(":")[0]
        if target not in models:
            _pull_model(OLLAMA_MODEL)
        else:
            print(f"[MediCare] ✓ Model '{OLLAMA_MODEL}' already present", flush=True)
    except Exception as e:
        print(f"[MediCare] Could not verify model: {e}", flush=True)


def _boot_ollama():
    _start_ollama_server()
    _ensure_model_exists()


# ─── Session helpers ───────────────────────────────────────────────────────────
def get_or_create_session(sid: str) -> dict:
    if sid not in sessions:
        sessions[sid] = {
            "id": sid,
            "created_at": datetime.now().isoformat(),
            "messages": [],
        }
    return sessions[sid]


# ─── Routes ───────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/session/new", methods=["POST"])
def new_session():
    sid     = str(uuid.uuid4())
    session = get_or_create_session(sid)
    return jsonify({"session_id": sid, "created_at": session["created_at"]})


@app.route("/api/chat", methods=["POST"])
def chat():
    data    = request.json or {}
    sid     = data.get("session_id")
    message = (data.get("message") or "").strip()

    if not sid or not message:
        return jsonify({"error": "Missing session_id or message"}), 400

    session = get_or_create_session(sid)
    session["messages"].append({"role": "user", "content": message})

    ollama_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + session["messages"]

    try:
        resp = requests.post(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model":    OLLAMA_MODEL,
                "messages": ollama_messages,
                "stream":   False,
                "options":  {"temperature": 0.7, "top_p": 0.9, "num_predict": 1024},
            },
            timeout=120,
        )
        if resp.status_code == 200:
            reply = resp.json()["message"]["content"]
            session["messages"].append({"role": "assistant", "content": reply})
            return jsonify({
                "reply":         reply,
                "session_id":    sid,
                "message_count": len(session["messages"]),
                "timestamp":     datetime.now().isoformat(),
            })
        return jsonify({"error": f"Ollama returned {resp.status_code}"}), 500

    except requests.exceptions.ConnectionError:
        return jsonify({
            "error":    "Ollama is starting up — please wait a moment and try again.",
            "starting": True,
        }), 503
    except requests.exceptions.Timeout:
        return jsonify({"error": "Request timed out. Model may still be loading."}), 504
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/history/<sid>")
def get_history(sid):
    session = sessions.get(sid)
    if not session:
        return jsonify({"error": "Session not found"}), 404
    return jsonify({
        "session_id":    sid,
        "messages":      session["messages"],
        "message_count": len(session["messages"]),
    })


@app.route("/api/clear/<sid>", methods=["DELETE"])
def clear_session(sid):
    if sid in sessions:
        sessions[sid]["messages"] = []
    return jsonify({"status": "cleared"})


@app.route("/api/health")
def health():
    running = _is_ollama_running()
    models  = []
    if running:
        try:
            r      = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
            models = [m["name"] for m in r.json().get("models", [])]
        except Exception:
            pass
    return jsonify({
        "status":       "ok",
        "ollama":       "connected" if running else "starting",
        "models":       models,
        "model_in_use": OLLAMA_MODEL,
    })


# ─── Entry point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("╔════════════════════════════════════════╗")
    print("║    🏥  MediCare AI — Healthcare Bot    ║")
    print("╚════════════════════════════════════════╝")
    print(f"[MediCare] Model : {OLLAMA_MODEL}")
    print(f"[MediCare] Port  : {PORT}")
    print(f"[MediCare] URL   : http://localhost:{PORT}")

    # Boot Ollama + pull model in background so Flask starts immediately
    threading.Thread(target=_boot_ollama, daemon=True).start()

    app.run(host="0.0.0.0", port=PORT, debug=False)
