# Selective ML, Dataset, and Application Synchronization Report

**Project:** Autonomous DevOps — An ML-Driven Approach for Intelligent CI/CD Pipeline Optimization  
**Target Synchronization Branch:** `sync/925k-optimization`  
**Audit & Verification Timestamp:** `2026-12-07 UTC`

---

## 1. Source Repository URL, Branch, and Commit Hash

- **Source Repository (`SOURCE`):** `https://github.com/nagarjunreddyreddy65-alt/CI-CD-OPTIMIZATION`
- **Source Branch:** `main`
- **Source Latest Commit (`HEAD`):** `4a501c203ca1f372109c9154d8aa3ab6169d3d65` (`141` tracked files; audited read-only without modifying source).

---

## 2. Destination Repository URL, Branch, and Commit Hash

- **Destination Repository (`DESTINATION`):** `https://github.com/nagarjunreddyreddy65-alt/CI-CD-PIPELINE`
- **Pre-Sync Backup Branch:** `backup/pre-925k-sync-20261207` @ `c3b0853527406ffc939ae87c81879d377c433c5c` (`179` tracked files; full filesystem backup also stored outside repository).
- **Destination `main` / `origin/main` Commit:** `d38387708a2aba9c6f0df2ac001421bc5862fa79` (`194` tracked files; preserved unmodified).
- **Active Synchronization Branch:** `sync/925k-optimization` (branched from `d38387708a2aba9c6f0df2ac001421bc5862fa79`, restoring unintentionally deleted/overwritten destination files from `c3b0853527406ffc939ae87c81879d377c433c5c` while selectively hardening the 7 authorized areas).

---

## 3. Synchronization Manifest Summary

Complete file-by-file classifications are recorded in [`SELECTIVE_ML_SYNCHRONIZATION_MANIFEST.md`](./SELECTIVE_ML_SYNCHRONIZATION_MANIFEST.md) across `246` audited paths:

| Classification | Count | Scope Summary |
|---|---:|---|
| **`ADD`** | 62 | `src/cicd_opt/*` conventional ML package, 5 `models/*.joblib` artifacts, `reports/*.json` & `reports/EVALUATION_REPORT.md`, 12 verified figures in `reports/figures/` & `app/static/graphs/`, `scripts/sync_model_registry.py`, `scripts/verify_travistorrent_925k.py`, `scripts/generate_925k_evaluation_graphs.py`, `app/api/routes/simulator.py`, `app/templates/simulator.html`, `tests/test_925k_selective_sync.py`, and manifest/report deliverables |
| **`UPDATE`** | 48 | `app/ml/*` (`v2.0.0` portable HGB wrappers + adaptive small-sample leaf sizing), `app/ml/models/*` (SHA-256 provenance & Train/Val/Holdout metadata), `app/core/config.py` & `app/main.py` (`AUTO_SEED_DEMO_RUNS=False`), `app/api/routes/{dashboard,predictions,telemetry}.py`, `app/templates/{overview,ai_insights,history,base}.html`, `Dockerfile`, `docker-compose.yml`, `.env.example`, `pyproject.toml`, `requirements.txt`, and `v2.0.0`-aligned destination test suites |
| **`KEEP`** | 111 | Destination AST dependency mapper (`app/analysis/*`), 21-rule deterministic safety policy (`app/optimization/*`), security scanners (`app/security/*`), telemetry/anomaly correlation (`app/telemetry/*`), Alembic migrations, `sample_app/*`, `tests_sample_app/*`, restored `bridge/base/*` Compose Bridge manifests, restored workflow demo guides & benchmark scripts, restored destination test suites, and local `research/` historical experiments |
| **`EXCLUDE`** | 25 | 3.56 GB raw TravisTorrent CSV archive (`.csv` / `.csv.gz`), `.env` secrets, local runtime SQLite `*.db` files, intermediate `data/*.pkl`, `scratch/`, obsolete v1.0 3,809-build DSpace model binaries (`travistorrent_*_predictor.joblib`), and superseded root DSpace claim reports (all archived safely in `backup/pre-925k-sync-20261207`) |

---

## 4. Dataset Source, Version, File Sizes, and Checksums

- **Authoritative Dataset:** TravisTorrent (`final-2017-01-25` official release)
- **Official Source & DOI:** `https://figshare.com/articles/dataset/TravisTorrent/19314170` (`DOI: 10.6084/m9.figshare.19314170`)
- **Verified Local Archive:** `final-2017-01-25.csv.gz` (resolved dynamically via `TRAVISTORRENT_RAW_CSV` / portable discovery in `src/cicd_opt/config.py` without hardcoded machine paths)
  - **Compressed Size:** `264,607,174` bytes (`252.35 MiB`)
  - **Compressed SHA-256:** `d04ad99ddfb2220ca8d7e7fdae63820a853d2b4a022705d46550691471fee0dc`
  - **Uncompressed Stream Size:** `3,556,324,060` bytes (`3.312 GiB`)
  - **Uncompressed Stream SHA-256:** `53c609755818de02a016077927e9829d7765e182dd3d3b1cd8c550c7f0ea75ed` (**100% byte-for-byte match** against `reports/dataset_manifest.json` and official release)
