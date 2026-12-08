FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
COPY frontend ./frontend
COPY datasets ./datasets
COPY results ./results
RUN pip install --no-cache-dir .
ENV VERITAS_THREADS=2
EXPOSE 8000
CMD ["uvicorn", "veritas.api:app", "--host", "0.0.0.0", "--port", "8000"]
