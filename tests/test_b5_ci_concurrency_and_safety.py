"""Regression tests for Workgroup B5: CI Concurrency, Per-Branch Skip Streak & Critical Paths."""

from __future__ import annotations

import json
from pathlib import Path

from app.ml.feature_extractor import FeatureExtractor
from cicd_opt.runtime.collect import collect_git_and_history_context
from cicd_opt.runtime.predict import score_dataframe

REPO_ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = REPO_ROOT / "models"


def test_ci_workflow_enforces_non_cancelling_per_ref_concurrency():
    ci_yml = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "concurrency:" in ci_yml
    assert "cancel-in-progress: false" in ci_yml


def test_critical_path_tokens_force_run_full_on_manifests_and_db_models():
    df = FeatureExtractor.extract_features(
        changed_files_count=1,
        lines_added=2,
        lines_deleted=1,
        affected_modules_count=1,
        selected_tests_count=1,
    ).to_portable_dataframe()

    for path in [
        "requirements.txt",
        "pyproject.toml",
        "app/database/models.py",
        "db/migrations/001_init.sql",
        "app/core/jwt_helper.py",
    ]:
        res = score_dataframe(
            df,
            models_dir=MODELS_DIR,
            touched_files=[path],
            prior_project_builds=10,
            prior_branch_builds=5,
        )
        assert res["decision"] == "RUN_FULL", f"{path} should force RUN_FULL"
        assert res["safety_override"] is True
        assert any("critical_paths_modified" in r for r in res["reasons"])


def test_consecutive_skips_scoped_per_branch(tmp_path: Path):
    hist_path = tmp_path / "ci_history.json"
    # First collect to get the exact repo project_name & current branch
    base_ctx = collect_git_and_history_context(REPO_ROOT, history_path=None)
    other_branch = "other-feature-branch-xyz"
    assert base_ctx.branch != other_branch

    # 3 consecutive skips on OTHER branch should NOT count against current branch
    hist_records = [
        {"project": base_ctx.project_name, "branch": base_ctx.branch, "decision": "RUN_FULL", "status": "passed"},
        {"project": base_ctx.project_name, "branch": other_branch, "decision": "FAST_PATH_SKIP_HEAVY", "status": "skipped"},
        {"project": base_ctx.project_name, "branch": other_branch, "decision": "FAST_PATH_SKIP_HEAVY", "status": "skipped"},
        {"project": base_ctx.project_name, "branch": other_branch, "decision": "FAST_PATH_SKIP_HEAVY", "status": "skipped"},
    ]
    hist_path.write_text(json.dumps(hist_records), encoding="utf-8")

    ctx = collect_git_and_history_context(REPO_ROOT, history_path=hist_path)
    assert ctx.consecutive_skips == 0
