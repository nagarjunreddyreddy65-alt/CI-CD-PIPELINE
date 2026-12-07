"""Regression tests for Targeted Dashboard, Security & Deployment Remediation."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.api.routes.dashboard import compute_dashboard_aggregations
from app.core.config import BASE_DIR, Settings
from app.core.logging import redact_sensitive_text
from app.main import app


def test_secret_redaction_covers_db_urls_multiple_secrets_and_malformed_inputs():
    pat = "ghp_" + "X1y2Z3a4B5c6D7e8F9g0H1i2J3k4L5m6N7o8"
    msg = (
        f"DB=postgresql://admin_u:SuperPass99@db.internal:5432/prod "
        f"Bearer abcdefghijklmnopqrstuvwxyz123456 token={pat} password=MySecretPwd"
    )
    redacted = redact_sensitive_text(msg)
    assert "SuperPass99" not in redacted
    assert pat not in redacted
    assert "abcdefghijklmnopqrstuvwxyz123456" not in redacted
    assert "MySecretPwd" not in redacted
    assert "[REDACTED_SECRET]" in redacted

    # Malformed non-string inputs must not raise
    assert redact_sensitive_text(None) is None  # type: ignore[arg-type]
    assert redact_sensitive_text(12345) == 12345  # type: ignore[arg-type]


def test_security_headers_attached_to_dashboard_and_api_responses():
    client = TestClient(app)
    res_api = client.get("/api/v1/health")
    assert res_api.status_code == 200
    assert res_api.headers.get("X-Content-Type-Options") == "nosniff"
    assert res_api.headers.get("X-Frame-Options") == "DENY"
    assert res_api.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert res_api.headers.get("Cache-Control") == "no-store"

    res_ui = client.get("/dashboard/overview")
    assert res_ui.status_code == 200
    assert res_ui.headers.get("X-Content-Type-Options") == "nosniff"
    assert res_ui.headers.get("X-Frame-Options") == "DENY"


def test_dashboard_surfaces_unknown_provenance_and_telemetry_completeness():
    r_genuine = SimpleNamespace(
        id="g1",
        status="SUCCESS",
        is_seeded=False,
        is_simulated=False,
        is_test_data=False,
        execution_source="github_actions",
        is_optimized=False,
        fallback_triggered=False,
        fallback_reason=None,
        total_duration_sec=20.0,
        created_at=None,
        started_at=None,
        execution_plan=None,
        predictions=[],
        telemetry=SimpleNamespace(cpu_percent_avg=10.0),
    )
    r_unknown = SimpleNamespace(
        id="u1",
        status="FAILED",
        is_seeded=False,
        is_simulated=False,
        is_test_data=False,
        execution_source="unknown",
        is_optimized=False,
        fallback_triggered=False,
        fallback_reason=None,
        total_duration_sec=15.0,
        created_at=None,
        started_at=None,
        execution_plan=None,
        predictions=[],
        telemetry=None,
    )
    agg = compute_dashboard_aggregations([r_genuine, r_unknown], [])
    assert agg["genuine_ci_runs_count"] == 1
    assert agg["unknown_provenance_runs_count"] == 1
    assert agg["telemetry_completeness_pct"] == 50.0


def test_config_env_file_is_anchored_to_base_dir_and_dockerfile_sets_prod_flags():
    env_file = Settings.model_config.get("env_file")
    assert Path(str(env_file)).resolve() == (BASE_DIR / ".env").resolve()

    dockerfile_text = (BASE_DIR / "Dockerfile").read_text(encoding="utf-8")
    assert "DEBUG=False" in dockerfile_text
    assert "USE_SQLITE_FALLBACK=False" in dockerfile_text
    assert "USER appuser" in dockerfile_text
