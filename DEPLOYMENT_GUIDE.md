# Deployment Guide — Autonomous DevOps (`CI-CD-PIPELINE`)

This guide documents reproducible startup, configuration, health verification, Docker, and Kubernetes deployment for the FastAPI + SQLAlchemy + Jinja2 application.

## 1. Local Windows Startup (Development)
```powershell
cd "C:\AI DRIVEN CI_CD OPTIMIZATION\CI-CD-PIPELINE"
python -m pip install -r requirements.txt
python -m pip install --no-deps .
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
- When PostgreSQL is unavailable in `ENVIRONMENT=development` and `USE_SQLITE_FALLBACK=True`, the application explicitly logs a warning and falls back to `sqlite:///<BASE_DIR>/autonomous_devops_local.db`.

## 2. Linux Startup (Development / Production)
```bash
cd /path/to/CI-CD-PIPELINE
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install --no-deps .
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
- Path resolution (`BASE_DIR`, `.env`, ML model registry, AST workspace root) is anchored to the repository root and does not depend on the caller's current working directory.

## 3. Required Production Environment Variables
When `ENVIRONMENT=production`, startup validation fails closed unless all of the following are configured:
- `DEBUG=False`
- `USE_SQLITE_FALLBACK=False`
- `DATABASE_URL=postgresql://<user>:<password>@<host>:5432/<db>` (non-default credentials)
- `SECRET_KEY` (strong random secret, `>= 32` chars)
- `RUNNER_API_KEY` (strong CI runner token, distinct from `ADMIN_API_KEY`)
- `ADMIN_API_KEY` (distinct administrative token for `/api/v1/predictions/train` and privileged routes)
- `GITHUB_WEBHOOK_SECRET` (strong webhook HMAC secret)

## 4. Database Setup & Migrations
- Tables and backward-compatible additive provenance columns (`started_at`, `is_seeded`, `execution_source`, `is_simulated`, `is_test_data`) are initialized safely via `init_db()` on startup without deleting or overwriting existing records.
- SQLite connections enforce `PRAGMA foreign_keys=ON` outside unit-test fixture mode.

## 5. Docker Deployment
```bash
docker build -t autonomous-devops:2.0.0 .
docker compose up -d
```
- Runs as non-root `appuser` with `DEBUG=False`, `USE_SQLITE_FALLBACK=False`, and container `HEALTHCHECK` on `/api/v1/health`.

## 6. Kubernetes Deployment
```bash
kubectl apply -k k8s/
```
- `k8s/deployment.yaml` uses `/api/v1/health` for `livenessProbe` and `/api/v1/ready` for `readinessProbe` (returns `HTTP 503` when database connectivity fails).

## 7. Health Verification & Troubleshooting
- **Liveness:** `curl -fsS http://127.0.0.1:8000/api/v1/health` → `{"status": "HEALTHY", ...}`
- **Readiness:** `curl -fsS http://127.0.0.1:8000/api/v1/ready` → `{"ready": true, "database_status": "CONNECTED", ...}`
- **Dashboard:** `http://127.0.0.1:8000/dashboard/overview` and `/dashboard/ai-insights`
- **Production startup fails immediately:** Check server logs for missing production secrets (`SECRET_KEY`, `RUNNER_API_KEY`, `ADMIN_API_KEY`, `GITHUB_WEBHOOK_SECRET`) or `DEBUG=True` / `USE_SQLITE_FALLBACK=True`.