- **Preserved Legacy Dataset:** Prior 3,809-build DSpace subset preserved separately outside active production registry (`legacy_dspace_3809/`) for historical comparison only; never mixed into `v2.0.0` training or evaluation.

---

## 5. Dataset Verification Findings

Independent full-stream forensic verification via `python scripts/verify_travistorrent_925k.py` (output saved in [`reports/dataset_quality_report.json`](./reports/dataset_quality_report.json)) confirmed:

- **Raw Job Rows:** `3,881,992`
- **Unique Aggregated Builds (`tr_build_id`):** `925,897` (mean `4.1927` jobs/build)
- **Conflicting Job-Status Builds:** `0` (build status and build duration are invariant across job rows of the same `tr_build_id`)
- **Duplicate `tr_build_id` After Collapse:** `0`
- **Unparseable `gh_build_started_at` Timestamps:** `0`
- **Unique Repositories (`gh_project_name`):** `948` (`min = 1`, `p25 = 158`, `median = 489`, `mean = 976.68`, `p75 = 1,233.5`, `p95 = 3,130.6`, `max = 17,170` builds/repo)
- **Chronological Span (UTC):** `2011-04-16 11:24:39+00:00` to `2016-08-31 23:59:27+00:00`

---

## 6. Data Quality Metrics, Missingness, Duplicates, Anomalies, and Class Balance

- **Build Status Distribution (`N = 925,897`):**
  - `passed`: `691,164` (`74.65%`)
  - `failed`: `167,204` (`18.06%`)
  - `errored`: `64,256` (`6.94%`)
  - `canceled`: `3,272` (`0.35%`)
  - `started`: `1` (`0.0001%`)
  - Primary binary classification population (`passed` vs `failed`): **`N = 858,368`** (`19.48%` overall fail rate); secondary broken-build sensitivity task (`passed` vs `failed | errored`): **`N = 922,624`**.
- **Language Distribution & Failure Rates (`passed` vs `failed`):**
  - Python: `338,176` total builds (`318,390` pass/fail, `19.16%` fail rate)
  - Ruby: `273,220` total builds (`252,151` pass/fail, `21.54%` fail rate)
  - Java: `200,561` total builds (`180,536` pass/fail, `20.72%` fail rate)
  - Go: `113,940` total builds (`107,291` pass/fail, `13.52%` fail rate)
- **Event Type Distribution (`passed` vs `failed`):**
  - Branch push: `704,315` (`82.05%`, fail rate `20.15%`)
  - Pull request: `154,053` (`17.95%`, fail rate `16.40%`)
- **Missingness Audit Across All 34 `BUILD_COLS`:**
  - `gh_num_commits_in_push`: `925,897` missing (**`100.00%` null** across the entire official CSV; excluded and replaced by `git_num_all_built_commits`, which is `0.00%` missing)
  - `gh_description_complexity`: `761,729` missing (`82.2693%`, missing on non-PR branch pushes)
  - `tr_prev_build`: `283,812` missing (`30.6527%`, root/non-chained builds)
  - `tr_duration`: `497` missing (`0.0537%`) + `629` zero/negative (`1,126` total invalid/missing = `0.1216%`)
  - All remaining 30 pre-build & identifier columns: **`0` missing (`0.0000%`)**
- **Duplicate Trigger Commits:** `93,176` rebuilds share `(gh_project_name, git_trigger_commit)` across distinct `tr_build_id` runs; modeled causally via `commit_built_before` and `commit_prev_failed` rather than dropping legitimate CI re-runs.
- **Duration Heavy-Tail & Anomalies (`N = 924,771` valid positive durations):**
  - `min = 1.0s`, `p10 = 80.0s`, `p25 = 208.0s`, `p50 = 602.0s`, `p75 = 1,551.0s`, `p90 = 3,849.0s`, `p95 = 6,903.5s`, `p99 = 18,218.0s`, `p99.9 = 41,165.92s`, **`max = 3,621,826.0s` (~41.9 days hung container outlier)**.

---

## 7. Cleaning, Validation, and Preprocessing Changes

1. **Portable `.csv` & `.csv.gz` Streaming Ingestion (`src/cicd_opt/data.py`, `src/cicd_opt/config.py`):**
   - Upgraded `prepare()` to stream both uncompressed `.csv` and gzip-compressed `.csv.gz` (`compression="infer"`), verify uncompressed SHA-256 via `sha256_uncompressed()`, assert zero duplicate `tr_build_id` post-collapse, and resolve dataset paths via `TRAVISTORRENT_RAW_CSV` / `TRAVISTORRENT_DATA_DIR` with zero hardcoded Windows paths.
