import os
import secrets
import logging
import time
from typing import Literal
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Header, Response
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from app.ingestion import ingest
from app.graph import graph
from app.finance import calculate

logging.basicConfig(level=logging.INFO)
log=logging.getLogger("finsight")
app=FastAPI(title="FinSight AI",version="0.1.0")
requests=Counter("finsight_requests_total","HTTP requests",["method","status"])
latency=Histogram("finsight_request_seconds","HTTP latency")
@app.middleware("http")
async def metrics(request,call_next):
    start=time.monotonic()
    response=await call_next(request)
    requests.labels(request.method,str(response.status_code)).inc()
    latency.observe(time.monotonic()-start)
    log.info("method=%s status=%s duration_ms=%d",request.method,response.status_code,(time.monotonic()-start)*1000)
    return response

def auth(x_api_key:str=Header(default="")):
    expected=os.getenv("FINSIGHT_API_KEY","")
    if not expected or not secrets.compare_digest(expected,x_api_key):
        raise HTTPException(401,"Unauthorized")

class Query(BaseModel):
    question:str=Field(min_length=3,max_length=2000)
    document:str=Field(pattern=r"^[a-f0-9]{64}$")
class Calculation(BaseModel):
    operation:Literal["growth_pct","margin_pct","ratio"]
    numerator:str=Field(max_length=40)
    denominator:str=Field(max_length=40)

@app.get("/health")
def health():
    return {"status":"alive"}
@app.get("/metrics",dependencies=[Depends(auth)])
def monitor():
    return Response(generate_latest(),media_type=CONTENT_TYPE_LATEST)
@app.post("/documents",dependencies=[Depends(auth)])
def upload(file:UploadFile=File(...)):
    raw=file.file.read(10*1024*1024+1)
    if len(raw)>10*1024*1024 or not raw.startswith(b"%PDF-"):
        raise HTTPException(400,"Expected PDF up to 10 MB")
    try:
        return ingest(raw,os.path.basename(file.filename or "document.pdf")[:200])
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc
    except Exception:
        log.exception("Ingestion failed")
        raise HTTPException(503,"Document processing failed")
@app.post("/query",dependencies=[Depends(auth)])
def query(body:Query):
    try:
        return graph.invoke(body.model_dump())["answer"]
    except Exception:
        log.exception("Query failed")
        raise HTTPException(503,"Research service unavailable")
@app.post("/calculate",dependencies=[Depends(auth)])
def calc(body:Calculation):
    try:
        return {"value":calculate(body.operation,body.numerator,body.denominator)}
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc
