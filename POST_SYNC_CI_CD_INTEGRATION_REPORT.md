# Post-Synchronization CI/CD Integration Report (Phase 9)

**Audited Components:** `.github/workflows/ci.yml`, `src/cicd_opt/runtime/collect.py`, `src/cicd_opt/runtime/predict.py`, `src/cicd_opt/cli.py`, `tests/test_runtime_and_api.py`  
**Local Integration Status:** **`LOCALLY VERIFIED`**  
**Remote GitHub Actions Status:** **`UNVERIFIED`** *(awaiting explicit Phase 10 approval to commit and push `sync/925k-optimization`)*

---

## 1. Root-Cause Remediation of the Two Prior GitHub Actions Failures

Both failures observed in the previous remote CI run were reproduced locally under the exact GitHub Actions environment (`GITHUB_REPOSITORY=nagarjunreddyreddy65-alt/CI-CD-PIPELINE`, `GITHUB_REF_NAME=main`, `GITHUB_EVENT_NAME=push`):

1. **`test_git_collector_produces_portable_schema` (`prev_failed = NaN` instead of `0.0`)**
2. **`test_predict_repo_healthy_fast_path_and_safety_override` (`RUN_FULL` instead of `FAST_PATH_SKIP_HEAVY`)**

### Root Cause
`src/cicd_opt/runtime/collect.py` unconditionally read ambient CI environment variables (`GITHUB_REPOSITORY`, `GITHUB_HEAD_REF`, `GITHUB_REF_NAME`, `GITHUB_EVENT_NAME`) even when `collect_git_and_history_features(repo, ...)` was called on a repository path outside `GITHUB_WORKSPACE` (such as a test fixture repo `tmp_path/demo_repo`). On GitHub Actions runners, `project_name` was overwritten with `"nagarjunreddyreddy65-alt/CI-CD-PIPELINE"` while the fixture's history JSON recorded `"demo_repo"`, placing the current build into an empty project group (`prev_failed = NaN`) and forcing `RUN_FULL`. Additionally, `_init_temp_git_repo` relied on host-dependent `git init` default branch naming.

### Minimal Principled Fix
- Added `_is_ci_workspace(repo)` in `src/cicd_opt/runtime/collect.py`: ambient CI environment variables (`GITHUB_*`, `WORKSPACE`, `CHANGE_BRANCH`, `BRANCH_NAME`) are inherited **only** when `repo.resolve() == Path(GITHUB_WORKSPACE).resolve()`.
- Non-workspace repositories derive `project_name` from `git remote get-url origin` (or `repo.name`) and `branch` from `git rev-parse --abbrev-ref HEAD`.
- Missing history continues to emit genuine `NaN` values for `HistGradientBoostingClassifier` (never fabricated as `0.0`).

---

## 2. Deterministic Conservative Safety Guards Added (`predict.py` & `collect.py`)

All six Phase 4/5 safety invariants are enforced with precedence over ML fast-path decisions:
1. **Corrupted history JSON (`corrupted_history_file`):** Caught safely without crashing; forces `RUN_FULL`.
2. **Insufficient project history (`insufficient_project_history:N<3`):** Cold-start or missing history forces conservative `RUN_FULL`.
3. **New branch (`new_branch_no_prior_history`):** Branches with `0` prior completed builds start conservatively with `RUN_FULL`.
4. **Manual workflow run (`manual_workflow_dispatch`):** `GITHUB_EVENT_NAME == "workflow_dispatch"` forces `RUN_FULL`.
5. **Critical paths / previous failure (`critical_paths_modified`, `previous_build_failed`):** Always override ML fast-path.
6. **Consecutive skip limit (`max_consecutive_skips_reached:3`):** Persisted across independent runs and reset upon any `RUN_FULL` execution.

---

## 3. Durable GitHub Actions Workflow Architecture (`.github/workflows/ci.yml`)

Implements the exact 11-step execution flow:
1. `actions/checkout@v4` with `fetch-depth: 50`.
2. `actions/setup-python@v5` (`3.12`) + `pip install -e ".[dev,api]"`.
3. **Mandatory non-skippable gates:** `python -m compileall`, `ruff check`, `bandit -r app src -ll`, and fast unit/leakage/safety/sync pytest suite.
4. `actions/cache/restore@v4` restores `.cicd_opt/ci_history.json` across runs (`ci-history-<branch>-<run_id>` -> `ci-history-<branch>-` -> `ci-history-`).
5. `python -m cicd_opt predict-repo . --mode balanced --history .cicd_opt/ci_history.json --out risk.json --max-skips 3 --min-history 3`.
6. `heavy-integration-suite` runs full `pytest` matrix when `skip_heavy != 'true'` and records measured wall-clock duration.
7. `persist-ci-history` (`if: always()`) executes `python -m cicd_opt record-run` to append actual status (`passed`/`failed`/`skipped`) & measured duration, saves cache via `actions/cache/save@v4`, and uploads `ci-build-history-<run_id>` artifact.

---

## 4. Multi-Run Persistence Integration Test (`LOCALLY VERIFIED`)

`tests/test_runtime_and_api.py` (`6 passed, 0 failed` under simulated GitHub Actions env vars) proves across 5 independent sequential invocations:
- Healthy runs increment persisted `consecutive_skips` (`0 -> 1 -> 2 -> 3`);
- Run 4 enforces `max_consecutive_skips_reached:3` -> `RUN_FULL`;
- Recording a `failed` build resets `consecutive_skips` to `0` and triggers `previous_build_failed` -> `RUN_FULL` on the next run.