2. **Post-Build Log Leakage Elimination:**
   - All `17` `tr_log_*` columns (`tr_log_status`, `tr_log_num_tests_failed`, `tr_log_buildduration`, etc.) are parsed from a build's *completed* log and are excluded at CSV ingestion (`BUILD_COLS`).
3. **Justified Outlier & Missing-Value Handling:**
   - Raw CSV is never modified.
   - `100%`-null `gh_num_commits_in_push` is excluded from `FULL` and `PORTABLE` feature sets.
   - Legitimate structural `NaN`s (first build of a repo/branch, non-PR `gh_description_complexity`, missing `tr_prev_build` parent) are preserved natively for `HistGradientBoosting*` learned missing-value routing (and median-imputed strictly inside `Pipeline` folds for `LogisticRegression`, `RandomForest`, and `Ridge` baselines).
   - For runtime regression (`N = 920,219`), `1,126` non-positive/missing durations are excluded from `log1p` targets and extreme hung-container durations are winsorized strictly at the **training-split 99.9th percentile (`38,086.89s`)** so validation/holdout quantiles are never leaked.

---

## 8. Train / Validation / Test Split and Leakage Audit

- **Chronological 70% / 15% / 15% Split (`gh_build_started_at` ascending):**
  - **Classification (`passed` vs `failed`, `N = 858,368`):**
    - **Train (70%):** `N = 600,857` (`2011-04-16 11:24:39` -> `2015-11-21 06:00:01 UTC`, fail rate `20.51%`)
    - **Validation (15%):** `N = 128,755` (`2015-11-21 06:05:35` -> `2016-04-08 13:28:09 UTC`, fail rate `16.26%`)
    - **Holdout Test (15%):** `N = 128,756` (`2016-04-08 13:30:18` -> `2016-08-31 23:59:27 UTC`, fail rate `17.91%`)
  - **Runtime Regression (`N = 920,219`):**
    - **Train (70%):** `N = 644,153` (`2011-04-16 11:24:39` -> `2015-11-17 18:56:23 UTC`)
    - **Validation (15%):** `N = 138,033` (`2015-11-17 18:56:36` -> `2016-04-06 19:45:42 UTC`)
    - **Holdout Test (15%):** `N = 138,033` (`2016-04-06 19:46:48` -> `2016-08-31 23:59:27 UTC`)
- **Zero Cross-Split Leakage Verification:**
  - `cross_split_shared_build_ids = 0` (`set(Train) & set(Val) == ∅`, `set(Train) & set(Test) == ∅`, `set(Val) & set(Test) == ∅`).
  - Causal lag features (`shift(1)`, rolling 5/20 rates, branch history, DAG `tr_prev_build` parent status, commit rebuild history) are computed strictly from prior builds (`started_at < t`) and verified by causal prefix-invariance unit tests (`tests/test_features.py`).
  - Leave-Projects-Out (LOPO) cross-repository generalization split also evaluated (`757` train repos -> `190` completely unseen holdout repos, `N = 166,796` builds: **`0.8910` ROC-AUC**, **`0.7473` PR-AUC**, **`89.66%` accuracy**).

---

## 9. ML Models Synchronized and Model Selection Evidence

All models are strictly **conventional Machine Learning** (scikit-learn `1.9.1`; zero LLMs/GenAI):

- **Synchronized Artifacts:**
  - `models/failure_portable.joblib` -> wrapped in `app/ml/models/failure_predictor.joblib` (SHA-256 `d2e72d460f1ed04f3d5e8b6fbfadc2007bc4401dc973945d26f5cdafc66d2918`)
  - `models/duration_portable.joblib` -> wrapped in `app/ml/models/runtime_predictor.joblib` (SHA-256 `a81c1fc2904b7389135f8d0278143b713609141672f3f82228726f8a29533989`)
  - `models/failure_full.joblib` (SHA-256 `ae0e80dbf669b7ce9cfb3ee4b9f9324592ee37d1434adc46042356e95e5cb368`)
  - `models/duration_full.joblib` (SHA-256 `55d32e4093f2d34a2abf241716e3da74a5287ea62a74ca69aec6955b69584df5`)
  - `models/broken_full.joblib` (secondary `passed` vs `failed | errored` classifier)
- **Model Selection Evidence (Untouched Holdout `N = 128,756`, Thresholds Selected on Validation):**

