.PHONY: setup models run test benchmark report
setup:
	uv sync --extra dev --frozen
models:
	uv run python scripts/download_models.py
run:
	uv run uvicorn veritas.api:app --host 127.0.0.1 --port 8000
test:
	uv run pytest -q
benchmark:
	uv run python -m veritas.benchmark
report:
	uv run python scripts/generate_report.py
	uv run --with reportlab python scripts/render_report_pdf.py
