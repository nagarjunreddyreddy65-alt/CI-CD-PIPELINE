"""Comprehensive verification tests for the Selective 925,897-Build ML, Dataset,
Visualization, and Dashboard Synchronization (`sync/925k-optimization`).
"""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app
from app.ml.feature_extractor import FeatureExtractor
from app.ml.model_manager import ModelManager
from cicd_opt.config import load_config
from cicd_opt.data import (
    BUILD_COLS,
    EXPECTED_FINAL_2017_01_25_SHA256,
    prepare,
    sha256_uncompressed,
)
from cicd_opt.features import FULL, PORTABLE

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_dataset_manifest_and_quality_forensics():
    """Verify official 925,897-build dataset manifest, SHA-256, and zero cross-split leakage."""
    manifest = json.loads((REPO_ROOT / "reports" / "dataset_manifest.json").read_text(encoding="utf-8"))
    qual = json.loads((REPO_ROOT / "reports" / "dataset_quality_report.json").read_text(encoding="utf-8"))

    assert manifest["source_sha256"] == EXPECTED_FINAL_2017_01_25_SHA256
    assert manifest["job_rows"] == 3_881_992
    assert manifest["builds"] == 925_897
    assert manifest["projects"] == 948

    assert qual["dataset_identity"]["sha256_verified"] is True
    assert qual["dataset_identity"]["uncompressed_bytes"] == 3_556_324_060
    assert qual["aggregation_integrity"]["conflicting_job_status_builds"] == 0
    assert qual["aggregation_integrity"]["duplicate_build_ids_after_collapse"] == 0
    assert qual["chronological_split_verification"]["cross_split_shared_build_ids"] == 0
    assert qual["chronological_split_verification"]["temporal_ordering_strict"] is True


def test_leakage_free_prebuild_feature_contract():
    """Ensure post-build tr_log_* columns and 100%-null gh_num_commits_in_push never enter model features."""
    assert not any(c.startswith("tr_log_") for c in BUILD_COLS)
    assert not any(c.startswith("tr_log_") for c in FULL)
    assert not any(c.startswith("tr_log_") for c in PORTABLE)
    assert "gh_num_commits_in_push" not in FULL
    assert "gh_num_commits_in_push" not in PORTABLE
    assert "tr_status" not in FULL
    assert "tr_duration" not in FULL
    assert len(FULL) == 57
    assert len(PORTABLE) == 48


