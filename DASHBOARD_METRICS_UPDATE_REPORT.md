# Dashboard Metrics Integration & Verification Report

**Project:** Autonomous DevOps — AI-Driven CI/CD Pipeline Optimization  
**Destination project:** `CI-CD-PIPELINE`  
**ML benchmark source:** v2.0.0 artifacts and evaluation outputs included in this project archive  
**Scope:** Dashboard KPI accuracy, runner timing instrumentation, ML benchmark presentation, and sample-data separation

## 1. What changed

### Live pipeline KPI cards
- Total pipeline runs, passed/failed/running counts.
- Optimization rate calculated only from runs with explicit `OPTIMIZED` or `FULL_SUITE` decisions.
- Average execution time calculated from completed live runs with positive measured duration.
- Average wait time calculated from the backend run-creation timestamp to the runner's recorded execution-start timestamp.
- Seeded bootstrap scenarios are excluded from live KPI calculations.
- Unmeasured averages render as `—`, not `0.00`, to avoid implying a measurement exists.
- Modeled time saved is explicitly labeled as an estimate based on the configured 20-second baseline.

### Runner wait-time instrumentation
- Added nullable `PipelineRun.started_at`.
- Added idempotent authenticated endpoint: `POST /api/v1/telemetry/start`.
- Updated `scripts/run_optimized_ci.py` to report the runner start immediately before launching the test command.
- Added an additive, idempotent schema compatibility migration in `init_db()` for existing SQLite and PostgreSQL databases.
- Completion duration fallback now uses `started_at` when available.

**Wait-time definition:** `started_at - created_at`. This measures the interval from backend run/plan creation to runner execution start. It includes planning/dispatch delay and should not be described as a pure hosted-runner queue metric.

### Sample-data separation
- Added `PipelineRun.is_seeded`.
- All bootstrap scenario runs are marked as sample data.
- The overview excludes seeded scenarios from live KPIs and charts.
- AI prediction history and optimization-plan views exclude seeded scenarios.
- History labels seeded records as `Sample`.
- The application header distinguishes sample data from database connectivity.

### ML benchmark presentation
The Overview and AI Insights pages now read benchmark values from the model metadata rather than repeating fixed metric literals. Offline evaluation and replay figures are clearly separated from live local pipeline-run telemetry.

## 2. v2.0.0 offline benchmark values displayed

These are the included model/evaluation artifact results, not current local pipeline-run statistics.

| Evaluation | Result |
|---|---:|
| Dataset | 925,897 unique builds / 948 repositories |
| Portable classifier ROC-AUC | 0.8964 |
| Portable classifier PR-AUC | 0.7662 |
| Precision at validation-selected threshold 0.3655 | 72.27% |
| Recall at validation-selected threshold 0.3655 | 64.32% |
| F1 at validation-selected threshold 0.3655 | 0.6806 |
| Accuracy at threshold 0.50 | 89.89% |
| Precision at threshold 0.50 | 81.42% |
| Calibration ECE | 0.61% |
| Portable runtime regressor R² | 0.9209 |
| Runtime regressor MAE | 281.57 seconds |
| Runtime predictions within ±25% | 85.24% |
| Streak-capped replay CI wall-clock savings | 34.22% |
| Replay CI hours saved | 25,663 hours |
| Failures caught immediately or within one build | 99.86% |

The classifier precision/recall/F1 at threshold 0.3655 and accuracy/precision at threshold 0.50 are different operating points; the dashboard labels the threshold to avoid conflating them.

## 3. Uploaded local database snapshot

At initial inspection of the uploaded SQLite database:

- Pipeline runs: **3**
- Status: **3 RUNNING**
- Execution plans: **3 FULL_SUITE**
- Prediction records: **3**
- Telemetry records: **0**
- Completed runs with positive duration: **0**
- Recorded runner-start timestamps: **0**

Therefore, for that database snapshot:
- Live optimization rate is **0.0%** across 3 explicit plan decisions.
- Average execution time is **not yet measurable**.
- Average wait time is **not yet measurable**.
- These fields will populate after completed runner executions and `/telemetry/start` events are recorded.

No benchmark replay figure is substituted for these live database measurements.

## 4. Files changed

- `app/database/models.py`
- `app/database/session.py`
- `app/database/seed.py`
- `app/api/routes/dashboard.py`
- `app/api/routes/telemetry.py`
- `app/optimization/decision_engine.py`
- `scripts/run_optimized_ci.py`
- `app/templates/overview.html`
- `app/templates/ai_insights.html`
- `app/templates/history.html`
- `app/templates/base.html`
- `tests/test_dashboard_and_engine.py`
- `tests/test_security_telemetry_api.py`
- `requirements.txt`
- `pyproject.toml`

## 5. Verification

- Full pytest suite: **154 passed**, 0 failed.
- Python compile check: passed.
- Added tests for live-vs-seeded KPI separation, empty/unmeasured averages, and idempotent runner-start timestamp recording.
- Rendered the Overview route against the uploaded database snapshot: HTTP 200; optimization, average execution, average wait, and offline benchmark sections were all present.
- Ruff lint was not run because Ruff is not installed in the verification environment.
- Tests emitted scikit-learn `InconsistentVersionWarning`: serialized model artifacts were created with scikit-learn 1.9.1, while the verification environment had 1.8.0. The project dependency is pinned to 1.9.1 to match the artifact metadata; rerun tests after installing that version in the target environment.

## 6. Publication and security notes

- This update was prepared from the uploaded project copy.
- No GitHub repository files were pushed or changed by this work.
- The uploaded archive included `.git` and `.env`. The delivery ZIP intentionally excludes `.git`, `.env`, local SQLite databases, and runtime caches. It retains the safe `.env.example` template.
- If `.env` contained real credentials, rotate those credentials before any further sharing or publication. Do not commit `.env`.