| Model / Baseline | ROC-AUC | PR-AUC | Accuracy | Precision | Recall | F1-Score | Specificity | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline: Always Predict Pass | 0.5000 | 0.1791 | 82.09% | 0.00% | 0.00% | 0.0000 | 100.00% | 17.91% |
| Heuristic: Same as Previous Build | 0.7565 | 0.4410 | 86.19% | 62.12% | 58.64% | 0.6033 | 92.20% | 13.74% |
| Heuristic: Rolling-20 Fail Rate | 0.8294 | 0.6079 | 86.31% | 71.21% | 39.56% | 0.5087 | 96.51% | 2.84% |
| Logistic Regression (Val-F1 `τ=0.3295`) | 0.8892 | 0.7433 | 88.00% | 66.20% | 67.42% | 0.6680 | 92.49% | 0.92% |
| Random Forest (Val-F1 `τ=0.3672`) | 0.8911 | 0.7546 | 88.80% | 70.46% | 64.46% | 0.6733 | 94.11% | 1.72% |
| HGB Full (57 Feat, Val-F1 `τ=0.3055`) | **0.8968** | 0.7662 | 88.34% | 67.32% | **67.75%** | 0.6754 | 92.83% | 0.64% |
| **HGB Portable (48 Feat, Val-F1 `τ=0.3655`)** | 0.8964 | **0.7662** | **89.19%** | **72.27%** | 64.32% | **0.6806** | **94.62%** | **0.61%** |

`HistGradientBoostingClassifier` (`PORTABLE`, 48 features) matches the 57-feature research model within `0.0004` ROC-AUC while achieving the highest F1 (`0.6806`), lowest calibration error (`0.61%` ECE), and 100% live Git + CI telemetry extractability without Ruby/Java static-analyzer columns (`gh_test_cases_per_kloc`, etc.).

---

## 10. Feature List and Live Inference Feature Parity

- **`PORTABLE` Schema (`48` pre-build features: `47` numeric + `1` categorical `gh_lang`):**
  - *Git Diff & Churn (`15`):* `git_diff_src_churn`, `git_diff_test_churn`, `gh_diff_files_added`, `gh_diff_files_deleted`, `gh_diff_files_modified`, `gh_diff_src_files`, `gh_diff_doc_files`, `gh_diff_other_files`, `git_num_all_built_commits`, `gh_num_commits_on_files_touched`, `total_churn_log`, `test_churn_ratio`, `total_files_changed`, `churn_per_file_log`, `src_without_tests`.
  - *Repository & Trigger Context (`8`):* `gh_team_size`, `gh_repo_age`, `gh_repo_num_commits`, `gh_is_pr`, `is_default_branch`, `hour_utc`, `weekday`, `proj_build_idx_log`.
  - *Causal Project, Branch, Parent & Commit History (`18`):* `prev_failed`, `prev_errored`, `prev_canceled`, `proj_fail_rate_5`, `proj_fail_rate_20`, `proj_fail_rate_all`, `proj_broken_rate_20`, `fail_rate_trend`, `builds_since_fail`, `builds_since_broken`, `hours_since_prev_build`, `br_prev_failed`, `br_fail_rate_5`, `br_build_idx_log`, `parent_build_failed`, `parent_build_broken`, `commit_built_before`, `commit_prev_failed`.
  - *Causal Prior Build Duration History (`6`):* `prev_dur_log`, `dur_med5_log`, `dur_med20_log`, `br_prev_dur_log`, `parent_dur_log`, `prev_dur_delta_med20`.
  - *Language (`1`):* `gh_lang`.
- **Live Inference Parity:** Verified in both `src/cicd_opt/runtime/collect.py` (`python -m cicd_opt predict-repo .`) and `app/ml/feature_extractor.py` (`PipelineFeatures.to_portable_dataframe()`), ensuring identical column ordering, log transforms, and `NaN` semantics between offline training and live API/CLI inference. Also fixed `FailurePredictor.train()` adaptive `min_samples_leaf` sizing so local 10-feature DB retraining (`N >= 15`) splits cleanly without degenerating on small repositories.

---

## 11. Evaluation Metrics Across Validation and Holdout Sets

| Model & Split | Sample Count (`N`) | ROC-AUC | PR-AUC | Accuracy | Precision | Recall | F1-Score | Specificity | FPR | FNR | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **HGB Portable — Validation (`τ=0.3655`)** | `128,755` | `0.9030` | `0.7654` | `90.33%` | `73.25%` | `63.85%` | `0.6823` | `95.47%` | `4.53%` | `36.15%` | `0.34%` |
| **HGB Portable — Holdout Test (`τ=0.3655`)** | `128,756` | `0.8964` | `0.7662` | `89.19%` | `72.27%` | `64.32%` | `0.6806` | `94.62%` | `5.38%` | `35.68%` | `0.61%` |
| **HGB Full (57f) — Validation (`τ=0.3055`)** | `128,755` | `0.9037` | `0.7663` | `89.70%` | `68.65%` | `67.50%` | `0.6807` | `94.01%` | `5.99%` | `32.50%` | `0.38%` |
| **HGB Full (57f) — Holdout Test (`τ=0.3055`)** | `128,756` | `0.8968` | `0.7662` | `88.34%` | `67.32%` | `67.75%` | `0.6754` | `92.83%` | `7.17%` | `32.25%` | `0.64%` |