def test_portable_csv_gz_loader_and_env_override(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Verify `prepare()` transparently handles `.csv.gz` archives and `TRAVISTORRENT_RAW_CSV`."""
    rows = []
    for job_idx, (bid, dt, status, dur) in enumerate(
        [
            (101, "2016-01-01 10:00:00", "passed", 120),
            (101, "2016-01-01 10:00:00", "passed", 120),  # duplicate job row for same build
            (102, "2016-01-02 11:00:00", "failed", 240),
        ]
    ):
        row = {c: 0 for c in BUILD_COLS}
        row.update(
            {
                "tr_build_id": bid,
                "tr_build_number": bid - 100,
                "tr_prev_build": 101 if bid == 102 else None,
                "gh_project_name": "org/repo",
                "gh_lang": "python",
                "git_branch": "main",
                "git_trigger_commit": f"sha{job_idx}",
                "gh_is_pr": False,
                "gh_by_core_team_member": True,
                "gh_build_started_at": dt,
                "git_prev_commit_resolution_status": "merge_found",
                "tr_status": status,
                "tr_duration": dur,
            }
        )
        rows.append(row)

    csv_bytes = pd.DataFrame(rows)[BUILD_COLS].to_csv(index=False).encode("utf-8")
    gz_path = tmp_path / "sample.csv.gz"
    with gzip.open(gz_path, "wb") as gf:
        gf.write(csv_bytes)

    monkeypatch.setenv("TRAVISTORRENT_RAW_CSV", str(gz_path))
    cfg = load_config()
    assert cfg.raw_csv == gz_path.resolve()

    df = prepare(gz_path, tmp_path / "data", tmp_path / "reports", chunksize=2, hash_file=True)
    assert len(df) == 2
    assert list(df["tr_build_id"]) == [101, 102]

    saved_manifest = json.loads((tmp_path / "reports" / "dataset_manifest.json").read_text(encoding="utf-8"))
    exp_sha, exp_len = sha256_uncompressed(gz_path)
    assert saved_manifest["source_sha256"] == exp_sha
    assert saved_manifest["source_bytes"] == exp_len
    assert saved_manifest["job_rows"] == 3
    assert saved_manifest["builds"] == 2


def test_v2_model_inference_thresholds_and_live_table_purity():
    """Verify v2.0.0 portable HGB probability range, runtime bounds, and AUTO_SEED_DEMO_RUNS=False."""
    assert settings.AUTO_SEED_DEMO_RUNS is False
    assert settings.RISK_THRESHOLD == pytest.approx(0.3655, abs=1e-4)

    mm = ModelManager()
    assert mm.load_models() is True
    assert mm.failure_predictor.model_version == "v2.0.0"

    low_risk_feat = FeatureExtractor.extract_features(
        changed_files_count=1,
        lines_added=6,
        lines_deleted=2,
        affected_modules_count=1,
        selected_tests_count=4,
        is_sensitive_change=False,
        has_test_file_changes=True,
        historical_failure_rate=0.02,
        previous_execution_duration=45.0,
    )
    high_risk_feat = FeatureExtractor.extract_features(
        changed_files_count=28,
        lines_added=950,
        lines_deleted=410,
        affected_modules_count=9,
        selected_tests_count=24,
        is_sensitive_change=True,
        has_test_file_changes=False,
        historical_failure_rate=0.65,
        previous_execution_duration=900.0,
    )

    f_low = mm.failure_predictor.predict(low_risk_feat)
    f_high = mm.failure_predictor.predict(high_risk_feat)
    r_low = mm.runtime_predictor.predict(low_risk_feat)

    assert 0.0 <= f_low.predicted_failure_probability <= 1.0
    assert 0.0 <= f_high.predicted_failure_probability <= 1.0
    assert f_high.predicted_failure_probability > f_low.predicted_failure_probability
    assert r_low.predicted_duration_sec > 0.0
    assert r_low.confidence_interval_low_sec <= r_low.predicted_duration_sec <= r_low.confidence_interval_high_sec


def test_dashboard_renders_train_val_holdout_and_all_12_verified_graphs():
    """Verify AI Insights & Overview render Train/Val/Holdout sample counts, specificity/FPR/FNR, and 12 PNG figures."""
    expected_graphs = [
        "01_confusion_matrix.png",
        "02_roc_auc_curve.png",
        "03_feature_importance.png",
        "04_runtime_actual_vs_predicted.png",
        "05_ci_time_savings_pareto.png",
        "06_calibration_curve.png",
        "07_model_comparison_precision_recall_f1.png",
        "08_threshold_performance_analysis.png",
        "09_dataset_status_and_language_distribution.png",
        "10_missing_value_and_duration_outliers.png",
        "11_prebuild_feature_correlation_matrix.png",
        "12_temporal_drift_and_optimization_policies.png",
    ]
    for gname in expected_graphs:
        gpath = REPO_ROOT / "app" / "static" / "graphs" / gname
        assert gpath.exists(), f"Missing static graph {gname}"
        raw = gpath.read_bytes()
        assert len(raw) > 8_000, f"Graph {gname} unexpectedly small ({len(raw)} bytes)"
        assert raw[:8] == b"\x89PNG\r\n\x1a\n", f"Graph {gname} is not a valid PNG"

    with TestClient(app) as client:
        ai_resp = client.get("/dashboard/ai-insights")
        assert ai_resp.status_code == 200
        html = ai_resp.text
        # Train / Validation / Untouched Holdout counts
        assert "600,857" in html
        assert "128,755" in html
        assert "128,756" in html
        assert "644,153" in html
        assert "138,033" in html
        # Specificity, FPR, FNR, Confusion matrix, and DOI
        assert "94.62%" in html
        assert "5.38%" in html
        assert "35.68%" in html
        assert "100,013" in html
        assert "14,828" in html
        assert "10.6084/m9.figshare.19314170" in html
        for gname in expected_graphs:
            assert f"/static/graphs/{gname}" in html

        ov_resp = client.get("/dashboard/overview")
        assert ov_resp.status_code == 200
        ov_html = ov_resp.text
        assert "600,857" in ov_html
        assert "128,756" in ov_html
        assert "not live local-run totals" in ov_html

        models_resp = client.get("/api/v1/predictions/models")
        assert models_resp.status_code == 200
        mjson = models_resp.json()
        assert mjson["failure_predictor"]["loaded"] is True
        assert mjson["failure_predictor"]["version"] == "v2.0.0"
        assert mjson["provenance_metadata"]["sample_count"] == 925_897


def test_dashboard_kpi_failure_rate_and_measured_time_saved_formulas():
    """Verify failure_rate_pct and actual_time_saved_sec strictly separate measured vs modeled values."""
    from datetime import UTC, datetime, timedelta

    from app.api.routes.dashboard import compute_dashboard_aggregations
    from app.database.models import ExecutionPlan, PipelineRun

    now = datetime.now(UTC)

    # 1. Only RUNNING or seeded runs -> failure_rate_pct and actual_time_saved_sec must be None
    r_running = PipelineRun(id="r-run", status="RUNNING", total_duration_sec=0.0, is_seeded=False)
    r_seeded = PipelineRun(id="r-seed", status="FAILED", total_duration_sec=15.0, is_seeded=True)
    agg_empty = compute_dashboard_aggregations([r_running, r_seeded], [])
    assert agg_empty["total_runs"] == 1
    assert agg_empty["seeded_runs_count"] == 1
    assert agg_empty["failure_rate_pct"] is None
    assert agg_empty["actual_time_saved_sec"] is None
    assert agg_empty["avg_duration_sec"] is None

    # 2. Comparable completed FULL_SUITE (40.0s, FAILED) and OPTIMIZED (12.0s, SUCCESS) live runs
    p_full = ExecutionPlan(
        decision="FULL_SUITE",
        selected_tests_count=20,
        total_tests_count=20,
        tests_reduction_pct=0.0,
        decision_reason="Baseline",
    )
    r_full = PipelineRun(
        id="r-full",
        status="FAILED",
        total_duration_sec=40.0,
        is_seeded=False,
        created_at=now - timedelta(seconds=5),
        started_at=now,
    )
    r_full.execution_plan = p_full
    p_full.pipeline_run = r_full

    p_opt = ExecutionPlan(
        decision="OPTIMIZED",
        selected_tests_count=4,
        total_tests_count=20,
        tests_reduction_pct=80.0,
        decision_reason="AST leaf",
    )
    r_opt = PipelineRun(
        id="r-opt",
        status="SUCCESS",
        total_duration_sec=12.0,
        is_seeded=False,
        created_at=now - timedelta(seconds=3),
        started_at=now,
    )
    r_opt.execution_plan = p_opt
    p_opt.pipeline_run = r_opt

    agg = compute_dashboard_aggregations([r_full, r_opt], [p_full, p_opt])
    assert agg["optimization_rate_pct"] == 50.0
    assert agg["failure_rate_pct"] == 50.0
    assert agg["avg_duration_sec"] == 26.0
    assert agg["avg_queue_wait_sec"] == 4.0
    assert agg["measured_baseline_avg_sec"] == 40.0
    assert agg["actual_time_saved_sec"] == 28.0
    assert agg["estimated_time_saved_sec"] == 16.0

