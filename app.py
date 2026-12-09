"""Vercel ASGI entrypoint for the existing VERITAS application."""
import os
import sys
from pathlib import Path

from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse, Response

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


@app.get("/robots.txt", include_in_schema=False)
def robots():
    return PlainTextResponse("User-agent: *\nAllow: /\nSitemap: https://veritas-live-ninadnaik03s-projects.vercel.app/sitemap.xml\n")


@app.get("/sitemap.xml", include_in_schema=False)
def sitemap():
    return Response("<?xml version=\"1.0\" encoding=\"UTF-8\"?><urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\"><url><loc>https://veritas-live-ninadnaik03s-projects.vercel.app/</loc></url></urlset>", media_type="application/xml")
