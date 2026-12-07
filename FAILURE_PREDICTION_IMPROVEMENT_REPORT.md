# Phase 1 — Failure Prediction Diagnostics & Improvement Analysis (`FAILURE_PREDICTION_IMPROVEMENT_REPORT.md`)

**Model Evaluated (Read-Only, Unmodified):** `models/failure_portable.joblib` (`HistGradientBoostingClassifier`, `v2.0.0`, 48 `PORTABLE` pre-build features, production threshold `τ = 0.365481`)  
**Dataset:** TravisTorrent `final-2017-01-25` (`DOI: 10.6084/m9.figshare.19314170`, Validation `N = 128,755`, Untouched Holdout `N = 128,756`)  
**Production Artifact Status:** **100% IMMUTABLE** (SHA-256 `03e70f806d25dfee3fecab0e7e0681ee383900e08c704b9822fab1b4f1af60cf` verified unchanged).

---

## 1. Reproduced Production Holdout Baseline (`τ = 0.365481`, `N = 128,756`)

- **ROC-AUC:** `0.8964` | **PR-AUC:** `0.7662` | **Brier:** `0.0782` | **ECE:** `0.61%`
- **Accuracy:** `89.19%` | **Precision:** `72.27%` | **Recall:** `64.32%` | **F1:** `0.6806`
- **Specificity:** `94.62%` | **FPR:** `5.38%` | **FNR:** `35.68%`
- **Confusion Matrix:** `TN = 100,013`, `FP = 5,689`, `FN = 8,226`, `TP = 14,828`

---

## 2. False-Negative (`FN = 8,226`) & False-Positive (`FP = 5,689`) Feature Cluster Analysis

Comparing feature distributions across the four confusion-matrix quadrants on the untouched holdout reveals the **exact structural root cause** of both error types:

| Quadrant | Count (% Holdout) | After Passing Build (`prev_failed=0`) | After Failing Build (`prev_failed=1`) | Cold Start (`prev_failed=NaN`) | Mean `proj_fail_rate_20` | Mean `br_fail_rate_5` | Mean `builds_since_fail` | Mean `total_files_changed` | Mean `p_fail` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **FN (Missed Failure)** | `8,226` (`6.39%`) | **`84.61%`** | `14.71%` | `0.68%` | `0.1759` | `0.1579` | `13.27` | `10.12` | `0.1556` |
| **TP (Caught Failure)** | `14,828` (`11.52%`) | `16.40%` | **`83.01%`** | `0.59%` | `0.5941` | `0.7761` | `1.62` | `10.07` | `0.7947` |
| **FP (False Alarm)** | `5,689` (`4.42%`) | `25.91%` | **`72.70%`** | `1.39%` | `0.3619` | `0.5713` | `1.92` | `9.45` | `0.5513` |
| **TN (Correct Pass)** | `100,013` (`77.68%`) | **`95.69%`** | `4.11%` | `0.20%` | `0.0927` | `0.0655` | `51.12` | `6.40` | `0.0745` |

### Key Diagnostic Findings
1. **False Negatives Cluster Strongly Around First-Time Regressions (`84.61%` of all FNs):** `6,960` of `8,226` missed failures occurred immediately after a passing build in otherwise healthy repositories (mean `13.27` builds since the prior failure; mean `p_fail = 0.1556`). Pre-build metadata (git diff size, file counts, commit history) cannot observe semantic logic bugs or external dependency outages before running tests.
2. **False Positives Cluster Around Build Recoveries (`72.70%` of all FPs):** `4,136` of `5,689` false alarms occurred right after a failing build (`prev_failed = 1`) where the developer's fix succeeded. In CI gating, these FPs are **operationally benign** (they merely run the full test suite on a fix commit, which is desirable!).
3. **Diff Size Signal on FNs vs TNs:** Missed failures still exhibit larger diffs than True Negatives (`10.12` vs `6.40` files changed; `src_without_tests` `5.25%` vs `3.44%`), explaining why the model's `p_fail` on FNs (`0.1556`) is more than double its `p_fail` on TNs (`0.0745`) — enabling high recall when using the lower CI skip gate (`τ = 0.0722`).

---

## 3. Validation-Only Multi-Threshold Sensitivity Analysis (`N = 128,755`)

All threshold trade-offs below were computed strictly on the **Validation split** (`16.26%` fail rate; Holdout was NOT consulted for threshold selection):

