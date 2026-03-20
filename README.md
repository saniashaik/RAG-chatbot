# ✦ LUMINA — Document Intelligence

> Dive deep into any PDF. Get answers, not hallucinations.

**Live app:** https://rag-chatbot-8oojxsy6ewszebktgxtwcb.streamlit.app

## What it does
Upload a PDF and ask anything about it in plain English.
LUMINA chunks your document, embeds it into a vector store,
and retrieves only the most relevant passages before answering —
so every response is grounded strictly in your document.

## Tech stack
- LangChain — RAG orchestration
- OpenAI GPT-4o-mini — language model
- text-embedding-3-small — document embeddings
- ChromaDB — local vector store (persisted to `./chroma_db`)
- PyPDF — PDF parsing
- Streamlit — web interface

## Architecture
```
PDF → PyPDFLoader → 500-token chunks (50 overlap)
    → text-embedding-3-small → ChromaDB

Question → embed → similarity search (top 4 chunks)
         → GPT-4o-mini + grounded prompt → answer
```

## Files
- `app.py` — Streamlit UI
- `ingest.py` — PDF loading, chunking, and embedding
- `RAG_chain.py` — LangChain retrieval chain
- `requirements.txt` — all dependencies
