"""Vercel ASGI entrypoint for the existing VERITAS application."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
os.environ.setdefault("HF_HOME", "/tmp/veritas-hf")
os.environ.setdefault("VERITAS_THREADS", "1")

from veritas.api import app  # noqa: E402
