# 🤖 AI Code Generator Assistant

A production-ready AI-powered code generator with a **Streamlit** frontend and **FastAPI** backend, powered by a local **Hugging Face** LLM.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🧠 Local AI Model | Uses `Qwen/Qwen2.5-Coder-0.5B-Instruct` — no API key needed |
| 🌐 5 Languages | Python, JavaScript, Node.js, HTML, CSS |
| 📋 Prompt Templates | Login page, CRUD API, Navbar, Dashboard, Search component |
| 💡 Explain Toggle | Get code + explanation in one click |
| 💾 Download | Download generated code as a file |
| 📋 Copy | Copy generated code to clipboard |
| 🕰️ Chat History | All past prompts and generated code, in-session |
| ⏳ Loading Spinner | Visual feedback during generation |
| 🔴 Error Handling | Graceful errors for connection, timeout, and server issues |
| 🎨 Modern Dark UI | Custom dark theme with gradient accents |

---

## 📁 Project Structure

```
AI_CODE_ASSISTANT/
├── .streamlit/
│   └── config.toml          # Streamlit dark theme settings
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI server + /generate-code endpoint
│   └── model.py             # Hugging Face model loading & inference
├── app.py                   # Streamlit frontend
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.9+**
- **pip**
- Internet connection (only for first run — to download the ~1 GB model)

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the Backend (FastAPI)

Open a terminal in the project root and run:

```bash
uvicorn backend.main:app --reload
```

The API will start at `http://localhost:8000`.  
Health check: `http://localhost:8000/health`

> **Note:** The first request will download the model (~1 GB). This only happens once.

### 3. Start the Frontend (Streamlit)

Open a **second** terminal in the project root and run:

```bash
streamlit run app.py
```

The UI will open automatically in your browser at `http://localhost:8501`.

---

## 🔌 API Reference

### `POST /generate-code`

**Request Body:**
```json
{
  "prompt": "Create a login page with email and password",
  "language": "HTML",
  "explain": false
}
```

**Response:**
```json
{
  "generated_code": "<!DOCTYPE html>..."
}
```

### `GET /health`

Returns `{"status": "ok"}` — useful for readiness checks.

---

## 🛠 Troubleshooting

| Problem | Solution |
|---|---|
| `ConnectionError` in Streamlit | Make sure the FastAPI backend is running first |
| Model download stalls | Check your internet connection; the model is ~1 GB |
| Slow generation on CPU | Expected — GPU accelerates generation significantly |
| `torch` install fails | Use `pip install torch --index-url https://download.pytorch.org/whl/cpu` for CPU-only |
