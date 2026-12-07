# Phase 0 — Read-Only Baseline Audit Report (`POST_IMPROVEMENT_BASELINE_REPORT.md`)

**Project:** Autonomous DevOps: AI-Driven CI/CD Pipeline Optimization  
**Destination Repository:** `https://github.com/nagarjunreddyreddy65-alt/CI-CD-PIPELINE`  
**Audit Date:** `2026-12-07`  
**Audit Mode:** Strictly Read-Only Baseline Inspection (zero existing files modified)

---

## 1. Git Commit, Branches, Remotes & Working-Tree Status

- **Current Active Branch:** `sync/925k-optimization`
- **Current `HEAD` Commit:** `83c3fa192508a0fbdebdb84208da638746b27663`
  - Message: `feat(ml-sync): selective 925k ML sync, CI runtime fixes, dashboard split audit & verification reports`
- **Remote `origin/sync/925k-optimization`:** `83c3fa192508a0fbdebdb84208da638746b27663` *(in sync)*
- **Local `main` & `origin/main`:** `d38387708a2aba9c6f0df2ac001421bc5862fa79` *(untouched)*
- **Preserved Backup Branch (`backup/pre-925k-sync-20261207`):** `c3b0853527406ffc939ae87c81879d377c433c5c` *(untouched)*
- **Configured Remote:** `origin -> https://github.com/nagarjunreddyreddy65-alt/CI-CD-PIPELINE.git`
- **Working-Tree Status:** `0` modified tracked files, `0` staged files; `research/` and `scratch/` remain untracked local archives.
- **Repository Structure (`243` tracked files):**
  - `app/` (`76` files): FastAPI backend, Jinja2 templates, SQLAlchemy ORM, AST dependency analyzer (`app/analysis/`), 21-rule deterministic safety policy (`app/optimization/`), ML wrappers & registry (`app/ml/`), security scanners (`app/security/`), telemetry & anomaly detection (`app/telemetry/`), static graphs (`app/static/graphs/`).
  - `src/cicd_opt/` (`16` files): Authoritative 925,897-build conventional ML pipeline (`data.py`, `features.py`, `splits.py`, `classify.py`, `regress.py`, `replay.py`, `metrics.py`, `plots.py`, `cli.py`, `runtime/{collect,predict,api}.py`).
  - `models/` (`5` files): Certified scikit-learn `1.9.1` `.joblib` artifacts.
  - `reports/` (`18` files): Machine-readable evaluation JSONs, dataset manifest/quality reports, `EVALUATION_REPORT.md`, and 12 PNG figures.
  - `tests/` (`37` files) + `tests_sample_app/` (`7` files): Complete automated test suites.
  - `k8s/` (`7` files), `bridge/` (`14` files), `.github/workflows/ci.yml` (`1` file), `Dockerfile`, `docker-compose.yml`.

---

## 2. Immutable Protected Model & Data Artifact SHA-256 Snapshot

Every protected artifact hash below was freshly computed on `2026-12-07` and MUST remain unchanged after all improvement phases unless explicit user promotion approval is granted:

