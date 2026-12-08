"""Single-process API and static research interface."""
import json
import threading
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from .benchmark import RESULTS
from .engine import verify
from .models import EMBED_MODEL, NLI_MODEL, load_models
from .schemas import BatchRequest, Config, VerifyRequest

app = FastAPI(title="VERITAS", version="0.1.0")
LOCK = threading.BoundedSemaphore(1)
ROOT = Path(__file__).resolve().parents[2]


@app.get("/health")
def health():
    return {"status": "ok", "models_loaded": load_models.cache_info().currsize > 0}


@app.get("/api/v1/config")
def config():
    return {"defaults": Config().model_dump(), "embedding_model": EMBED_MODEL, "nli_model": NLI_MODEL}


@app.post("/api/v1/verify")
def verify_one(request: VerifyRequest):
    if not LOCK.acquire(timeout=30):
        raise HTTPException(503, "Verifier busy; retry shortly")
    try:
        return verify(request)
    finally:
        LOCK.release()


@app.post("/api/v1/verify/batch")
def verify_batch(request: BatchRequest):
    if not LOCK.acquire(timeout=30):
        raise HTTPException(503, "Verifier busy; retry shortly")
    try:
        return {"results": [verify(item) for item in request.items]}
    finally:
        LOCK.release()


@app.get("/api/v1/examples")
def examples():
    return [
        {"name": "Revenue mismatch", "response_id": "example-revenue", "response": "Acme reported revenue of 18 million euros in 2025.",
         "sources": [{"id": "annual", "title": "Annual report", "text": "Acme reported revenue of 8 million euros in 2025."}]},
        {"name": "Supported launch", "response_id": "example-launch", "response": "Orion launched the Atlas product in 2023.",
         "sources": [{"id": "release", "title": "Release note", "text": "Orion launched the Atlas product in 2023."}]},
        {"name": "Missing office evidence", "response_id": "example-office", "response": "Acme opened an office in Japan.",
         "sources": [{"id": "annual", "text": "Acme reported revenue of 8 million euros in 2025."}]},
    ]


@app.get("/api/v1/benchmark/summary")
def benchmark_summary():
    p = RESULTS / "summary.json"
    if not p.exists():
        raise HTTPException(404, "Benchmark has not been run")
    return json.loads(p.read_text(encoding="utf-8"))


@app.get("/api/v1/benchmark/results")
def benchmark_results():
    p = RESULTS / "full_predictions.jsonl"
    if not p.exists():
        raise HTTPException(404, "Benchmark has not been run")
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines()]


@app.get("/api/v1/benchmark/failures")
def benchmark_failures():
    return [r for r in benchmark_results() if r["gold"] != r["prediction"]]


@app.get("/api/v1/benchmark/analysis")
def benchmark_analysis():
    p = RESULTS / "analysis.json"
    if not p.exists():
        raise HTTPException(404, "Analysis has not been run")
    return json.loads(p.read_text(encoding="utf-8"))


@app.get("/api/v1/benchmark/confirmation/summary")
def confirmation_summary():
    p = RESULTS / "confirmation" / "summary.json"
    if not p.exists():
        raise HTTPException(404, "Confirmation evaluation has not been run")
    return json.loads(p.read_text(encoding="utf-8"))


@app.get("/api/v1/benchmark/confirmation/results")
def confirmation_results():
    p = RESULTS / "confirmation" / "full_predictions.jsonl"
    if not p.exists():
        raise HTTPException(404, "Confirmation evaluation has not been run")
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines()]


@app.get("/api/v1/benchmark/hardening/summary")
def hardening_summary():
    p = RESULTS / "hardening" / "summary.json"
    if not p.exists():
        raise HTTPException(404, "Hardening evaluation has not been run")
    return json.loads(p.read_text(encoding="utf-8"))


@app.get("/api/v1/benchmark/hardening/results")
def hardening_results():
    p = RESULTS / "hardening" / "full_predictions.jsonl"
    if not p.exists():
        raise HTTPException(404, "Hardening evaluation has not been run")
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines()]


@app.get("/")
def index():
    return FileResponse(ROOT / "frontend" / "index.html")


@app.get("/app.js")
def script():
    return FileResponse(ROOT / "frontend" / "app.js")


@app.get("/style.css")
def style():
    return FileResponse(ROOT / "frontend" / "style.css")
