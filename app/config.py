import os
from functools import lru_cache
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer, CrossEncoder

COLLECTION = "financial_chunks_v1"
@lru_cache
def db():
    return QdrantClient(url=os.getenv("QDRANT_URL","http://localhost:6333"),timeout=20)
@lru_cache
def embedder():
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
@lru_cache
def reranker():
    return CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