| Artifact Path | Size (bytes) | SHA-256 Digest |
|---|---:|---|
| `models/failure_portable.joblib` | `2,608,821` | `03e70f806d25dfee3fecab0e7e0681ee383900e08c704b9822fab1b4f1af60cf` |
| `models/duration_portable.joblib` | `2,594,566` | `fd316e39b1e27197894baa247d6c5a69d562042069ba5605666670921dc2363f` |
| `models/failure_full.joblib` | `2,613,226` | `ae0e80dbf669b7ce9cfb3ee4b9f9324592ee37d1434adc46042356e95e5cb368` |
| `models/duration_full.joblib` | `2,608,075` | `55d32e4093f2d34a2abf241716e3da74a5287ea62a74ca69aec6955b69584df5` |
| `models/broken_full.joblib` | `2,612,652` | `c045cf0e95b8914c8bb0b32a329517a222763f7ce9ecbdd5d0a2fb8c0dd3d872` |
| `app/ml/models/failure_predictor.joblib` | `2,610,303` | `d2e72d460f1ed04f3d5e8b6fbfadc2007bc4401dc973945d26f5cdafc66d2918` |
| `app/ml/models/runtime_predictor.joblib` | `2,596,054` | `a81c1fc2904b7389135f8d0278143b713609141672f3f82228726f8a29533989` |
| `app/ml/models/model_metadata.json` | `14,718` | `3924544c5b31705f33b8e026d63cbe68e28c36701c387c263ca13f4a21eea750` |
| `reports/dataset_manifest.json` | `887` | `48b5aa49d6089692fbf37ddd8e5742644283b5fa88f078ea95debbdef03e1e7f` |
| `reports/dataset_quality_report.json` | `14,830` | `8c03e67cf9ea0ff3e8ee06380fe1b08cd556e9e435a415d7d2955cfbe0aa4d41` |
| `reports/classification_results.json` | `30,742` | `f8015a4f33b5e72b25cb40d07a4ecf4a49ef54b60e6b6ee73565ab419ad739a6` |
| `reports/regression_results.json` | `5,572` | `564b9a8d05f50d6fb2cf8bbb75637f4c8bc3babcad9cc22b3f2044deaa4f916c` |
| `reports/replay_results.json` | `63,721` | `c1b7e625ba7135417e3d678b67eed184955b55980f641567f0a86a40f51bb81a` |
| `<LOCAL_DATA_ROOT>/raw/final-2017-01-25.csv.gz` | `264,607,174` | `d04ad99ddfb2220ca8d7e7fdae63820a853d2b4a022705d46550691471fee0dc` *(uncompressed: `3,556,324,060` bytes, SHA-256 `53c609755818de02a016077927e9829d7765e182dd3d3b1cd8c550c7f0ea75ed`)* |

---

## 3. Authoritative Inference Pipeline, Feature Schemas & Thresholds

- **Model Registry Version:** `v2.0.0` (conventional ML only — scikit-learn `1.9.1`).
- **Active Production Models:**
  - Failure Classifier: `HistGradientBoostingClassifier` (`models/failure_portable.joblib`, wrapped in `app/ml/models/failure_predictor.joblib`), `48` `PORTABLE` pre-build features (`47` numeric + `1` categorical `gh_lang` with categories `["go", "java", "python", "ruby"]`), native `NaN` handling, calibrator = `none` (selected on Validation half 2).
  - Duration Regressor: `HistGradientBoostingRegressor(loss="absolute_error")` on `log1p(duration)` (`models/duration_portable.joblib`, wrapped in `app/ml/models/runtime_predictor.joblib`), `48` `PORTABLE` features, training-split p99.9 cap `38,086.89s`.
  - Research Comparison Models: `failure_full.joblib` (`57` `FULL` features), `duration_full.joblib`, `broken_full.joblib` (`passed` vs `failed|errored`).
- **Feature Ordering (`PORTABLE`, 48 features):** Strictly identical across `cicd_opt.features.PORTABLE`, `failure_portable.joblib.feature_names`, `duration_portable.joblib.feature_names`, `app/ml/models/model_metadata.json`, and `cicd_opt.runtime.collect.collect_git_and_history_context()`. Zero `tr_log_*` post-build columns.
- **Validation-Selected Operating Thresholds (Derived Strictly on Validation Second Half `N = 64,378`):**
  - Default Risk Classifier (`val_f1_optimal`): `0.3654808110838715` (`0.3655` display/config default)
  - Bayes Operating Point (`bayes_050`): `0.5000`
  - High-Recall Safety Gate (`val_high_recall_90`): `0.07264934637757159` (`0.0726`)
  - Replay Policy Thresholds (Validation-locked): `safety = 0.07040`, `balanced = 0.07223`, `aggressive = 0.10176`, `fast_path = 0.09339`.

---

## 4. Independently Reproduced Baseline ML Metrics (`VERIFIED`)

All baseline values below were independently reproduced end-to-end from `final-2017-01-25.csv.gz` and the serialized `.joblib` models (documented in `POST_SYNC_INDEPENDENT_ML_VERIFICATION.md`):

