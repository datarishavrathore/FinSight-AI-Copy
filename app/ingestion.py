import hashlib
import uuid
import pymupdf
from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client.models import PointStruct, VectorParams, Distance
from app.config import db, embedder, COLLECTION

def parse_pdf(raw: bytes, name: str):
    digest = hashlib.sha256(raw).hexdigest()
    splitter = RecursiveCharacterTextSplitter(chunk_size=900,chunk_overlap=150)
    rows=[]
    with pymupdf.open(stream=raw,filetype="pdf") as doc:
        if doc.is_encrypted or len(doc)>200:
            raise ValueError("Encrypted or oversized document")
        for page in doc:
            for i,chunk in enumerate(splitter.split_text(page.get_text()[:100000])):
                rows.append(dict(id=str(uuid.uuid5(uuid.NAMESPACE_URL,f"{digest}:{page.number}:{i}")),document=digest,source=name,page=page.number+1,text=chunk))
                if len(rows)>3000:
                    raise ValueError("Too many chunks")
    if not rows:
        raise ValueError("No extractable text; OCR is not supported")
    return rows

def ingest(raw,name):
    rows=parse_pdf(raw,name)
    client=db()
    if not client.collection_exists(COLLECTION):
        client.create_collection(COLLECTION,vectors_config=VectorParams(size=384,distance=Distance.COSINE))
    for start in range(0,len(rows),64):
        batch=rows[start:start+64]
        vectors=embedder().encode([x["text"] for x in batch],normalize_embeddings=True)
        client.upsert(COLLECTION,points=[PointStruct(id=x["id"],vector=v.tolist(),payload=x) for x,v in zip(batch,vectors)],wait=True)
    return {"document":rows[0]["document"],"chunks":len(rows)}
