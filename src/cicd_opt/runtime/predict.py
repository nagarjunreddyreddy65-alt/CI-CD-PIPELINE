"""Score a commit/repo at CI start and emit a gating decision + GitHub/Jenkins outputs."""
from __future__ import annotations

import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from cicd_opt.features import PORTABLE
from cicd_opt.runtime.collect import collect_git_and_history_context

CRITICAL_PATH_TOKENS = (
    "migrations/", "alembic/", "auth", "security", "payment", "billing",
    ".github/workflows/", "jenkinsfile", "dockerfile", "docker-compose",
    "k8s/", "helm/", "requirements", "pyproject.toml", "poetry.lock",
    "uv.lock", "pipfile", "models.py", ".sql", "jwt", "crypto", "permission",
)


def _fallback_run_full(mode: str, reason: str) -> dict[str, Any]:
    """Deterministic fail-safe decision when ML artifacts or features are unavailable."""
    return {
        "decision": "RUN_FULL",
        "skip_heavy_stages": False,
        "failure_probability": 1.0,
        "risk_threshold": 0.07223,
        "mode": mode,
        "predicted_full_duration_sec": 0.0,
        "estimated_time_saved_sec": 0.0,
        "safety_override": True,
        "fallback_used": True,
        "reasons": [reason],
        "model_version": "fallback-deterministic",
        "evaluated_at": datetime.now(UTC).isoformat(),
    }


def _critical_files_touched(touched: list[str]) -> list[str]:
    flagged = []
    for f in touched:
        low = f.replace("\\", "/").lower()
        if any(tok in low for tok in CRITICAL_PATH_TOKENS):
            flagged.append(f)
    return flagged


def score_dataframe(
    features_df: pd.DataFrame,
    models_dir: Path,
    reports_dir: Path | None = None,
    mode: str = "balanced",
    touched_files: list[str] | None = None,
    consecutive_skips: int = 0,
    max_consecutive_skips: int = 3,
    prior_project_builds: int | None = None,
    prior_branch_builds: int | None = None,
    min_history_builds: int = 3,
    history_corrupted: bool = False,
    event_name: str = "",
) -> dict[str, Any]:
    missing_cols = [c for c in PORTABLE if c not in features_df.columns]
    if missing_cols or len(features_df) == 0:
        return _fallback_run_full(
            mode,
            f"invalid_feature_schema:missing={len(missing_cols)},rows={len(features_df)}",
        )

    try:
        fail_model = joblib.load(models_dir / "failure_portable.joblib")
        dur_model = joblib.load(models_dir / "duration_portable.joblib")
        ordered_df = features_df[PORTABLE]
        p_fail = float(fail_model.predict_proba_pos(ordered_df)[0])
        pred_sec = float(dur_model.predict_seconds(ordered_df)[0])
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError, EOFError) as exc:
        return _fallback_run_full(mode, f"model_load_or_inference_failed:{type(exc).__name__}")

    # Load validation-calibrated replay threshold if available, else fall back to model threshold
    tau = float(fail_model.thresholds.get("high_recall_90", 0.10))
    if reports_dir and (reports_dir / "replay_results.json").exists():
        with open(reports_dir / "replay_results.json", encoding="utf-8") as f:
            rep = json.load(f)
        th_map = rep["ml_policies"]["hgb_portable"]["thresholds_selected_on_validation"]
        key_map = {
            "safety": "safety_90pct_caught",
            "balanced": "balanced_35pct_time_saved",
            "aggressive": "aggressive_45pct_time_saved",
            "fast_path": "fast_path_smoke_35pct_saved",
        }
        tau = float(th_map.get(key_map.get(mode, "balanced_35pct_time_saved"), tau))

    critical = _critical_files_touched(touched_files or [])
    prev_val = features_df["prev_failed"].iloc[0] if "prev_failed" in features_df else None
    prev_failed = bool(pd.notna(prev_val) and prev_val == 1.0)

    reasons: list[str] = []
    safety_override = False
    if history_corrupted:
        safety_override = True
        reasons.append("corrupted_history_file")
    if event_name == "workflow_dispatch":
        safety_override = True
        reasons.append("manual_workflow_dispatch")
    if prior_project_builds is not None and prior_project_builds < min_history_builds:
        safety_override = True
        reasons.append(f"insufficient_project_history:{prior_project_builds}<{min_history_builds}")
    if prior_branch_builds is not None and prior_branch_builds == 0:
        safety_override = True
        reasons.append("new_branch_no_prior_history")
    if critical:
        safety_override = True
        reasons.append(f"critical_paths_modified:{','.join(critical[:3])}")
    if prev_failed:
        safety_override = True
        reasons.append("previous_build_failed")
    if consecutive_skips >= max_consecutive_skips:
        safety_override = True
        reasons.append(f"max_consecutive_skips_reached:{consecutive_skips}")

    if safety_override:
        decision = "RUN_FULL"
    elif p_fail >= tau:
        decision = "RUN_FULL"
        reasons.append(f"risk_above_threshold({p_fail:.4f}>={tau:.4f})")
    else:
        decision = "FAST_PATH_SKIP_HEAVY"
        reasons.append(f"low_risk({p_fail:.4f}<{tau:.4f})")

    return {
        "decision": decision,
        "skip_heavy_stages": decision == "FAST_PATH_SKIP_HEAVY",
        "failure_probability": round(p_fail, 5),
        "risk_threshold": round(tau, 5),
        "mode": mode,
        "predicted_full_duration_sec": round(pred_sec, 1),
        "estimated_time_saved_sec": round(pred_sec * 0.85, 1) if decision == "FAST_PATH_SKIP_HEAVY" else 0.0,
        "safety_override": safety_override,
        "reasons": reasons,
        "model_version": getattr(fail_model, "model_version", "2.0.0"),
        "evaluated_at": datetime.now(UTC).isoformat(),
    }


def predict_for_repo(
    repo: Path,
    models_dir: Path,
    reports_dir: Path | None = None,
    history_path: Path | None = None,
    output_json: Path | None = None,
    mode: str = "balanced",
    max_consecutive_skips: int = 3,
    min_history_builds: int = 3,
) -> dict[str, Any]:
    ctx = collect_git_and_history_context(repo, history_path=history_path)
    result = score_dataframe(
        ctx.features,
        models_dir=models_dir,
        reports_dir=reports_dir,
        mode=mode,
        touched_files=ctx.touched_files,
        consecutive_skips=ctx.consecutive_skips,
        max_consecutive_skips=max_consecutive_skips,
        prior_project_builds=ctx.prior_project_builds,
        prior_branch_builds=ctx.prior_branch_builds,
        min_history_builds=min_history_builds,
        history_corrupted=ctx.history_corrupted,
        event_name=ctx.event_name,
    )
    result["touched_files_count"] = len(ctx.touched_files)
    result["project"] = ctx.project_name
    result["branch"] = ctx.branch
    result["prior_project_builds"] = ctx.prior_project_builds
    result["prior_branch_builds"] = ctx.prior_branch_builds
    result["consecutive_skips"] = ctx.consecutive_skips
    result["history_corrupted"] = ctx.history_corrupted

    if output_json:
        output_json.parent.mkdir(parents=True, exist_ok=True)
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)

    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"decision={result['decision']}\n")
            f.write(f"skip_heavy={'true' if result['skip_heavy_stages'] else 'false'}\n")
            f.write(f"failure_probability={result['failure_probability']}\n")
            f.write(f"predicted_duration_sec={result['predicted_full_duration_sec']}\n")

    return result
