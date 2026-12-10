import re
from rank_bm25 import BM25Okapi
from app.config import db, embedder, reranker, COLLECTION
from qdrant_client.models import Filter, FieldCondition, MatchValue

def tokens(text):
    return re.findall(r"[a-z0-9]+",text.lower())

def fuse(rankings,k=60):
    scores={}
    for ranking in rankings:
        for i,key in enumerate(dict.fromkeys(ranking),1):
            scores[key]=scores.get(key,0)+1/(k+i)
    return sorted(scores,key=scores.get,reverse=True)

def retrieve(question,document):
    client=db()
    if not client.collection_exists(COLLECTION):
        return []
    filt=Filter(must=[FieldCondition(key="document",match=MatchValue(value=document))])
    dense=client.query_points(COLLECTION,query=embedder().encode(question,normalize_embeddings=True).tolist(),query_filter=filt,limit=20).points
    records,offset=client.scroll(COLLECTION,scroll_filter=filt,limit=3001,with_payload=True,with_vectors=False)
    if offset is not None:
        raise ValueError("Document exceeds lexical retrieval limit")
    rows={str(p.id):p.payload for p in records}
    if not rows:
        return []
    keys=list(rows)
    bm=BM25Okapi([tokens(rows[k]["text"]) or ["empty"] for k in keys])
    sparse=sorted(zip(keys,bm.get_scores(tokens(question))),key=lambda x:x[1],reverse=True)[:20]
    ids=fuse([[str(p.id) for p in dense],[k for k,s in sparse if s>0]])[:24]
    candidates=[rows[k] for k in ids if k in rows]
    if not candidates:
        return []
    scores=reranker().predict([(question,x["text"]) for x in candidates])
    return [x for x,s in sorted(zip(candidates,scores),key=lambda x:x[1],reverse=True)[:5]]
