# Post-Synchronization Pre-Remediation Git State (Phase 1 Read-Only Audit)

**Recorded Timestamp:** `2026-12-07T18:20:00+05:30`  
**Audit Mode:** Strictly read-only inspection prior to Phase 4–7 verification and remediation.

---

## 1. Repository & Branch Pointers

- **Working Directory:** `<REPO_ROOT>`
- **Git Top-Level:** `<REPO_ROOT>`
- **Current Active Branch:** `sync/925k-optimization`
- **`HEAD` Commit:** `d38387708a2aba9c6f0df2ac001421bc5862fa79`
- **Local `main` Branch Commit:** `d38387708a2aba9c6f0df2ac001421bc5862fa79` *(intact, matches `origin/main`)*
- **Remote `origin/main` Commit:** `d38387708a2aba9c6f0df2ac001421bc5862fa79` *(intact)*
- **Local `sync/925k-optimization` Base Commit:** `d38387708a2aba9c6f0df2ac001421bc5862fa79` *(staged changes uncommitted)*
- **Preserved Backup Branch (`backup/pre-925k-sync-20261207`):** `c3b0853527406ffc939ae87c81879d377c433c5c` *(intact)*
- **Other Branches Observed:**
  - `final-audit-remediation` -> `7e14b40`
  - `remotes/origin/fix/aikido-security-sast-194710475-en8k` -> `bb4753c`

---

## 2. Manifest & Report Presence Verification

- `SELECTIVE_ML_SYNCHRONIZATION_MANIFEST.md`: **PRESENT** (`78,751` bytes, SHA-256 `e4012a674e9f7ada3c3e7c5280d0f312bd1cb486b1a3d19bf3316d4c59ce2abd`)
- `SELECTIVE_ML_SYNCHRONIZATION_REPORT.md`: **PRESENT** (`32,298` bytes, SHA-256 `db96e0e3f40c962998541efa04fb6c09cf8c2dc5b4794bd13359b72cef0f2cf0`)
- Protected file hash ledger saved to [`POST_SYNC_PROTECTED_FILE_HASHES.txt`](./POST_SYNC_PROTECTED_FILE_HASHES.txt).

---

## 3. Staged Files on `sync/925k-optimization` (`63` Files Total)

### Added (`A` — 39 staged files)
1. `DEMO_CONTAINER_GUIDE.md`
2. `DHI_MIGRATION_REPORT.md`
3. `INDEX.md`
4. `LIVE_WORKFLOW_DEMO.md`
5. `README_WORKFLOW_DEMO.md`
6. `SELECTIVE_ML_SYNCHRONIZATION_MANIFEST.md`
7. `SELECTIVE_ML_SYNCHRONIZATION_REPORT.md`
8. `WORKFLOW_DEMONSTRATION.md`
9. `app/static/graphs/06_confusion_matrix_holdout.png`
10. `app/static/graphs/07_model_comparison_precision_recall_f1.png`
11. `app/static/graphs/08_threshold_performance_analysis.png`
12. `app/static/graphs/09_dataset_status_and_language_distribution.png`
13. `app/static/graphs/10_missing_value_and_duration_outliers.png`
14. `app/static/graphs/11_prebuild_feature_correlation_matrix.png`
15. `app/static/graphs/12_temporal_drift_and_optimization_policies.png`
16. `reports/dataset_quality_report.json`
17. `reports/figures/06_confusion_matrix_holdout.png`
18. `reports/figures/07_model_comparison_precision_recall_f1.png`
19. `reports/figures/08_threshold_performance_analysis.png`
20. `reports/figures/09_dataset_status_and_language_distribution.png`
21. `reports/figures/10_missing_value_and_duration_outliers.png`
22. `reports/figures/11_prebuild_feature_correlation_matrix.png`
23. `reports/figures/12_temporal_drift_and_optimization_policies.png`
24. `scripts/benchmark_baseline.py`
25. `scripts/benchmark_e2e.py`
26. `scripts/generate_925k_evaluation_graphs.py`
27. `scripts/verify_travistorrent_925k.py`
28. `tests/test_925k_selective_sync.py`
29. `tests/test_ci_runner_integration.py`
30. `tests/test_dashboard_routes.py`
31. `tests/test_feature_extractor.py`
32. `tests/test_lifecycle_and_integrity.py`
33. `tests/test_lifecycle_state_machine.py`
34. `tests/test_master_remediation.py`
35. `tests/test_ml_models.py`
36. `tests/test_model_manager.py`
37. `tests/test_predictions_api.py`
38. `tests/test_remediation_p0_p1.py`
39. `tests/test_scenarios_e2e.py`

### Modified (`M` — 24 staged files)
1. `.env.example`
2. `app/api/routes/predictions.py`
3. `app/core/config.py`
4. `app/database/seed.py`
5. `app/main.py`
6. `app/ml/failure_predictor.py`
7. `app/ml/models/model_metadata.json`
8. `app/security/scanner.py`
9. `app/static/graphs/01_confusion_matrix.png`
10. `app/templates/ai_insights.html`
11. `app/templates/overview.html`
12. `bridge/base/backend-deployment.yaml`
13. `bridge/base/db-deployment.yaml`
14. `configs/default.yaml`
15. `pyproject.toml`
16. `scripts/sync_model_registry.py`
17. `src/cicd_opt/classify.py`
18. `src/cicd_opt/config.py`
19. `src/cicd_opt/data.py`
20. `src/cicd_opt/metrics.py`
21. `src/cicd_opt/plots.py`
22. `src/cicd_opt/replay.py`
23. `src/cicd_opt/runtime/collect.py`
24. `src/cicd_opt/splits.py`

---

## 4. Unstaged Modifications (`0` Files)

- `git diff --name-status` returned **`0` unstaged modifications** at audit start.

---

## 5. Untracked Working-Tree Files (`49` Files, Unstaged & Preserved)

- `research/**` (`42` files — historical Phase 3 research scripts, figures, and candidate models)
- `scratch/**` (`7` files — local diagnostic scripts)
- Ignored local files confirmed NOT tracked and NOT staged: `.env` (not present/ignored), `autonomous_devops_local.db` (gitignored), `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`.

---

## 6. Discrepancy Check

- **Zero discrepancies** between expected baseline (`d38387708a2aba9c6f0df2ac001421bc5862fa79`), backup branch (`c3b0853527406ffc939ae87c81879d377c433c5c`), active branch (`sync/925k-optimization`), and staged file count (`63`). Safe to proceed to Phase 2.