200x bootstrap 95% confidence intervals on Holdout (`HGB Full`): ROC-AUC `[0.8944, 0.8992]`, PR-AUC `[0.7606, 0.7709]`, F1 `[0.6703, 0.6795]`.

---

## 12. Confusion Matrix, ROC-AUC, PR-AUC, Calibration, and Threshold Analysis

- **Holdout Confusion Matrix (`HGB Portable`, Validation-Selected `τ = 0.3655`, `N = 128,756`):**
  - **True Negatives (`TN`):** `100,013` (`77.68%` of builds; Specificity = `94.62%`)
  - **False Positives (`FP`):** `5,689` (`4.42%` of builds; FPR = `5.38%`)
  - **False Negatives (`FN`):** `8,226` (`6.39%` of builds; FNR = `35.68%`)
  - **True Positives (`TP`):** `14,828` (`11.52%` of builds; Recall = `64.32%`)
- **Probability Calibration:** Native log-loss HGB achieves Holdout Brier score `0.0782` and Expected Calibration Error `ECE = 0.0061` (`0.61%`), outperforming post-hoc Platt/isotonic recalibration on validation.
- **Validation-Selected Operating Thresholds on Holdout (`HGB Portable`):**
  - **High-Recall Safety Gate (`τ = 0.0726`):** Recall **`91.14%`**, Precision `33.55%`, F1 `0.4904`, Specificity `60.63%`, `TN=64,083, FP=41,619, FN=2,042, TP=21,012`.
  - **Balanced F1 Default (`τ = 0.3655`):** Precision **`72.27%`**, Recall **`64.32%`**, F1 **`0.6806`**, Accuracy `89.19%`, Specificity `94.62%`.
  - **Bayes Point (`τ = 0.5000`):** Accuracy **`89.89%`**, Precision **`81.42%`**, Recall `56.40%`, F1 `0.6664`, Specificity `97.19%`, `TN=102,734, FP=2,968, FN=10,051, TP=13,003`.

---

## 13. Runtime Prediction Metrics

Trained with `HistGradientBoostingRegressor(loss="absolute_error")` on `log1p(tr_duration)` (`L1` selected over `L2` strictly on Validation: Val MAE `247.54s` vs `313.56s`):

| Model / Baseline | Split | Sample Size (`N`) | MAE (sec) | Median AE (sec) | RMSE (sec) | `R²` | `R² (log)` | Within `±25%` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Global Median Baseline | Holdout Test | `138,033` | `1,628.21` | `453.00` | `3,976.27` | `-0.1417` | `-0.0581` | `18.47%` |
| Per-Project Median Baseline | Holdout Test | `138,033` | `1,280.43` | `474.00` | `3,044.36` | `0.3307` | `0.0939` | `17.51%` |
| Previous Build Duration | Holdout Test | `138,033` | `346.90` | `60.00` | `1,483.64` | `0.8411` | `0.8457` | `80.76%` |
| Rolling-5 Median Heuristic | Holdout Test | `138,033` | `303.18` | `53.00` | `1,300.56` | `0.8779` | `0.8846` | `83.86%` |
| Ridge Regression (`log1p`) | Holdout Test | `138,033` | `756.20` | `119.40` | `2,335.82` | `0.6060` | `0.8801` | `61.45%` |
| HGB L1 (Validation) | Validation | `138,033` | `247.54` | `45.36` | `919.27` | `0.9394` | `0.9128` | `84.21%` |
| **HGB Portable L1 (Deployed)** | **Holdout Test** | **`138,033`** | **`281.57`** | **`56.27`** | **`1,046.81`** | **`0.9209`** | **`0.9185`** | **`85.24%`** |

---

## 14. Optimization Benchmark Comparison

Evaluated across **`N = 128,755`** untouched chronological holdout builds totaling **`74,993.29` CI compute hours** (`23,054` actual failing builds):

| Policy | Builds Skipped (%) | CI Hours Saved | Wall-Clock Time Saved (%) | Failures Caught Immediately (%) | False-Skip Rate Across All Builds | Caught Immediately or `<= 1` Build |
|---|---:|---:|---:|---:|---:|---:|
| Baseline: Run Full CI Always | `0.00%` | `0.0h` | `0.00%` | `100.00%` | `0.00%` | `100.00%` |
| Heuristic: Last 20 Builds Passed | `34.88%` | `15,522.9h` | `20.70%` | `93.84%` | `1.10%` | — |
| Heuristic: Rolling-20 Fail Rate `<= 5%` | `49.16%` | `24,829.2h` | `33.11%` | `86.99%` | `2.33%` | — |
| ML Pure-Skip Safety (`τ=0.0704`, Portable) | `50.39%` | `22,868.6h` | `30.49%` | **`91.52%`** | `1.52%` | — |
| ML Pure-Skip Balanced (`τ=0.0722`, Portable) | `51.18%` | `23,478.1h` | `31.31%` | **`91.20%`** | `1.58%` | — |
| ML Two-Stage Fast-Path Smoke (15% smoke cost) | `58.96%` | `24,834.6h` | `33.12%` | `87.96%` | `2.16%` | — |
| **ML Streak-Capped Online Policy (Max 3 Skips)** | **`49.17%`** | **`25,663.3h`** | **`34.22%`** | **`88.96%`** | **`1.98%`** | **`99.86%`** |

