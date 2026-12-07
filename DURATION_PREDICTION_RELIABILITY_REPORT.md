# Phase 5 — Duration Prediction Reliability Report (`DURATION_PREDICTION_RELIABILITY_REPORT.md`)

**Model Evaluated (Read-Only, Unmodified):** `models/duration_portable.joblib` (`HistGradientBoostingRegressor(loss="absolute_error")` on `log1p(duration)`, `v2.0.0`, 48 `PORTABLE` features, Train p99.9 cap `38,086.89s`)  
**Production Artifact Status:** **100% IMMUTABLE** (SHA-256 `fd316e39b1e27197894baa247d6c5a69d562042069ba5605666670921dc2363f` verified unchanged).

---

## 1. Overall Validation vs. Untouched Holdout Reliability

| Split | `N` | Actual Median | Actual Mean | MAE (sec) | Median AE (sec) | RMSE (sec) | `R²` | `R² (log)` | Mean APE | Median APE | Within `±10%` | Within `±25%` | Within `±50%` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Validation** | `138,033` | `600.0s` | `1,787.5s` | `245.49` | `45.32` | `914.61` | `0.9400` | `0.9136` | `59.50%` | `7.98%` | `58.11%` | `84.24%` | `93.30%` |
| **Holdout Test** | `138,033` | `769.0s` | `1,963.8s` | **`281.57`** | **`56.27`** | **`1,046.81`** | **`0.9209`** | **`0.9185`** | `38.28%` | **`7.53%`** | **`60.08%`** | **`85.24%`** | **`93.71%`** |

*Note:* Predicted duration is strictly a pre-execution estimate and is never substituted for actual measured CI execution duration in telemetry or dashboard averages.

---

## 2. Error Stratification by Build Duration Bucket (Holdout `N = 138,033`)

| Duration Bucket | `N` (% Holdout) | Median Actual | MAE (sec) | Median AE (sec) | RMSE (sec) | Median APE | Within `±10%` | Within `±25%` | Within `±50%` | Share of Total MSE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Short (`< 120s`)** | `12,307` (`8.92%`) | `70.0s` | `103.65` | `7.44` | `536.57` | `11.81%` | `44.45%` | `73.19%` | `82.86%` | `2.34%` |
| **Medium (`120–1,200s`)** | `73,874` (`53.52%`) | `516.0s` | `97.90` | `35.62` | `445.43` | `7.82%` | `58.98%` | `85.52%` | `94.16%` | `9.69%` |
| **Long (`1,200–6,000s`)** | `42,363` (`30.69%`) | `2,073.0s` | `316.11` | `138.29` | `772.73` | `6.37%` | `65.79%` | `88.09%` | `95.74%` | `16.72%` |
| **Very Long (`>= 6,000s`)** | `9,489` (`6.87%`) | `10,820.0s` | `1,788.00` | `808.44` | `3,369.93` | `6.98%` | `63.37%` | `86.00%` | `95.26%` | **`71.24%`** |

### Extreme-Tail RMSE Dominance Finding
- Just **`5,136` builds (`3.72%` of holdout) with duration `>= 10,000s`** contribute **`61.31%` of total squared error (MSE)**.
- Overall RMSE drops from **`1,046.81s` down to `663.63s`** when excluding the `3.72%` `>= 10,000s` tail, while relative accuracy remains strong even on very long builds (`86.00%` within `±25%`, `Median APE = 6.98%`).
- Conversely, **Short (`< 120s`)** builds show elevated `Mean APE = 235.92%` (`Median AE = 7.44s`) because sudden early-failing builds in normally long-running repositories finish in seconds while the model predicts the repository's normal full-suite duration.

---

## 3. Error Stratification by Build History Size, Chronological Month & Repository

### A. By Build History Size (Holdout `N = 138,033`)
| Prior Project Builds | `N` | MAE (sec) | Median AE (sec) | RMSE (sec) | `R²` | Median APE | Within `±25%` | Within `±50%` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`0` (Cold Start)** | `29` | `539.58` | `147.15` | `1,634.27` | **`-0.0881`** | `70.87%` | **`13.79%`** | `24.14%` |
| `1–5` Builds | `156` | `207.38` | `27.98` | `717.54` | `0.5697` | `12.90%` | `70.51%` | `83.97%` |
| `6–20` Builds | `460` | `96.87` | `25.35` | `270.66` | `0.8702` | `10.83%` | `77.17%` | `89.35%` |
| `21–100` Builds | `2,917` | `101.75` | `24.74` | `353.49` | `0.8646` | `8.59%` | `83.51%` | `93.04%` |
| `>100` Builds | `134,471` | `286.13` | `57.50` | `1,058.63` | `0.9208` | `7.48%` | `85.34%` | `93.77%` |

*Insight:* Cold-start duration predictions (`0` prior builds) are unreliable (`R² = -0.0881`, `13.79%` within `±25%`), recovering dramatically after even `1–5` historical builds (`70.51%` within `±25%`).

### B. Chronological Stability Across Holdout Months (`2016-04` -> `2016-08`)
`R²` remains between `0.9061` and `0.9390` across all 5 holdout months (`Within ±25%` consistently `85.03%–85.84%`, `Within ±50%` `93.59%–93.80%`).

### C. Per-Repository Reliability (`452` Holdout Repos with `>= 50` Builds)
- **Per-repo MAE:** `p10 = 26.05s`, `p25 = 45.47s`, **`median = 95.27s`**, `p75 = 239.35s`, `p90 = 613.81s`.
- **Per-repo Within `±25%`:** `p10 = 70.28%`, `p25 = 80.99%`, **`median = 87.60%`**, `p75 = 93.28%`, `p90 = 96.68%`.