| Validation Threshold (`τ`) | Precision | Recall | F1-Score | Specificity | FPR | FNR | Validation CM (`TN / FP / FN / TP`) | Operational Role |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| `0.0500` | `28.76%` | `93.68%` | `0.4401` | `54.93%` | `45.07%` | `6.32%` | `59,230 / 48,589 / 1,323 / 19,613` | Ultra-conservative skip gate |
| **`0.072649`** | **`34.64%`** | **`89.81%`** | `0.4999` | `67.09%` | `32.91%` | `10.19%` | `72,335 / 35,484 / 2,134 / 18,802` | **High-Recall CI Skip Gate (`~90%` recall)** |
| `0.1000` | `41.21%` | `85.44%` | `0.5560` | `76.33%` | `23.67%` | `14.56%` | `82,299 / 25,520 / 3,048 / 17,888` | Aggressive CI skip gate |
| `0.1500` | `50.88%` | `79.22%` | `0.6197` | `85.15%` | `14.85%` | `20.78%` | `91,808 / 16,011 / 4,350 / 16,586` | Recall-leaning triage |
| `0.2000` | `58.42%` | `74.59%` | `0.6552` | `89.69%` | `10.31%` | `25.41%` | `96,706 / 11,113 / 5,320 / 15,616` | Balanced triage |
| `0.2500` | `63.93%` | `70.90%` | `0.6724` | `92.23%` | `7.77%` | `29.10%` | `99,446 / 8,373 / 6,093 / 14,843` | High-recall F1 neighborhood |
| `0.3000` | `68.03%` | `67.89%` | `0.6796` | `93.81%` | `6.19%` | `32.11%` | `101,140 / 6,679 / 6,723 / 14,213` | Near-optimal F1 |
| **`0.365481`** | **`73.25%`** | **`63.85%`** | **`0.6823`** | **`95.47%`** | **`4.53%`** | **`36.15%`** | **`102,938 / 4,881 / 7,568 / 13,368`** | **Immutable Production Alert Threshold (Val-F1 Peak)** |
| `0.4000` | `75.79%` | `61.54%` | `0.6793` | `96.18%` | `3.82%` | `38.46%` | `103,703 / 4,116 / 8,051 / 12,885` | Precision-leaning alert |
| `0.5000` | `82.56%` | `55.62%` | `0.6646` | `97.72%` | `2.28%` | `44.38%` | `105,360 / 2,459 / 9,292 / 11,644` | Bayes accuracy-maximizing point |
| `0.6000` | `87.42%` | `50.26%` | `0.6382` | `98.60%` | `1.40%` | `49.74%` | `106,305 / 1,514 / 10,414 / 10,522` | High-confidence failure alert |
| `0.7000` | `91.46%` | `44.57%` | `0.5993` | `99.19%` | `0.81%` | `55.43%` | `106,948 / 871 / 11,605 / 9,331` | Very high precision only |

**Operational Recommendation (Zero Production Artifact Change):** Do **NOT** lower the production classification alert threshold (`0.365481`) just to inflate recall — lowering `τ` to `0.0726` cuts precision from `73.25%` to `34.64%` and raises FPR 7x (`4.53% -> 32.91%`). The system already implements the superior **two-operating-point architecture**: `τ = 0.365481` for high-precision developer failure alerts, and `τ = 0.0722` (plus 21 deterministic safety rules & `max_consecutive_skips = 3`) for CI heavy-stage fast-path gating.

---

## 4. Calibration, History-Size, Chronological & Per-Repository Diagnostics (Holdout `N = 128,756`)

### A. 10-Bin Probability Calibration (`ECE = 0.61%`)
Across all 10 deciles, predicted probability closely tracks observed failure frequency: decile `0.0–0.1` (`N = 78,438`, mean pred `0.0414` vs observed `0.0382`, gap `0.0032`), decile `0.5–0.6` (`0.5499` vs `0.5521`, gap `0.0021`), and decile `0.9–1.0` (`0.9703` vs `0.9806`, gap `0.0103`). Largest local overestimation is a modest `2.84%` in the `0.3–0.4` transition decile (`N = 4,356`).

### B. Performance by Build History Size
| Prior Project Builds | `N` | Fail Rate | ROC-AUC | PR-AUC | Precision | Recall | F1 | FPR | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`0` (Cold Start)** | `23` | `56.52%` | **`0.6692`** | `0.7156` | `59.09%` | `100.00%` | `0.7429` | **`90.00%`** | `16.80%` |
| `1–5` Builds | `134` | `37.31%` | `0.9255` | `0.8398` | `76.67%` | `92.00%` | `0.8364` | `16.67%` | `7.59%` |
| `6–20` Builds | `433` | `23.79%` | `0.9239` | `0.8723` | `81.13%` | `83.50%` | `0.8230` | `6.06%` | `4.27%` |
| `21–100` Builds | `2,729` | `17.33%` | `0.9392` | `0.8647` | `81.99%` | `75.05%` | `0.7837` | `3.46%` | `1.38%` |
| `101–500` Builds | `18,581` | `14.47%` | `0.9011` | `0.7479` | `73.11%` | `63.91%` | `0.6820` | `3.98%` | `0.87%` |
| `>500` Builds | `106,856` | `18.46%` | `0.8934` | `0.7645` | `71.87%` | `63.92%` | `0.6766` | `5.67%` | `0.60%` |

*Insight:* Cold-start builds (`0` prior builds) suffer `0.6692` ROC-AUC and `90.00%` FPR, empirically validating our Phase 4/5 conservative `min_history_builds = 3` safety rule forcing `RUN_FULL` on new repositories.

### C. Chronological Stability Across Holdout Months (`2016-04` -> `2016-08`)
Performance remains stable across all 5 untouched holdout months: ROC-AUC `0.8844` (`2016-04`) -> `0.8998` (`2016-05`) -> `0.9007` (`2016-06`) -> `0.8970` (`2016-07`) -> `0.8956` (`2016-08`), with ECE staying below `0.92%` in every month.

### D. Repository-Level Heterogeneity (`321` Eligible Holdout Repos, `>= 50` Builds & `>= 5` Failures)
- **Per-repo ROC-AUC:** `p10 = 0.5715`, `p25 = 0.6644`, **`median = 0.7863`**, `p75 = 0.8602`, `p90 = 0.9130` (`150/321` repos `>= 0.80`).
- **Per-repo Recall at `τ = 0.3655`:** `p10 = 0.0000`, `p25 = 0.1667`, **`median = 0.3816`**, `p75 = 0.6111`, `p90 = 0.8293` (`164/321` repos `< 0.40`, concentrated in ultra-stable repositories where rare failures are unpredictable single-commit regressions). This confirms why deterministic AST test selection and streak-capped full-suite runs are mandatory alongside ML scoring.
