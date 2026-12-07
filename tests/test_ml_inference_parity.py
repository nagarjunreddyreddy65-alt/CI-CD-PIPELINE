"""Regression tests for Workgroup B1: ML Inference Parity & Safe Fallback."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from app.ml.feature_extractor import FeatureExtractor
from cicd_opt.features import PORTABLE
from cicd_opt.runtime.predict import score_dataframe

REPO_ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = REPO_ROOT / "models"
APP_MODELS_DIR = REPO_ROOT / "app" / "ml" / "models"


def test_to_portable_dataframe_preserves_exact_48_columns_and_unobserved_nans():
    feats = FeatureExtractor.extract_features(
        changed_files_count=2,
        lines_added=15,
        lines_deleted=5,
        affected_modules_count=1,
        selected_tests_count=3,
        historical_failure_rate=0.10,
        previous_execution_duration=45.0,
    )
    df = feats.to_portable_dataframe(now=datetime(2026, 12, 8, 12, 0, tzinfo=UTC))

    assert list(df.columns) == list(PORTABLE)
    assert df.shape == (1, 48)

    # Truly unobserved repository/history fields MUST remain NaN, not fabricated constants
    for col in [
        "gh_team_size",
        "gh_repo_age",
        "gh_repo_num_commits",
        "proj_build_idx_log",
        "hours_since_prev_build",
        "br_build_idx_log",
        "prev_failed",
        "proj_fail_rate_5",
        "proj_fail_rate_20",
        "builds_since_fail",
        "dur_med5_log",
        "dur_med20_log",
        "commit_prev_failed",
    ]:
        assert pd.isna(df[col].iloc[0]), f"Expected {col} to remain NaN when unobserved"


def test_portable_and_application_models_produce_identical_predictions_on_same_df():
    feats = FeatureExtractor.extract_features(
        changed_files_count=3,
        lines_added=20,
        lines_deleted=8,
        affected_modules_count=2,
        selected_tests_count=4,
        historical_failure_rate=0.15,
        previous_execution_duration=120.0,
        previous_build_failed=0.0,
        rolling_fail_rate_5=0.20,
        rolling_fail_rate_20=0.15,
        builds_since_fail=4.0,
    )
    fixed_now = datetime(2026, 12, 8, 12, 0, tzinfo=UTC)
    df = feats.to_portable_dataframe(now=fixed_now)

    raw_fail = joblib.load(MODELS_DIR / "failure_portable.joblib")
    raw_dur = joblib.load(MODELS_DIR / "duration_portable.joblib")
    app_fail = joblib.load(APP_MODELS_DIR / "failure_predictor.joblib")
    app_dur = joblib.load(APP_MODELS_DIR / "runtime_predictor.joblib")

    p_raw = float(raw_fail.predict_proba_pos(df)[0])
    p_app = float(app_fail.portable_artifact.predict_proba_pos(df)[0])
    d_raw = float(raw_dur.predict_seconds(df)[0])
    d_app = float(app_dur.portable_artifact.predict_seconds(df)[0])

    assert 0.0 <= p_raw <= 1.0
    assert np.isclose(p_raw, p_app, atol=1e-12)
    assert np.isclose(d_raw, d_app, atol=1e-12)


def test_score_dataframe_safe_fallback_on_missing_or_corrupt_model(tmp_path: Path):
    feats = FeatureExtractor.extract_features(
        changed_files_count=1,
        lines_added=5,
        lines_deleted=1,
        affected_modules_count=1,
        selected_tests_count=1,
    )
    df = feats.to_portable_dataframe()

    res_missing = score_dataframe(df, models_dir=tmp_path)
    assert res_missing["decision"] == "RUN_FULL"
    assert res_missing["skip_heavy_stages"] is False
    assert res_missing["safety_override"] is True
    assert res_missing["fallback_used"] is True
    assert any("model_load_or_inference_failed" in r for r in res_missing["reasons"])

    # Invalid/missing feature schema also triggers safe deterministic fallback
    res_bad_schema = score_dataframe(pd.DataFrame([{"only_one_col": 1.0}]), models_dir=MODELS_DIR)
    assert res_bad_schema["decision"] == "RUN_FULL"
    assert res_bad_schema["safety_override"] is True
    assert any("invalid_feature_schema" in r for r in res_bad_schema["reasons"])
