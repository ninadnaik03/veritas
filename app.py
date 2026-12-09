"""Vercel ASGI entrypoint for the existing VERITAS application."""
import os
import sys
from pathlib import Path

from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
os.environ.setdefault("HF_HOME", "/tmp/veritas-hf")
os.environ.setdefault("VERITAS_THREADS", "1")

from veritas.api import app  # noqa: E402


@app.middleware("http")
async def bound_public_requests(request: Request, call_next):
    if request.method == "POST":
        try:
            size = int(request.headers.get("content-length", "0"))
        except ValueError:
            size = 0
        if size > 131_072:
            return JSONResponse({"detail": "Request exceeds the 128 KiB public limit"}, status_code=413)
    return await call_next(request)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://ninadnaik.dev"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