In addition, destination AST end-to-end selective test execution benchmark (`data/e2e_benchmark_report.json`) remains preserved for local Python module blast-radius reduction alongside the 21 deterministic safety fallback rules.

---

## 15. Dashboard Integration Changes

1. **Eliminated Misleading Auto-Seeded Live Rows (`app/core/config.py`, `app/main.py`, `.env.example`):**
   - Added `AUTO_SEED_DEMO_RUNS: bool = False` (default `False`). Startup no longer auto-populates `PipelineRun` with demo rows; live tables start clean and record only genuine pipeline runs (and any opt-in demo rows are tagged `is_seeded=True` and excluded from all live KPIs, charts, and prediction ledgers).
2. **Explicit Train / Validation / Holdout & Specificity/FPR/FNR Presentation (`app/templates/ai_insights.html`, `app/templates/overview.html`, `scripts/sync_model_registry.py`):**
   - Added a dedicated **Chronological Train / Validation / Untouched Holdout Split Verification** table showing exact sample counts (`600,857` / `128,755` / `128,756` classifier; `644,153` / `138,033` / `138,033` regressor), date windows, fail rates, Validation vs. Holdout metrics, Specificity (`94.62%`), FPR (`5.38%`), FNR (`35.68%`), Confusion Matrix (`TN=100,013, FP=5,689, FN=8,226, TP=14,828`), operating thresholds (`0.0726`, `0.3655`, `0.5000`), dataset DOI & SHA-256, and data freshness/limitations.
3. **Fixed `/api/v1/predictions/models` & `/api/v1/predictions/train` (`app/api/routes/predictions.py`):**
   - Restored `"loaded"` and `"provenance_metadata"` fields in `GET /api/v1/predictions/models` and connected `TRAVISTORRENT_GENUINE_DATASET` registration to `scripts.sync_model_registry.sync`.

---

## 16. Graphs Generated and Dashboard Visualizations Verified

Generated reproducibly via `python scripts/generate_925k_evaluation_graphs.py` into `reports/figures/` and `app/static/graphs/` and verified via HTTP 200 & PNG signature tests in `tests/test_925k_selective_sync.py`:

1. `01_roc_and_pr_curves.png` (`/static/graphs/02_roc_auc_curve.png`) — Holdout ROC & Precision–Recall curves.
2. `02_calibration_and_risk_distribution.png` (`/static/graphs/06_calibration_curve.png`) — Reliability diagram (`ECE = 0.61%`) & risk density.
3. `03_feature_importance_pr_auc.png` (`/static/graphs/03_feature_importance.png`) — Top 15 pre-build permutation importances.
4. `04_duration_regression_diagnostics.png` (`/static/graphs/04_runtime_actual_vs_predicted.png`) — Log10 actual-vs-predicted runtime & cumulative APE CDF.
5. `05_ci_time_savings_pareto_frontier.png` (`/static/graphs/05_ci_time_savings_pareto.png`) — CI compute-time savings Pareto frontier (`74,993` CI hours).
6. `06_confusion_matrix_holdout.png` (`/static/graphs/01_confusion_matrix.png`) — Holdout confusion matrix (`N = 128,756`, Specificity/FPR/FNR annotated).
7. `07_model_comparison_precision_recall_f1.png` — 7-model grouped ROC-AUC / PR-AUC / Precision / Recall / F1 comparison.
8. `08_threshold_performance_analysis.png` — Threshold `τ` vs. Recall & CI Time Saved + operating-point comparison.
9. `09_dataset_status_and_language_distribution.png` — 925,897-build status & language volume/failure breakdown.
10. `10_missing_value_and_duration_outliers.png` — 34-column missingness audit & heavy-tailed duration quantiles (`p10`–`p99.9`).
11. `11_prebuild_feature_correlation_matrix.png` — 15-variable Spearman correlation heatmap (`N = 858,368`).
12. `12_temporal_drift_and_optimization_policies.png` — Quarterly failure-rate drift (`2011Q2–2016Q3`) & policy benchmark bars.

---

## 17. Technical Findings and Limitations Synchronized

