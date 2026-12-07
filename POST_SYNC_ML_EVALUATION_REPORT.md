# Post-Synchronization ML Evaluation Report (Phase 9)

**Model Version:** `v2.0.0` (Conventional Machine Learning only — `HistGradientBoostingClassifier` & `HistGradientBoostingRegressor`, scikit-learn `1.9.1`; zero LLMs/GenAI)  
**Dataset:** TravisTorrent `final-2017-01-25` (`DOI: 10.6084/m9.figshare.19314170`, SHA-256 `53c609755818de02a016077927e9829d7765e182dd3d3b1cd8c550c7f0ea75ed`)  
**Verification Status:** **`VERIFIED`** (independently recalculated end-to-end from raw `final-2017-01-25.csv.gz` and serialized `models/*_portable.joblib` weights — see [`POST_SYNC_INDEPENDENT_ML_VERIFICATION.md`](./POST_SYNC_INDEPENDENT_ML_VERIFICATION.md))

---

## 1. Dataset & Split Integrity

- **Aggregation:** `3,881,992` raw job rows -> `925,897` unique builds (`tr_build_id`) across `948` repositories (`Python`, `Ruby`, `Java`, `Go`, `2011-04-16` to `2016-08-31 UTC`).
- **Integrity:** `0` conflicting job-status builds, `0` duplicate `tr_build_id` post-collapse, `0` unparseable timestamps, `0` post-build `tr_log_*` features in `FULL` (57) or `PORTABLE` (48), `0` cross-split shared build IDs.
- **Chronological 70 / 15 / 15 Splits:**
  - **Classifier (`passed` vs `failed`, `N = 858,368`):** Train `600,857` (`20.51%` fail), Validation `128,755` (`16.26%` fail), Untouched Holdout Test `128,756` (`17.91%` fail).
  - **Runtime Regressor (`duration > 0`, `<= Train p99.9 = 38,086.89s`, `N = 920,219`):** Train `644,153`, Validation `138,033`, Untouched Holdout Test `138,033`.

---

## 2. Failure Classification Results (`models/failure_portable.joblib`)

All operating thresholds (`τ = 0.072649` high-recall 90%, `τ = 0.365481` F1-optimal) were selected strictly on the second chronological half of the Validation split (`N = 64,378`), with zero holdout peeking.

| Split & Operating Point | `N` | ROC-AUC | PR-AUC | Accuracy | Precision | Recall | F1 | Specificity | FPR | FNR | ECE | Confusion Matrix (`TN / FP / FN / TP`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Validation (`τ=0.3655`)** | `128,755` | `0.9030` | `0.7654` | `90.33%` | `73.25%` | `63.85%` | `0.6823` | `95.47%` | `4.53%` | `36.15%` | `0.34%` | `102,938 / 4,881 / 7,568 / 13,368` |
| **Holdout (`τ=0.3655`, Val-F1)** | `128,756` | **`0.8964`** | **`0.7662`** | **`89.19%`** | **`72.27%`** | **`64.32%`** | **`0.6806`** | **`94.62%`** | **`5.38%`** | **`35.68%`** | **`0.61%`** | **`100,013 / 5,689 / 8,226 / 14,828`** |
| **Holdout (`τ=0.5000`, Bayes)** | `128,756` | `0.8964` | `0.7662` | `89.89%` | `81.42%` | `56.40%` | `0.6664` | `97.19%` | `2.81%` | `43.60%` | `0.61%` | `102,734 / 2,968 / 10,051 / 13,003` |
| **Holdout (`τ=0.0726`, Val-90% Rec)** | `128,756` | `0.8964` | `0.7662` | `66.09%` | `33.55%` | `91.14%` | `0.4904` | `60.63%` | `39.37%` | `8.86%` | `0.61%` | `64,083 / 41,619 / 2,042 / 21,012` |
| **Leave-Projects-Out (`190` unseen repos)** | `166,796` | `0.8910` | `0.7473` | `89.66%` | `80.31%` | `53.90%` | `0.6451` | `97.21%` | `2.79%` | `46.10%` | `0.30%` | `133,877 / 3,843 / 13,404 / 15,672` |

---

## 3. Runtime Regression Results (`models/duration_portable.joblib`)

`HistGradientBoostingRegressor(loss="absolute_error")` on `log1p(duration)` (L1 selected over L2 strictly on Validation):

| Split | `N` | MAE (sec) | Median AE (sec) | RMSE (sec) | `R²` | `R² (log)` | Within `±10%` | Within `±25%` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Validation (Portable L1)** | `138,033` | `245.49` | `45.32` | `914.61` | `0.9400` | `0.9136` | `58.11%` | `84.24%` |
| **Holdout Test (Portable L1)** | `138,033` | **`281.57`** | **`56.27`** | **`1,046.81`** | **`0.9209`** | **`0.9185`** | **`60.08%`** | **`85.24%`** |

---

## 4. Offline CI Optimization Replay (`N = 128,755` Builds / `74,993.3` CI Hours)

- **Balanced Pure-Skip (`τ=0.0722`):** `31.31%` wall-clock CI time saved (`23,478h`), `91.20%` failures caught immediately (`1.58%` false-skip rate).
- **Streak-Capped Online Policy (`max_consecutive_skips = 3`):** **`34.22%`** wall-clock CI time saved (**`25,663h`**), `88.96%` caught immediately, **`99.86%`** caught immediately or within at most 1 build.
- **Key Limitation Preserved Honestly:** First-failure-after-pass recall (`29.71%` at `τ=0.3055`) is substantially lower than recovery-after-fail recall (`94.25%`), which is why deterministic 21-rule AST/security fallbacks and the `max_consecutive_skips = 3` cap always override ML skipping.
