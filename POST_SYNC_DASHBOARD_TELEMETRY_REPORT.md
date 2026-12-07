# Post-Synchronization Dashboard & Telemetry Verification Report (Phase 9)

**Audited Components:** `app/api/routes/{dashboard,predictions,telemetry,simulator}.py`, `app/templates/{overview,ai_insights,history,base,simulator}.html`, `app/core/config.py`, `app/main.py`, `app/database/{models,session,seed}.py`, `app/static/graphs/*`  
**Verification Status:** **`LOCALLY VERIFIED`**

---

## 1. Strict Separation: Offline Historical Research vs. Live CI Telemetry

| Dimension | Offline Historical Benchmark (`v2.0.0`) | Live Application CI Telemetry |
|---|---|---|
| **Data Source** | `app/ml/models/model_metadata.json` (`final-2017-01-25.csv`, `925,897` builds / `948` repos) | SQLAlchemy `PipelineRun`, `ExecutionPlan`, `Prediction`, `Telemetry` (`is_seeded = False`) |
| **Sample-Data Contamination** | Never mixed into live KPIs | `AUTO_SEED_DEMO_RUNS = False` by default; any opt-in seeded rows (`is_seeded = True`) excluded from all live KPIs, charts, predictions, and optimization plans |
| **Displayed Metrics** | Train (`600,857`), Val (`128,755`), Holdout (`128,756`) classifier metrics; Train (`644,153`), Val (`138,033`), Holdout (`138,033`) regressor metrics; Specificity (`94.62%`), FPR (`5.38%`), FNR (`35.68%`), Confusion Matrix (`100,013 / 5,689 / 8,226 / 14,828`), operating thresholds (`0.0726`, `0.3655`, `0.5000`), DOI & SHA-256, 12 verified PNG figures | Total live runs, passed/failed/running counts, `failure_rate_pct`, `optimization_rate_pct`, `avg_duration_sec`, `avg_queue_wait_sec`, comparable measured `actual_time_saved_sec` (separated from 20.0s baseline estimate) |

---

## 2. Mathematical Formula Audit (`app/api/routes/dashboard.py`)

All five live telemetry KPI formulas were audited and unit-tested (`test_dashboard_kpi_failure_rate_and_measured_time_saved_formulas`):

1. **Optimization Rate (`optimization_rate_pct`):**
   $$\frac{\text{planned optimized live runs}}{\text{planned optimized live runs} + \text{planned full-suite fallback live runs}} \times 100$$
2. **Failure Rate (`failure_rate_pct`):**
   $$\frac{\text{failed completed live runs}}{\text{completed terminal live runs (SUCCESS + FAILED)}} \times 100$$
   Returns `None` (renders `—`) when no terminal completed live runs exist; never counts `RUNNING` or seeded rows.
3. **Average Execution Time (`avg_duration_sec`):**
   Mean of `total_duration_sec` across completed live runs (`SUCCESS`/`FAILED`) with `total_duration_sec > 0.0`. Returns `None` (renders `—`) when unmeasured.
4. **Average Wait Time (`avg_queue_wait_sec`):**
   Mean of `(started_at - created_at).total_seconds()` across live runs with valid non-negative runner start timestamps recorded via `POST /api/v1/telemetry/start`. Returns `None` (renders `—`) when unmeasured.
5. **Actual Measured Time Saved (`actual_time_saved_sec`):**
   Computed strictly from comparable completed live runs:
   $$\sum_{r \in \text{completed OPTIMIZED}} \max\!\left(0,\ \overline{D}_{\text{FULL\_SUITE}} - D_r\right)$$
   where $\overline{D}_{\text{FULL\_SUITE}}$ is the mean positive duration of completed live `FULL_SUITE` runs. Returns `None` (renders `—` with explicit *"No comparable measured full-suite + optimized live runs yet"* explanation) whenever either comparable group is absent. Model-estimated savings (`20.0s` baseline) are displayed strictly as a separate secondary note and never presented as measured savings.

---

## 3. Route & Visualization Verification

- All 8 dashboard routes (`/dashboard`, `/dashboard/overview`, `/dashboard/history`, `/dashboard/ai-insights`, `/dashboard/optimization`, `/dashboard/security`, `/dashboard/observability`, `/dashboard/health`, plus `/dashboard/simulator`) return HTTP `200` with valid HTML5.
- `GET /api/v1/predictions/models` returns `loaded: true`, `version: "v2.0.0"`, `risk_threshold: 0.3655`, and complete `provenance_metadata`.
- All 12 data-backed PNG figures in `app/static/graphs/` verified non-empty (`> 8 KB`), valid PNG headers, and embedded in `/dashboard/ai-insights`.
