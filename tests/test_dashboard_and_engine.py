"""Integration tests for DecisionEngine, 21 Safety Rules, Certified 925k ML & Dashboard."""
from __future__ import annotations

from starlette.requests import Request

from app.api.routes.dashboard import (
    compute_dashboard_aggregations,
    get_ai_insights_page,
    get_health_page,
    get_overview_page,
    get_simulator_page,
)
from app.api.routes.simulator import SimFileEntry, SimulationRequest, get_pareto_and_catalog, run_interactive_simulation
from app.core.config import BASE_DIR
from app.database.session import SessionLocal, init_db
from app.ml.model_manager import ModelManager
from app.optimization.decision_engine import DecisionEngine


def test_certified_925k_model_registry_and_decision_engine() -> None:
    mm = ModelManager()
    assert mm.load_models() is True
    can_pred, msg = mm.can_predict(genuine_historical_runs_count=20)
    assert can_pred is True, msg
    ver_ok, vmsg = mm.is_version_compatible()
    assert ver_ok is True, vmsg

    engine = DecisionEngine(root_dir=str(BASE_DIR), model_manager=mm)

    # 1. Non-sensitive leaf utility change -> OPTIMIZED subset (9 / 24 tests)
    plan_opt = engine.generate_plan(
        changed_file_entries=[
            {"file_path": "sample_app/utils/math_ops.py", "change_type": "MODIFIED", "lines_added": 10, "lines_deleted": 2},
            {"file_path": "tests_sample_app/test_math_ops.py", "change_type": "MODIFIED", "lines_added": 3, "lines_deleted": 1},
        ],
        historical_runs_count=20,
        historical_failure_rate=0.05,
        previous_execution_duration=25.0,
        risk_threshold=0.3655,
    )
    assert plan_opt.decision.value == "OPTIMIZED"
    assert plan_opt.is_optimized is True
    assert 0 < plan_opt.selected_tests_count < plan_opt.total_tests_count
    assert plan_opt.tests_reduction_pct > 50.0

    # 2. Sensitive auth change -> Deterministic Safety Rule 2 forces FULL_SUITE
    plan_sec = engine.generate_plan(
        changed_file_entries=[
            {"file_path": "sample_app/auth/security_service.py", "change_type": "MODIFIED", "lines_added": 12, "lines_deleted": 4},
        ],
        historical_runs_count=20,
        historical_failure_rate=0.05,
        previous_execution_duration=25.0,
        risk_threshold=0.3655,
    )
    assert plan_sec.decision.value == "FULL_SUITE"
    assert plan_sec.fallback_triggered is True
    assert "RULE_2_AUTH" in plan_sec.triggered_safety_rules


def test_dashboard_views_and_simulator_routes() -> None:
    init_db()
    pareto = get_pareto_and_catalog()
    assert len(pareto["pareto_curve"]) >= 40

    scope = {"type": "http", "method": "GET", "path": "/dashboard", "headers": [], "query_string": b""}
    req = Request(scope)
    with SessionLocal() as db:
        for view_fn in (get_overview_page, get_simulator_page, get_ai_insights_page, get_health_page):
            resp = view_fn(req, db)
            assert resp.status_code == 200
            assert len(resp.body) > 1500

        sim_res = run_interactive_simulation(
            SimulationRequest(
                changed_files=[SimFileEntry(file_path="sample_app/utils/string_ops.py", lines_added=6, lines_deleted=1)],
                execute_pytest=False,
            ),
            db,
        )
        assert sim_res["decision"] in {"OPTIMIZED", "FULL_SUITE"}
        assert sim_res["total_tests_count"] >= 24
        assert 0 < sim_res["selected_tests_count"] <= sim_res["total_tests_count"]


def test_dashboard_live_kpis_exclude_seeded_scenarios_and_measure_wait() -> None:
    from datetime import UTC, datetime, timedelta
    from types import SimpleNamespace

    created = datetime(2026, 12, 7, 10, 0, tzinfo=UTC)
    optimized_plan = SimpleNamespace(
        decision="OPTIMIZED",
        selected_tests_count=4,
        total_tests_count=10,
        decision_reason="AST-selected subset",
        tests_reduction_pct=60.0,
        pipeline_run=None,
    )
    fallback_plan = SimpleNamespace(
        decision="FULL_SUITE",
        selected_tests_count=10,
        total_tests_count=10,
        decision_reason="Safety fallback",
        tests_reduction_pct=0.0,
        pipeline_run=None,
    )
    optimized_run = SimpleNamespace(
        status="SUCCESS",
        total_duration_sec=12.0,
        created_at=created,
        started_at=created + timedelta(seconds=8),
        is_seeded=False,
        fallback_triggered=False,
        execution_plan=optimized_plan,
    )
    fallback_run = SimpleNamespace(
        status="FAILED",
        total_duration_sec=20.0,
        created_at=created,
        started_at=created + timedelta(seconds=12),
        is_seeded=False,
        fallback_triggered=False,
        execution_plan=fallback_plan,
    )
    seeded_run = SimpleNamespace(
        status="SUCCESS",
        total_duration_sec=9.0,
        created_at=created,
        started_at=created,
        is_seeded=True,
        fallback_triggered=False,
        execution_plan=optimized_plan,
    )
    optimized_plan.pipeline_run = optimized_run
    fallback_plan.pipeline_run = fallback_run

    result = compute_dashboard_aggregations(
        [optimized_run, fallback_run, seeded_run],
        [optimized_plan, fallback_plan],
    )

    assert result["total_runs"] == 2
    assert result["all_runs_total"] == 3
    assert result["seeded_runs_count"] == 1
    assert result["completed_runs_count"] == 2
    assert result["avg_duration_sec"] == 16.0
    assert result["avg_queue_wait_sec"] == 10.0
    assert result["queue_wait_samples_count"] == 2
    assert result["optimization_rate_pct"] == 50.0
    assert result["fallback_rate_pct"] == 50.0
    assert result["estimated_time_saved_sec"] == 12.0


def test_dashboard_empty_live_kpis_use_none_for_unmeasured_averages() -> None:
    result = compute_dashboard_aggregations([], [])
    assert result["total_runs"] == 0
    assert result["avg_duration_sec"] is None
    assert result["avg_queue_wait_sec"] is None
    assert result["queue_wait_samples_count"] == 0
