# 🌿 AI Vaidya – Ayurveda Intelligence Assistant

An AI-powered Q&A system for Ayurvedic knowledge. Upload any Ayurveda PDF or text, then ask natural-language questions. Answers are generated strictly from your uploaded document using an LLM served by Groq (default: `openai/gpt-oss-20b`).

> 📘 **New to this project?** Start with the step-by-step [Learning Guide](LEARNING.md): how it works, how to run and deploy it, plus YouTube tutorials.

---

## 📁 Project Structure

```
Intelligent-q-a-assistant-for-ayurveda/
├── app.py             # FastAPI server + RAG pipeline (also serves the web UI)
├── index.html         # Web UI, served at /
├── requirements.txt
├── env.example        # Template: copy this to .env
├── .gitignore
└── README.md
```

---

## ⚙️ Setup & Run Locally

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/Intelligent-q-a-assistant-for-ayurveda.git
cd Intelligent-q-a-assistant-for-ayurveda
```

### 2. Set up your Groq API key

> **🔒 IMPORTANT: Never share or commit your actual API key.** `.env` is listed in `.gitignore`.

```bash
cp env.example .env
```

Open `.env` and replace `your_groq_api_key_here` with your real key:
```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxx
```

Get a free key at: https://console.groq.com

Optionally set `GROQ_MODEL` to choose a different Groq model (default: `openai/gpt-oss-20b`).

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
uvicorn app:app --reload
```

Open **http://localhost:8000** in your browser. The same server provides both the web UI and the API.

---

## 🚀 Deploy (Render, Railway, Hugging Face Spaces, etc.)

It runs as a single web service:

- **Build command:** `pip install -r requirements.txt`
- **Start command:** `uvicorn app:app --host 0.0.0.0 --port $PORT`
- **Environment variables:** `GROQ_API_KEY` (required), `GROQ_MODEL` (optional)

> Note: uploaded documents are kept in memory, so they are cleared when the server restarts and are shared by everyone using the same instance.

---

## 🧠 How It Works

1. **Upload** — User uploads a PDF/TXT Ayurveda book
2. **Chunk** — Text is split into overlapping 500-word chunks
3. **Retrieve** — On each question, TF-IDF ranks the most relevant chunks
4. **Generate** — Top 4 chunks are sent to the Groq model as context
5. **Display** — Answer + source snippet shown in the UI

---

## 🧪 Example Questions

- *What are the three doshas in Ayurveda?*
- *How is digestion described in Ayurveda?*
- *Which herbs are useful for cough and cold according to classical texts?*
- *What are the three Gunas?*
- *How does turmeric help in wound healing?*

---

## 🛠 APIs & Libraries Used

| Tool | Purpose |
|------|---------|
| [Groq](https://groq.com) | LLM inference (`openai/gpt-oss-20b` by default), free tier |
| [FastAPI](https://fastapi.tiangolo.com) | Backend REST API |
| [PyMuPDF](https://pymupdf.readthedocs.io) | PDF text extraction |
| [python-dotenv](https://pypi.org/project/python-dotenv/) | Secure env variable loading |
| TF-IDF (built-in) | Semantic chunk retrieval |

---

## 🔭 Future Scope

- Replace TF-IDF with proper vector embeddings (sentence-transformers)
- Add ChromaDB or FAISS for persistent vector storage
- Support multi-document ingestion
- Add Hindi/Sanskrit query support

---

## 📄 License

MIT License
