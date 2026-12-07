"""Regression tests for Workgroup B4: Dashboard Metric Formulas & Provenance Filtering."""

from __future__ import annotations

from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.api.routes.dashboard import compute_dashboard_aggregations
from app.main import app


def _make_run(**kwargs):
    defaults = {
        "id": "r1",
        "status": "SUCCESS",
        "is_seeded": False,
        "is_simulated": False,
        "is_test_data": False,
        "execution_source": "github_actions",
        "is_optimized": False,
        "fallback_triggered": False,
        "fallback_reason": None,
        "total_duration_sec": 30.0,
        "created_at": None,
        "started_at": None,
        "execution_plan": None,
        "predictions": [],
    }
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


def test_dashboard_aggregations_exclude_seeded_simulated_and_test_runs():
    live_opt = _make_run(
        id="live-opt",
        is_optimized=True,
        total_duration_sec=10.0,
        predictions=[SimpleNamespace(predicted_failure_probability=0.10, predicted_duration_sec=12.0)],
    )
    live_opt.execution_plan = SimpleNamespace(
        decision="OPTIMIZED",
        tests_reduction_pct=50.0,
        selected_tests_count=5,
        total_tests_count=10,
        decision_reason="ok",
        pipeline_run=live_opt,
    )
    live_full = _make_run(
        id="live-full",
        is_optimized=False,
        fallback_triggered=True,
        total_duration_sec=30.0,
        predictions=[SimpleNamespace(predicted_failure_probability=0.80, predicted_duration_sec=26.0)],
    )
    live_full.execution_plan = SimpleNamespace(
        decision="FULL_SUITE",
        tests_reduction_pct=0.0,
        selected_tests_count=10,
        total_tests_count=10,
        decision_reason="fallback",
        pipeline_run=live_full,
    )

    sim_run = _make_run(id="sim-1", is_simulated=True, execution_source="simulator", is_optimized=True)
    test_run = _make_run(id="test-1", is_test_data=True, execution_source="test", status="FAILED")
    seeded_run = _make_run(id="seed-1", is_seeded=True, execution_source="seeded")
    running_opt = _make_run(id="running-1", status="RUNNING", is_optimized=True, total_duration_sec=0.0)
    running_opt.execution_plan = SimpleNamespace(
        decision="OPTIMIZED",
        tests_reduction_pct=80.0,
        selected_tests_count=2,
        total_tests_count=10,
        decision_reason="running",
        pipeline_run=running_opt,
    )

    agg = compute_dashboard_aggregations(
        [live_opt, live_full, sim_run, test_run, seeded_run, running_opt],
        plans=[live_opt.execution_plan, live_full.execution_plan, running_opt.execution_plan],
    )

    assert agg["total_runs"] == 3  # live_opt, live_full, running_opt only
    assert agg["seeded_runs_count"] == 1
    assert agg["simulated_runs_count"] == 1
    assert agg["test_runs_count"] == 1
    assert agg["safety_fallback_count"] == 1
    assert agg["success_rate_pct"] == 100.0
    assert agg["failure_rate_pct"] == 0.0
    assert agg["actual_time_saved_sec"] == 20.0
    # running_opt is NOT completed, so estimated_time_saved_sec only counts live_opt (20.0 * 50% = 10.0)
    assert agg["estimated_time_saved_sec"] == 10.0
    # Confidence: mean(0.90, 0.80) = 0.85; Duration error: mean(|12-10|, |26-30|) = 3.0
    assert agg["avg_prediction_confidence"] == 0.85
    assert agg["avg_duration_prediction_error_sec"] == 3.0


def test_dashboard_routes_render_cleanly_after_b4():
    client = TestClient(app)
    for route in [
        "/dashboard/overview",
        "/dashboard/security",
        "/dashboard/observability",
        "/dashboard/ai-insights",
        "/api/v1/dashboard/metrics",
    ]:
        res = client.get(route)
        assert res.status_code == 200, f"{route} returned {res.status_code}"
