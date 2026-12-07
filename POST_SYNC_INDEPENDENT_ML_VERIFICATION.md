# Post-Synchronization Independent ML & Dataset Verification Report (Phase 3)

**Verification Method:** Full end-to-end independent recalculation directly from the raw gzip-compressed TravisTorrent release (`<LOCAL_DATA_ROOT>/raw/final-2017-01-25.csv.gz`) through causal pre-build feature extraction (`cicd_opt.features.build_features`), strict chronological 70/15/15 splitting (`cicd_opt.splits.time_split`), and live inference using the serialized model binaries (`models/failure_portable.joblib`, `models/duration_portable.joblib`, and `app/ml/models/failure_predictor.joblib`). Zero metrics were copied unverified from JSON files.

---

## 1. Raw Dataset & Provenance Verification (`VERIFIED`)

| Audit Property | Expected / Documented | Independently Recalculated | Status |
|---|---|---|---|
| Official Release & DOI | `final-2017-01-25` (`10.6084/m9.figshare.19314170`) | Verified from local `final-2017-01-25.csv.gz` | **VERIFIED** |
| Uncompressed Stream Size | `3,556,324,060` bytes | **`3,556,324,060`** bytes | **VERIFIED** |
| Uncompressed Stream SHA-256 | `53c609755818de02a016077927e9829d7765e182dd3d3b1cd8c550c7f0ea75ed` | **`53c609755818de02a016077927e9829d7765e182dd3d3b1cd8c550c7f0ea75ed`** | **VERIFIED** |
| Raw Job Rows | `3,881,992` | **`3,881,992`** | **VERIFIED** |
| Unique Aggregated Builds (`tr_build_id`) | `925,897` | **`925,897`** | **VERIFIED** |
| Unique Repositories (`gh_project_name`) | `948` | **`948`** | **VERIFIED** |
| Conflicting Job-Status Builds | `0` | **`0`** | **VERIFIED** |
| Duplicate `tr_build_id` After Collapse | `0` | **`0`** | **VERIFIED** |
| Post-Build `tr_log_*` Columns in `FULL`/`PORTABLE` | `0` | **`0`** (`[]`) | **VERIFIED** |
| Feature Order Parity (`PORTABLE` 48 features) | Exact match | `classifier=True`, `regressor=True`, `max_wrapper_diff=0.0` | **VERIFIED** |

---

## 2. Chronological Split & Zero-Leakage Audit (`VERIFIED`)

| Task | Train (70%) | Validation (15%) | Holdout Test (15%) | Cross-Split `tr_build_id` Overlap | Strict Temporal Order |
|---|---:|---:|---:|---:|:---:|
| **Failure Classifier (`passed` vs `failed`)** | **`600,857`** | **`128,755`** | **`128,756`** | **`0`** | **`True`** |
| **Runtime Regressor (`duration > 0`, `<= Train p99.9`)** | **`644,153`** | **`138,033`** | **`138,033`** | **`0`** | **`True`** |

- **Regressor Outlier Cap Provenance:** Recalculated 99.9th percentile strictly on the training split (`38,086.890000000014` seconds) matches `duration_portable.joblib.cap_seconds` (`38,086.890000000014` seconds) to floating-point identity.
- **Categorical & Missing-Value Handling:** `gh_lang` is preserved as `pd.Categorical` with categories `["go", "java", "python", "ruby"]`; structural `NaN` values are preserved natively for `HistGradientBoosting*` learned missing-value routing (zero invented zero-fill defaults).

---

## 3. Threshold Selection Audit (`VERIFIED — ZERO HOLDOUT PEEKING`)

Inspection of `src/cicd_opt/classify.py` lines 228 & 263–264 confirms that the Validation split (`N = 128,755`) is partitioned chronologically at its midpoint (`mid_va = 64,377`):
1. The first validation half (`y_va[:mid_va]`) fits candidate probability calibrators (`Platt` sigmoid / `Isotonic` vs `none`).
2. The second validation half (`y_va[mid_va:]`, `N = 64,378`) selects the lowest-ECE calibrator (`none`, native HGB log-loss) and derives the operating thresholds:
   - **`f1_optimal`:** `0.3654808110838715` (rounded display `0.3655`)
   - **`high_recall_90`:** `0.07264934637757159` (rounded display `0.0726`)
   - **`bayes_050`:** `0.5000` (fixed theoretical Bayes boundary)
