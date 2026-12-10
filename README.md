# FinSight AI
Financial document intelligence | Hybrid RAG | LangGraph | Qdrant | FastAPI

A production-oriented single-workspace reference implementation, not a certified production system.

## Architecture
```mermaid
flowchart TD
 A[Financial PDF] --> B[PyMuPDF and chunking]
 B --> C[SentenceTransformer and Qdrant]
 C --> D[Dense retrieval and BM25]
 D --> E[RRF and cross encoder]
 E --> F[LangGraph research and generation]
 F --> G[Verbatim quote verification]
 G --> H[FastAPI and Streamlit]
```

## Quick start
Copy .env.example to .env, set a strong random FINSIGHT_API_KEY and your own OPENAI_API_KEY. Never commit secrets.
```bash
docker compose up --build
```
Open http://localhost:8501 and enter the workspace key. Upload a public annual report PDF and ask a question. API docs: http://localhost:8000/docs. First request downloads embedding and reranking models. OpenAI calls may incur charges.

## Features
Page-level evidence, deterministic document IDs, bounded PDF parsing, document-filtered hybrid retrieval, RRF, cross-encoder ranking, structured LLM claims, exact quote checks, Decimal financial calculator endpoint, API-key authentication, request metrics, containerized services and automated tests.

## Tests
```bash
pip install -r requirements.txt
python -m pytest -q
```
Tests do not require OpenAI or model downloads. Live integration, retrieval quality, semantic faithfulness, security and load testing remain required. See docs/production.md. No financial advice or automated trading. No live deployment.