- **Transition Asymmetry (Key Technical Finding):** Subgroup diagnostics (`reports/classification_results.json`) prove that predicting *recovery vs. continued failure* after a broken build achieves **`0.9211` PR-AUC / `94.25%` recall**, whereas predicting a *first failure immediately after a passing build* (`8.81%` base rate) achieves **`0.8130` ROC-AUC / `29.71%` recall at `τ=0.3055`**.
- **Architectural Implication:** Pure ML risk gating must NEVER operate without deterministic guardrails. Our destination system pairs the calibrated `v2.0.0` HGB risk gate with (a) **21 deterministic AST & security safety rules** (`app/optimization/safety_policy.py`) that force `FULL_SUITE` on migrations, auth/security edits, CI/Docker changes, or unresolved dynamic imports, and (b) **streak-capped online skipping** (`max_consecutive_skips = 3`), which catches **`99.86%`** of failures immediately or within at most 1 build.
- **Temporal Drift & Domain Scope:** TravisTorrent spans 2011–2016 open-source Travis CI builds (Python, Ruby, Java, Go), with failure rates drifting from `20.51%` (Train) to `16.26%` (Val) and `17.91%` (Test). Production deployments on private GitHub Actions repositories should periodically recalibrate thresholds on local telemetry via `ModelManager.train_from_database()`.

---

## 18. Docker and Dependency Updates

- **Updated:** `Dockerfile` (`python:3.12-slim` multi-stage build, non-root `appuser`, `PYTHONPATH=/app:/app/src`, `MODEL_REGISTRY_PATH=/app/app/ml/models`, `RISK_THRESHOLD=0.3655`), `docker-compose.yml` (`postgres:16-alpine` healthcheck + backend healthcheck), `.env.example` (`AUTO_SEED_DEMO_RUNS=False`, `TRAVISTORRENT_RAW_CSV`), `pyproject.toml` & `requirements.txt` (`scikit-learn==1.9.1` matching serialized `v2.0.0` joblib artifacts, plus restored `[tool.ruff]`, `[tool.mypy]`, and dev tooling).
- **Restored Unrelated Configs:** `bridge/base/backend-deployment.yaml` and `bridge/base/db-deployment.yaml` restored to pre-sync `c3b0853` per Phase 8 rule against replacing unrelated Kubernetes/Compose Bridge configurations.

---

## 19. Test and Lint Execution Results

- **Pytest Full Verification Suite (`python -m pytest -q`):** **`285 passed, 0 failed`** in `65.62s` (`2` Starlette deprecation warnings; `0` scikit-learn version warnings).
- **Ruff Static Analysis (`python -m ruff check src app scripts/verify_travistorrent_925k.py scripts/generate_925k_evaluation_graphs.py scripts/sync_model_registry.py tests/test_925k_selective_sync.py`):** **`All checks passed!` (exit code `0`)**.
- **CLI Pre-Build Risk Gate (`python -m cicd_opt predict-repo . --mode balanced`):** **Passed (exit code `0`)**, returning calibrated `v2.0.0` JSON output with deterministic critical-path safety override.
- **Docker Compose Config (`docker compose config --quiet`):** **Passed (exit code `0`)**.
- **Kubernetes Kustomize (`kubectl kustomize k8s`):** **Passed (exit code `0`, 208 rendered lines)**.

---

## 20. Files Added

New files staged on `sync/925k-optimization` (on top of the `v2.0.0` `src/cicd_opt/*`, `models/*.joblib`, and `reports/*.json` baseline):

- `SELECTIVE_ML_SYNCHRONIZATION_MANIFEST.md`
- `SELECTIVE_ML_SYNCHRONIZATION_REPORT.md`
- `scripts/verify_travistorrent_925k.py`
- `scripts/generate_925k_evaluation_graphs.py`
- `reports/dataset_quality_report.json`
- `reports/figures/06_confusion_matrix_holdout.png`
- `reports/figures/07_model_comparison_precision_recall_f1.png`
- `reports/figures/08_threshold_performance_analysis.png`
- `reports/figures/09_dataset_status_and_language_distribution.png`
- `reports/figures/10_missing_value_and_duration_outliers.png`
- `reports/figures/11_prebuild_feature_correlation_matrix.png`
- `reports/figures/12_temporal_drift_and_optimization_policies.png`
- `app/static/graphs/06_confusion_matrix_holdout.png`
- `app/static/graphs/07_model_comparison_precision_recall_f1.png`
- `app/static/graphs/08_threshold_performance_analysis.png`
- `app/static/graphs/09_dataset_status_and_language_distribution.png`
- `app/static/graphs/10_missing_value_and_duration_outliers.png`
- `app/static/graphs/11_prebuild_feature_correlation_matrix.png`
- `app/static/graphs/12_temporal_drift_and_optimization_policies.png`
- `tests/test_925k_selective_sync.py`

*(Plus restored destination files deleted in `d383877`: `DEMO_CONTAINER_GUIDE.md`, `DHI_MIGRATION_REPORT.md`, `INDEX.md`, `LIVE_WORKFLOW_DEMO.md`, `README_WORKFLOW_DEMO.md`, `WORKFLOW_DEMONSTRATION.md`, `scripts/benchmark_baseline.py`, `scripts/benchmark_e2e.py`, `tests/test_feature_extractor.py`, `tests/test_lifecycle_state_machine.py`, `tests/test_master_remediation.py`, `tests/test_ml_models.py`, `tests/test_model_manager.py`, `tests/test_predictions_api.py`, `tests/test_remediation_p0_p1.py`, `tests/test_scenarios_e2e.py`, `tests/test_ci_runner_integration.py`, `tests/test_dashboard_routes.py`, `tests/test_lifecycle_and_integrity.py`.)*

