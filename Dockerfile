# Multi-stage Dockerfile for Autonomous DevOps Platform (v2.0.0 — 925,897-Build ML Registry)
FROM python:3.12-slim AS builder

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

COPY requirements.txt pyproject.toml ./
COPY src ./src
COPY app ./app
COPY sample_app ./sample_app

RUN pip install --upgrade pip && \
    pip install -r requirements.txt && \
    pip install --no-deps .

# Final Runtime Image
FROM python:3.12-slim AS runner

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends curl git ca-certificates && \
    rm -rf /var/lib/apt/lists/* && \
    useradd --create-home --shell /bin/bash appuser

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app:/app/src \
    ENVIRONMENT=production \
    DEBUG=False \
    USE_SQLITE_FALLBACK=False \
    VERSION=2.0.0 \
    MODEL_REGISTRY_PATH=/app/app/ml/models \
    RISK_THRESHOLD=0.3655

COPY --from=builder /usr/local /usr/local
COPY . /app

RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -fsS http://127.0.0.1:8000/api/v1/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
