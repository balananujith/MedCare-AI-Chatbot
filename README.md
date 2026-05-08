# 🏥 MediCare AI — Healthcare Chatbot

A beautiful, privacy-first healthcare chatbot that runs **entirely on your own machine** using [Ollama](https://ollama.com) (local LLM) + Python (Flask) + a polished web UI. No cloud, no API keys, no data leaves your device.

---

## 📋 Table of Contents

- [What You Need](#-what-you-need)
- [Folder Structure](#-folder-structure)
- [Step-by-Step Setup](#-step-by-step-setup)
  - [Step 1 — Install Ollama](#step-1--install-ollama)
  - [Step 2 — Install Python dependencies](#step-2--install-python-dependencies)
  - [Step 3 — Run the app](#step-3--run-the-app)
  - [Step 4 — Open in your browser](#step-4--open-in-your-browser)
- [Choosing a Model](#-choosing-a-model)
- [Environment Variables](#-environment-variables)
- [Troubleshooting](#-troubleshooting)
- [API Reference](#-api-reference)
- [Disclaimer](#%EF%B8%8F-disclaimer)

---

## ✅ What You Need

| Requirement | Version | Notes |
|---|---|---|
| **Python** | 3.9 or newer | Check: `python --version` |
| **pip** | any recent | Comes with Python |
| **Ollama** | latest | Free download at [ollama.com](https://ollama.com/download) |
| **RAM** | 8 GB minimum | 16 GB recommended for best performance |
| A modern browser | Chrome / Firefox / Edge / Safari | — |

---

## 📁 Folder Structure

Your project must look **exactly** like this before running:

```
healthcare_chatbot/
├── app.py              ← Flask backend (main server)
├── requirements.txt    ← Python package list
├── README.md           ← This file
└── static/
    └── index.html      ← Frontend web UI
```

> ⚠️ **Important:** The `static/` folder and `index.html` must be present alongside `app.py`. If `index.html` is missing, the app will show a "Not Found" error.

---

## 🚀 Step-by-Step Setup

### Step 1 — Install Ollama

Ollama runs the AI model locally on your machine. Install it for your OS:

**Linux / macOS:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**
Download and run the installer from [https://ollama.com/download](https://ollama.com/download)

After installing, verify it works:
```bash
ollama --version
```

> **Note:** The app will automatically start Ollama and download the model (`llama3.2`) on first run. You don't need to do anything extra — just install Ollama and let the app handle the rest.

---

### Step 2 — Install Python dependencies

Open a terminal, navigate into the project folder, and run:

```bash
cd healthcare_chatbot
pip install -r requirements.txt
```

This installs:
- `flask` — the web server
- `flask-cors` — handles cross-origin requests
- `requests` — communicates with Ollama

If you prefer a virtual environment (recommended):
```bash
# Create and activate a virtual environment first
python -m venv venv

# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate

# Then install
pip install -r requirements.txt
```

---

### Step 3 — Run the app

Make sure you are inside the `healthcare_chatbot/` folder, then:

```bash
python app.py
```

You should see output like this:

```
╔════════════════════════════════════════╗
║    🏥  MediCare AI — Healthcare Bot   ║
╚════════════════════════════════════════╝
[MediCare] Model : llama3.2
[MediCare] Port  : 5000
[MediCare] URL   : http://localhost:5000
[MediCare] ✓ Ollama already running
[MediCare] ✓ Model 'llama3.2' already present
```

If it's your first time, the model download will start automatically:

```
[MediCare] Pulling model 'llama3.2'… (first-run only, may take a few minutes)
[MediCare] ✓ Model 'llama3.2' ready
```

> ⏳ The first-time model download is ~2 GB and may take 2–10 minutes depending on your internet speed. Subsequent runs are instant.

---

### Step 4 — Open in your browser

Once the server is running, open:

```
http://localhost:5000
```

You should see the MediCare AI chat interface. Start typing your health question!

---

## 🤖 Choosing a Model

The default model is `llama3.2`. You can switch to any Ollama-supported model by setting the `OLLAMA_MODEL` environment variable before running:

```bash
# Use Mistral instead
OLLAMA_MODEL=mistral python app.py

# Use Phi-3 (lightweight, faster)
OLLAMA_MODEL=phi3 python app.py

# On Windows (Command Prompt)
set OLLAMA_MODEL=mistral
python app.py
```

**Recommended models for healthcare use:**

| Model | Size | Speed | Quality |
|---|---|---|---|
| `llama3.2` ⭐ | ~2 GB | Fast | Great |
| `mistral` | ~4 GB | Medium | Very Good |
| `phi3` | ~2 GB | Fastest | Good |
| `llama3.1:8b` | ~5 GB | Medium | Excellent |

To manually pull a model (optional):
```bash
ollama pull mistral
```

---

## ⚙️ Environment Variables

Customise the app without editing code by setting these before running:

| Variable | Default | Description |
|---|---|---|
| `OLLAMA_MODEL` | `llama3.2` | Which AI model to use |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama server address |
| `PORT` | `5000` | Port the Flask app listens on |

**Example — change port to 8080:**
```bash
PORT=8080 python app.py   # macOS/Linux
```
```cmd
set PORT=8080
python app.py             # Windows
```

---

## 🔧 Troubleshooting

### ❌ "Not Found" when opening the browser

The `static/index.html` file is missing or in the wrong place.

**Fix:** Make sure your folder structure matches exactly:
```
healthcare_chatbot/
├── app.py
└── static/
    └── index.html    ← must exist here
```
And run `python app.py` from **inside** the `healthcare_chatbot/` folder.

---

### ❌ "Cannot connect to Ollama"

The app can't reach the Ollama server.

**Fix — check if Ollama is running:**
```bash
ollama list
```
If that fails, start it manually:
```bash
ollama serve
```
Then in a separate terminal, run `python app.py`.

---

### ❌ "Model not found" or slow first response

The model hasn't been downloaded yet.

**Fix — pull it manually:**
```bash
ollama pull llama3.2
```

---

### ❌ ModuleNotFoundError: No module named 'flask'

Python dependencies aren't installed.

**Fix:**
```bash
pip install -r requirements.txt
```

---

### ❌ Port 5000 is already in use

Another app is using port 5000 (common on macOS with AirPlay).

**Fix — use a different port:**
```bash
PORT=8080 python app.py
# Then open: http://localhost:8080
```

---

### ❌ Very slow responses

Large models are slow on CPU. Try a smaller model:
```bash
OLLAMA_MODEL=phi3 python app.py
```
Or check how much RAM is free — models need to fit in memory.

---

## 📡 API Reference

The Flask backend exposes these REST endpoints (useful for debugging):

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Serves the web UI |
| `POST` | `/api/session/new` | Creates a new chat session |
| `POST` | `/api/chat` | Sends a message, returns AI reply |
| `GET` | `/api/history/<session_id>` | Returns full chat history |
| `DELETE` | `/api/clear/<session_id>` | Clears chat history for a session |
| `GET` | `/api/health` | Checks Ollama status and loaded models |

**Quick health check in your browser:**
```
http://localhost:5000/api/health
```

---

## ⚠️ Disclaimer

MediCare AI provides **general health information only**.

- It is **not** a substitute for professional medical advice, diagnosis, or treatment.
- Never ignore or delay seeking medical advice because of something this chatbot said.
- For medical emergencies, call **112** (India) or your local emergency number immediately.
- Always consult a qualified and licensed healthcare professional for any health concerns.