- **Dataset:** `3,881,992` raw job rows -> `925,897` unique builds across `948` repositories (`0` conflicting job statuses, `0` duplicate `tr_build_id`, `0` cross-split overlap).
- **Failure Classifier (`models/failure_portable.joblib`, Chronological Splits: Train `600,857`, Val `128,755`, Holdout `128,756`):**
  - Holdout at `τ = 0.365481`: **ROC-AUC `0.8964`**, **PR-AUC `0.7662`**, **Accuracy `89.19%`**, **Precision `72.27%`**, **Recall `64.32%`**, **F1 `0.6806`**, **Specificity `94.62%`**, **FPR `5.38%`**, **FNR `35.68%`**, **ECE `0.61%`**, **Confusion Matrix: `TN=100,013, FP=5,689, FN=8,226, TP=14,828`**.
  - Holdout at `τ = 0.5000`: Accuracy `89.89%`, Precision `81.42%`, Recall `56.40%`, F1 `0.6664`.
  - Holdout at `τ = 0.072649`: Recall `91.14%`, Precision `33.55%`, F1 `0.4904`, Specificity `60.63%`.
  - Leave-Projects-Out (`190` unseen repos, `N = 166,796`, `τ = 0.50`, `HGB Full`): ROC-AUC `0.8910`, PR-AUC `0.7473`, Accuracy `89.66%`, Recall `53.90%`.
- **Duration Regressor (`models/duration_portable.joblib`, Splits: Train `644,153`, Val `138,033`, Holdout `138,033`):**
  - Holdout: **`R² = 0.9209`**, **`MAE = 281.57s`**, **`Median AE = 56.27s`**, **`RMSE = 1,046.81s`**, **Within `±10%`: `60.08%`**, **Within `±25%`: `85.24%`**.
- **Offline CI Optimization Replay (`N = 128,755`, `74,993.3` CI hours):**
  - Streak-capped online (`max_skips=3`): `34.22%` time saved (`25,663h`), `88.96%` caught immediately, `99.86%` caught immediately or `<= 1` build.

---

## 5. Current Test, CI/CD, Security & Deployment Baseline