---

## 21. Files Updated

- `.env.example`
- `configs/default.yaml`
- `pyproject.toml`
- `app/core/config.py`
- `app/main.py`
- `app/api/routes/predictions.py`
- `app/database/seed.py`
- `app/ml/failure_predictor.py`
- `app/ml/models/model_metadata.json`
- `app/security/scanner.py`
- `app/static/graphs/01_confusion_matrix.png`
- `app/templates/ai_insights.html`
- `app/templates/overview.html`
- `bridge/base/backend-deployment.yaml` *(restored to pre-sync `c3b0853`)*
- `bridge/base/db-deployment.yaml` *(restored to pre-sync `c3b0853`)*
- `scripts/sync_model_registry.py`
- `src/cicd_opt/classify.py`
- `src/cicd_opt/config.py`
- `src/cicd_opt/data.py`
- `src/cicd_opt/metrics.py`
- `src/cicd_opt/plots.py`
- `src/cicd_opt/replay.py`
- `src/cicd_opt/runtime/collect.py`
- `src/cicd_opt/splits.py`

---

## 22. Files Kept Unchanged

All destination AST analysis modules (`app/analysis/*`), safety policy & test selection modules (`app/optimization/safety_policy.py`, `test_selector.py`, `reconciliation.py`), telemetry & correlation modules (`app/telemetry/*`), database models/session/migrations (`app/database/*`), `sample_app/*`, `tests_sample_app/*`, `Dockerfile`, `docker-compose.yml`, `DASHBOARD_METRICS_UPDATE_REPORT.md`, and academic documentation (`docs/*`) remain intact.

---

## 23. Files Excluded and Why

- `C:\Users\nagar\data\raw\final-2017-01-25.csv.gz` (`264.6 MB` compressed / `3.56 GB` uncompressed): Exceeds Git storage limits; verified via SHA-256 manifest and loaded dynamically via `TRAVISTORRENT_RAW_CSV`.
- `.env` and `autonomous_devops_local.db`: Local credentials and runtime SQLite state must never enter version control.
- `research/` and `scratch/`: Local historical DSpace experimental workspace and temporary scratch scripts kept untracked locally.
- Obsolete v1.0 DSpace model binaries (`travistorrent_failure_predictor.joblib`, `travistorrent_runtime_predictor.joblib`), `scripts/train_travistorrent_models.py`, `tests/test_audit_remediation_final.py` (which asserted `sample_count == 3808` and `NotImplementedError` on live Git commits), and superseded v1.0 root claim markdown files: Excluded from active branch to prevent silent legacy model loading or contradictory top-level accuracy claims; preserved completely in `backup/pre-925k-sync-20261207`.

---

## 24. Current Git Status

- **Active Branch:** `sync/925k-optimization`
- **`main` Branch:** Untouched at `d38387708a2aba9c6f0df2ac001421bc5862fa79` (`origin/main`).
- **Backup Branch:** `backup/pre-925k-sync-20261207` at `c3b0853527406ffc939ae87c81879d377c433c5c`.
- **Staged Changes:** Only manifest-approved files are staged in the Git index on `sync/925k-optimization`; **not committed, not merged into `main`, and not pushed to `origin`** pending your explicit review and authorization per Phase 10.

---

## 25. Unverified Items and Environment Blockers

- **Live Docker Container Build & Run (`docker compose up --build`):** **`UNVERIFIED`** — Docker Desktop Linux engine daemon is currently not running on this Windows host (`open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified`). Static Compose schema validation (`docker compose config --quiet`) passed with exit code `0`.
- **Live Kubernetes Cluster Deployment (`kubectl apply -k k8s`):** **`UNVERIFIED`** — Local Minikube/Kubernetes API server is offline (`connection refused`). Static Kustomize manifest rendering (`kubectl kustomize k8s`) passed with exit code `0`.

---

## 26. Exact Recommended Next Steps Before Merging or Pushing

1. **Review Manifest & Staged Diff:**
   ```powershell
   git status -sb
   git diff --cached --stat
   ```
2. **(Optional) Verify Live Container Startup Once Docker Desktop Is Started:**
   ```powershell
   docker compose up --build -d
   curl http://127.0.0.1:8000/api/v1/health
   ```
3. **Commit on `sync/925k-optimization` and Push / Open PR When Authorized:**
   ```powershell
   git commit -m "Selective 925k ML, dataset verification, 12-panel graphs, and dashboard split sync"
   git push -u origin sync/925k-optimization
   ```
