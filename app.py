"""
AI Vaidya - Ayurveda Q&A Backend
FastAPI + Groq + In-memory RAG pipeline
"""

import os
import re
import math
from collections import Counter
from typing import List, Optional

import pymupdf
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="AI Vaidya API")

# Allow frontend to call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Groq client ──────────────────────────────────────────────────────────────
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

INDEX_HTML = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")

# ── In-memory store ──────────────────────────────────────────────────────────
chunks: List[str] = []          # text chunks
doc_name: str = ""              # uploaded file name


# ── Helpers ───────────────────────────────────────────────────────────────────

def extract_text_from_pdf(data: bytes) -> str:
    doc = pymupdf.open(stream=data, filetype="pdf")
    return "\n".join(page.get_text() for page in doc)


def chunk_text(text: str, size: int = 500, overlap: int = 100) -> List[str]:
    """Split text into overlapping chunks."""
    words = text.split()
    result = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i: i + size])
        result.append(chunk)
        i += size - overlap
    return result


def tokenize(text: str) -> List[str]:
    return re.findall(r'\b[a-z]{2,}\b', text.lower())


def tfidf_score(query_tokens: List[str], chunk: str, all_chunks: List[str]) -> float:
    """Simple TF-IDF relevance score."""
    chunk_tokens = tokenize(chunk)
    chunk_counter = Counter(chunk_tokens)
    total = len(chunk_tokens) or 1
    score = 0.0
    for token in query_tokens:
        tf = chunk_counter.get(token, 0) / total
        df = sum(1 for c in all_chunks if token in c.lower())
        idf = math.log((len(all_chunks) + 1) / (df + 1)) + 1
        score += tf * idf
    return score


def retrieve_top_chunks(query: str, k: int = 4) -> List[str]:
    if not chunks:
        return []
    q_tokens = tokenize(query)
    scored = [(tfidf_score(q_tokens, c, chunks), c) for c in chunks]
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:k]]


# ── API models ────────────────────────────────────────────────────────────────

class QuestionRequest(BaseModel):
    question: str


class AnswerResponse(BaseModel):
    answer: str
    source_snippet: str
    doc_name: str


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    """Serve the web UI so frontend and API run as one service."""
    return FileResponse(INDEX_HTML)


@app.get("/health")
def health():
    return {"status": "AI Vaidya API running", "doc_loaded": bool(chunks)}


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    global chunks, doc_name

    if not file.filename.endswith((".pdf", ".txt")):
        raise HTTPException(400, "Only PDF or TXT files are supported.")

    data = await file.read()

    if file.filename.endswith(".pdf"):
        text = extract_text_from_pdf(data)
    else:
        text = data.decode("utf-8", errors="ignore")

    if len(text.strip()) < 200:
        raise HTTPException(400, "File appears empty or too short.")

    chunks = chunk_text(text)
    doc_name = file.filename

    return {
        "message": f"Loaded '{doc_name}' — {len(chunks)} chunks created.",
        "chunks": len(chunks),
        "filename": doc_name,
    }


@app.delete("/document")
def remove_document():
    """Forget the uploaded document so a new one can be loaded."""
    global chunks, doc_name
    removed = doc_name
    chunks = []
    doc_name = ""
    return {"message": f"Removed '{removed}'." if removed else "No document was loaded."}


@app.post("/ask", response_model=AnswerResponse)
def ask_question(req: QuestionRequest):
    if not chunks:
        raise HTTPException(400, "No document loaded. Please upload an Ayurveda text first.")

    top_chunks = retrieve_top_chunks(req.question, k=4)
    context = "\n\n---\n\n".join(top_chunks)

    prompt = f"""You are AI Vaidya, an expert Ayurvedic assistant.
Answer the user's question using ONLY the provided Ayurvedic text excerpts below.
If the answer is not in the text, say "This information is not found in the uploaded text."
Be clear, helpful, and cite the relevant concept when possible.

TEXT EXCERPTS:
{context}

QUESTION: {req.question}

ANSWER:"""

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            # gpt-oss models spend tokens on reasoning, so leave headroom
            max_completion_tokens=1500,
            temperature=0.3,
        )
    except Exception as e:
        raise HTTPException(502, f"Groq API error: {e}")

    answer = (response.choices[0].message.content or "").strip()
    snippet = top_chunks[0][:400] + "..." if top_chunks else ""

    return AnswerResponse(answer=answer, source_snippet=snippet, doc_name=doc_name)


@app.get("/status")
def status():
    return {
        "doc_loaded": bool(chunks),
        "doc_name": doc_name,
        "total_chunks": len(chunks),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