3. The untouched Holdout Test split (`N = 128,756`, `2016-04-08` -> `2016-08-31`) is NEVER consulted during calibration or threshold selection.

---

## 4. Independent Classifier Metric Recalculation (`models/failure_portable.joblib`)

Every metric below was independently recomputed from raw CSV -> causal features -> live `predict_proba_pos()` inference on `128,755` Validation builds and `128,756` Holdout builds:

| Split & Operating Point | `N` | Accuracy | Precision | Recall | F1-Score | Specificity | FPR | FNR | ROC-AUC | PR-AUC | Brier | ECE | Confusion Matrix (`TN, FP, FN, TP`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Validation (`τ = 0.365481`)** | `128,755` | `90.33%` | `73.25%` | `63.85%` | `0.6823` | `95.47%` | `4.53%` | `36.15%` | `0.9030` | `0.7654` | `0.0709` | `0.34%` | `102,938 / 4,881 / 7,568 / 13,368` |
| **Holdout (`τ = 0.365481`, exact)** | `128,756` | **`89.19%`** | **`72.27%`** | **`64.32%`** | **`0.6806`** | **`94.62%`** | **`5.38%`** | **`35.68%`** | **`0.8964`** | **`0.7662`** | **`0.0782`** | **`0.61%`** | **`100,013 / 5,689 / 8,226 / 14,828`** |
| **Holdout (`τ = 0.3655`, 4-dp rounded)** | `128,756` | `89.19%` | `72.28%` | `64.32%` | `0.6807` | `94.62%` | `5.38%` | `35.68%` | `0.8964` | `0.7662` | `0.0782` | `0.61%` | `100,015 / 5,687 / 8,226 / 14,828` |
| **Holdout (`τ = 0.5000`, Bayes)** | `128,756` | `89.89%` | `81.42%` | `56.40%` | `0.6664` | `97.19%` | `2.81%` | `43.60%` | `0.8964` | `0.7662` | `0.0782` | `0.61%` | `102,734 / 2,968 / 10,051 / 13,003` |
| **Holdout (`τ = 0.072649`, Val-90% Rec)** | `128,756` | `66.09%` | `33.55%` | `91.14%` | `0.4904` | `60.63%` | `39.37%` | `8.86%` | `0.8964` | `0.7662` | `0.0782` | `0.61%` | `64,083 / 41,619 / 2,042 / 21,012` |

- **Holdout Confusion Matrix Verification:** Previously reported `TN=100,013, FP=5,689, FN=8,226, TP=14,828` is **100% reproduced (`0` cell discrepancy)** at the stored validation-selected threshold `0.3654808110838715` (and shifts by only `2` boundary builds to `TN=100,015, FP=5,687` when rounded to `0.3655`).
- **Artifact Wrapper Parity:** `app/ml/models/failure_predictor.joblib` produces identical probabilities to `models/failure_portable.joblib` (`max_abs_diff = 0.0`).

---

## 5. Independent Runtime Regressor Recalculation (`models/duration_portable.joblib`)

| Split | `N` | MAE (sec) | Median AE (sec) | RMSE (sec) | `R²` | `R² (log)` | Within `±10%` | Within `±25%` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Validation (Portable L1)** | `138,033` | `245.49` | `45.32` | `914.61` | `0.9400` | `0.9136` | `58.11%` | `84.24%` |
| **Holdout Test (Portable L1)** | `138,033` | **`281.57`** | **`56.27`** | **`1,046.81`** | **`0.9209`** | **`0.9185`** | **`60.08%`** | **`85.24%`** |

- Every Holdout regression figure matches `reports/regression_results.json` and `app/ml/models/model_metadata.json` to full IEEE-754 floating-point precision (`mae_sec = 281.5674206422532`, `rmse_sec = 1046.8075014337378`, `r2 = 0.920871246001207`, `within_25pct = 0.8523976150630647`).

---

## 6. Verdict

All dataset provenance hashes, build-level aggregation counts, chronological split sizes, leakage invariants, validation-derived thresholds, classifier confusion matrices, calibration ECE, and runtime regression metrics are **INDEPENDENTLY VERIFIED**.
