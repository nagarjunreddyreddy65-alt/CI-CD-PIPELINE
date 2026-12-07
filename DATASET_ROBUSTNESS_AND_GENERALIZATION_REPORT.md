# Phase 2 — Dataset Robustness & Generalization Report (`DATASET_ROBUSTNESS_AND_GENERALIZATION_REPORT.md`)

**Dataset Audited (Read-Only):** TravisTorrent `final-2017-01-25.csv.gz` (`DOI: 10.6084/m9.figshare.19314170`, uncompressed `3,556,324,060` bytes, SHA-256 `53c609755818de02a016077927e9829d7765e182dd3d3b1cd8c550c7f0ea75ed`)  
**Model Evaluated (Read-Only, Unmodified):** `models/failure_portable.joblib` (`v2.0.0`, `48` `PORTABLE` features, `τ = 0.365481`)

---

## 1. Split Boundaries & Leakage Audit (`VERIFIED — ZERO LEAKAGE`)

| Task | Train (70%) | Validation (15%) | Holdout Test (15%) | Shared `tr_build_id` | Post-Build `tr_log_*` |
|---|---|---|---|---:|---:|
| **Classifier (`passed` vs `failed`)** | `600,857` (`2011-04-16` -> `2015-11-21`, fail `20.51%`) | `128,755` (`2015-11-21` -> `2016-04-08`, fail `16.26%`) | `128,756` (`2016-04-08` -> `2016-08-31`, fail `17.91%`) | **`0`** | **`0`** |
| **Regressor (`duration > 0`, `<= Train p99.9`)** | `644,153` (`2011-04-16` -> `2015-11-17`) | `138,033` (`2015-11-17` -> `2016-04-06`) | `138,033` (`2016-04-06` -> `2016-08-31`) | **`0`** | **`0`** |

- **Preprocessing Isolation:** Duration outlier cap (`38,086.89s`) was computed strictly on Train (`p99.9`). Calibration selection and threshold selection (`τ = 0.365481`, `0.072649`) were computed strictly on Validation. Holdout was never resampled, rebalanced, or inspected during fitting.
- **Label & Aggregation Consistency:** `3,881,992` job rows collapse to `925,897` unique `tr_build_id` across `948` repos with **`0` conflicting job statuses**, **`0` duplicate `tr_build_id`**, and **`0` unparseable timestamps**.
- **Duplicate Trigger Commits:** `93,176` legitimate CI rebuilds share `(gh_project_name, git_trigger_commit)` across distinct `tr_build_id` runs and are preserved as causal rebuild features (`commit_built_before`, `commit_prev_failed`) rather than discarded.
- **Missing Values & Outliers:** `gh_num_commits_in_push` (`100%` null) is excluded; structural `NaN`s (`tr_prev_build` `30.65%`, `gh_description_complexity` `82.27%`, first-build lag features) are preserved natively for `HistGradientBoosting` without blind zero-filling; rare valid observations are preserved in evaluation.

---

## 2. Generalization to Previously Unseen Repositories (`VERIFIED`)

We evaluated cross-repository generalization through **two independent lenses**:

### Lens A — Chronological Holdout: Seen vs. Completely Unseen Repositories (`failure_portable.joblib`, `τ = 0.365481`)
Out of `787` active repositories in the 2016 Holdout split, `703` appeared in Train (`2011–2015`) and **`84` repositories (`N = 16,615` builds) were completely unseen during training**:

| Holdout Repository Cohort | Repos | Builds (`N`) | Fail Rate | ROC-AUC | PR-AUC | Accuracy | Precision | Recall | F1 | Specificity | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Seen in Train (`2011–2015`)** | `703` | `112,141` | `17.08%` | `0.8903` | `0.7460` | `89.22%` | `71.14%` | `62.03%` | `0.6627` | `94.82%` | `0.53%` |
| **Unseen in Train (New in 2016)** | **`84`** | **`16,615`** | `23.47%` | **`0.9254`** | **`0.8554`** | `89.03%` | **`77.22%`** | **`75.56%`** | **`0.7638`** | `93.17%` | `1.20%` |

### Lens B — Strict Group-Level Leave-Projects-Out (`reports/classification_results.json`, `HGB Full`, `τ = 0.50`)
Training on `757` repositories and evaluating on **`190` completely held-out repositories (`N = 166,796` builds)** achieves **`0.8910` ROC-AUC**, **`0.7473` PR-AUC**, **`89.66%` accuracy**, **`80.31%` precision**, **`53.90%` recall**, and **`0.30%` ECE**.

**Conclusion:** Because `PORTABLE` uses zero repository-ID encodings and relies exclusively on universal causal history and diff signals, the model generalizes robustly to unseen repositories once a repository accumulates `>= 3` historical builds (with cold-start `0`-build repos safely guarded by conservative `RUN_FULL`).

---

## 3. Feature Distribution Shift Audit: Train (`2011–2015`) -> Holdout (`2016`)

Population Stability Index (`PSI`) and Two-Sample Kolmogorov–Smirnov (`KS`) statistics across 11 core pre-build features:

| Feature | Train Missing % | Holdout Missing % | Train Median | Holdout Median | PSI | KS Stat | Drift Classification |
|---|---:|---:|---:|---:|---:|---:|---|
| `proj_broken_rate_20` | `0.122%` | `0.018%` | `0.1500` | `0.1000` | `0.0205` | `0.0512` | **STABLE (`<0.10`)** |
| `proj_fail_rate_20` | `0.122%` | `0.018%` | `0.1000` | `0.1000` | `0.0130` | `0.0387` | **STABLE (`<0.10`)** |
| `br_fail_rate_5` | `7.225%` | `9.116%` | `0.0000` | `0.0000` | `0.0045` | `0.0249` | **STABLE (`<0.10`)** |
| `builds_since_fail` | `0.000%` | `0.000%` | `9.0000` | `10.0000` | `0.0064` | `0.0253` | **STABLE (`<0.10`)** |
| `hours_since_prev_build` | `0.121%` | `0.018%` | `0.9317` | `0.8117` | `0.0070` | `0.0264` | **STABLE (`<0.10`)** |
| `total_churn_log` | `0.000%` | `0.000%` | `0.0000` | `0.0000` | `0.0000` | `0.0082` | **STABLE (`<0.10`)** |
| `total_files_changed` | `0.000%` | `0.000%` | `2.0000` | `2.0000` | `0.0025` | `0.0179` | **STABLE (`<0.10`)** |
| `gh_team_size` | `0.000%` | `0.000%` | `15.0000` | `17.0000` | `0.0613` | `0.1100` | **STABLE (`<0.10`)** |
| `gh_repo_age` | `0.000%` | `0.000%` | `943.83` | `1,357.52` | **`0.2337`** | `0.1701` | **MODERATE (`0.10–0.25`)** |
| `prev_dur_log` | `0.407%` | `0.347%` | `6.3081` | `6.6425` | **`0.1007`** | `0.1418` | **MODERATE (`0.10–0.25`)** |
| `dur_med20_log` | `0.124%` | `0.018%` | `6.3287` | `6.6490` | **`0.1084`** | `0.1507` | **MODERATE (`0.10–0.25`)** |

**Drift Verdict:** **`0` features exhibit significant drift (`PSI >= 0.25`)**. All 8 top failure-history and diff-size predictors are strictly stable (`PSI <= 0.0613`). The 3 moderate shifts (`gh_repo_age`, `prev_dur_log`, `dur_med20_log`) reflect expected multi-year repository maturation and growing CI test suites from 2011 to 2016.