- **Automated Tests (`LOCALLY VERIFIED`):** `python -m pytest -q` -> **`289 passed, 0 failed, 0 skipped`** (`78.09s`, `0` scikit-learn version warnings).
- **Remote GitHub Actions (`REMOTELY VERIFIED`):** Run [`#47889941736`](https://github.com/nagarjunreddyreddy65-alt/CI-CD-PIPELINE/actions/runs/47889941736) on `sync/925k-optimization` (`83c3fa1`) -> **`completed / success`** across all 3 jobs (`Fast Smoke, Security & ML Risk Gate`, `Heavy Integration & Full Test Matrix`, `Record Outcome & Persist CI History`) with 2 uploaded artifacts (`ml-risk-decision-47889941736`, `ci-build-history-47889941736`).
- **Static Quality & Security (`LOCALLY VERIFIED`):** `ruff check` (`0` errors), `compileall` (`0` errors), `bandit -r app -ll` (`0` High/Medium), `bandit -r src -lll` (`0` High; `7` Medium `B301` offline local-pickle reads), `pip-audit` (`0` known vulnerabilities), Python secret scan (`0` secrets). `gitleaks` CLI binary not installed locally (`UNVERIFIED`).
- **Deployment Config (`STATIC ONLY`):** `docker compose config --quiet` (`exit 0`) and `kubectl kustomize k8s` (`exit 0`, 208 lines). Live Docker container build/run, PostgreSQL container, and Kubernetes apply are **`UNVERIFIED`** (Docker Desktop & local cluster offline).

---

## 6. Current Local Database & Dashboard Audit Findings (Critical Phase 0 Observations)

Read-only inspection of `autonomous_devops_local.db` (`mode=ro`) and `app/api/routes/{dashboard,simulator,telemetry}.py` uncovered **4 concrete operational gaps** to address in Phase 4 without touching any ML model:

1. **Test-Generated / Simulator Contamination in Local DB:** `autonomous_devops_local.db` currently contains `194` `pipeline_runs` (`is_seeded=0` for all `194`), including test-generated workflows (`'Active Heavy Test Suite'`, `'Long Running Test Job'`, `83` `ABORTED`, `260` repositories) and `0` rows with `started_at IS NOT NULL`. Furthermore, `POST /api/v1/simulator/run` currently persists simulated runs into `pipeline_runs` without an `is_simulated` flag, risking conflation with genuine live CI runs.
2. **Missing Required Operational KPIs on Dashboard:** `compute_dashboard_aggregations()` computes `total_runs`, `successful_runs`, `failed_runs`, `failure_rate_pct`, `optimization_rate_pct`, `fallback_rate_pct`, `avg_duration_sec`, `avg_queue_wait_sec`, `actual_time_saved_sec`, and `estimated_time_saved_sec`, but does **not yet** aggregate and expose:
   - `avg_prediction_confidence` (from live `Prediction` records)
   - `avg_duration_prediction_error_sec` / `duration_prediction_mae_sec` (comparing predicted vs actual measured duration on completed live runs)
   - `safety_fallback_count` (explicit count of safety-rule-triggered fallbacks)
   - `is_simulated` / `is_test_record` exclusion filters.
3. **Duplicate Telemetry Protection (`POST /api/v1/telemetry/record`):** Needs explicit audit & idempotency guard so repeated runner telemetry callbacks for the same `pipeline_run_id` do not create duplicate `Telemetry` rows.
4. **Unquantified Deep Error Slices (Phases 1, 2, 5):** False-negative/false-positive clustering by build-history size, repository size, and chronological period, PSI/KS feature-drift quantification, validation-only multi-threshold operational trade-off curves, and duration error stratification across short/medium/long/extreme builds have not yet been computed and documented in dedicated reports.

---

## 7. Prioritized Phase 1–7 Implementation Plan (Awaiting Your Approval)

| Priority | Phase | Classification | Proposed Action (Zero Production Model Changes) |
|---|---|---|---|
| **P1** | **Phase 1** | *Experimental ML Diagnostics* | Run read-only FN/FP deep-dive on `failure_portable.joblib` across history-size buckets (`0`, `1–5`, `6–20`, `21–100`, `>100`), repository size, chronological quarters, and feature groups; perform validation-only multi-threshold sensitivity analysis (`0.05`–`0.70`); deliver `FAILURE_PREDICTION_IMPROVEMENT_REPORT.md` (strictly preserving production models). |
| **P1** | **Phase 2** | *Generalization & Drift Audit* | Run read-only LOPO (`190` unseen repos) + chronological drift + PSI/KS feature distribution shift + missingness/outlier/leakage audit; deliver `DATASET_ROBUSTNESS_AND_GENERALIZATION_REPORT.md`. |
| **P1** | **Phase 5** | *ML Reliability Analysis* | Stratify `duration_portable.joblib` errors by short (`<120s`), medium (`120–1200s`), long (`1200–6000s`), and extreme (`>6000s`) builds, repo, history size, and quarter; report MAE, MedAE, RMSE, `R²`, MAPE, `±10%`, `±25%`, `±50%`; deliver `DURATION_PREDICTION_RELIABILITY_REPORT.md`. |
| **P2** | **Phase 4** | *Critical Bug Fix & Observability* | Add additive `is_simulated` / `is_test_record` separation (backward-compatible schema migration in `init_db()`), exclude simulated/test/seeded/incomplete runs from live KPIs, prevent duplicate `Telemetry` records per `pipeline_run_id`, and expose all 14 required KPIs (adding `avg_prediction_confidence`, `avg_duration_prediction_error_sec`, `safety_fallback_count`, `full_suite_rate_pct`) in `dashboard.py` & `overview.html`; deliver `DASHBOARD_TELEMETRY_ACCURACY_REPORT.md`. |
| **P2** | **Phase 3** | *Reliability & Live CI Validation* | Audit all 10 CI lifecycle stages, run controlled local A/B comparison (Full-Suite vs. AST+ML Optimized execution on equivalent commits/environment measuring actual duration, wait time, test counts, missed failures, and false-positive overhead), verify remote history artifact survival; deliver `LIVE_CICD_VALIDATION_REPORT.md`. |
| **P2** | **Phase 6** | *Security & Deployment Audit* | Re-run Bandit, `pip-audit`, verified secret scanner, auth/SQLi/migration/health/fallback checks, Docker/Compose/K8s static validation (honestly marking offline runtimes `UNVERIFIED`); deliver `SECURITY_AND_DEPLOYMENT_VERIFICATION_REPORT.md`. |
| **P2** | **Phase 7** | *Regression Protection* | Add dedicated tests for all 12 Phase 7 edge cases (insufficient history, missing features, corrupted history, new repo/branch, repeated workflows, failed pipelines, duplicate telemetry, invalid timestamps, safety overrides, model load failure, prediction fallback); run full pytest suite and verify all protected SHA-256 hashes remain identical; deliver `POST_IMPROVEMENT_TEST_REPORT.md` & `FINAL_PROJECT_STRENGTHENING_REPORT.md`. |
