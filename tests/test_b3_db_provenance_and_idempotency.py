"""Regression tests for Workgroup B3: DB Provenance, Telemetry Idempotency, & PENDING Reconciliation."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.models import Base, Commit, PipelineRun, Repository, Telemetry
from app.main import app
from app.optimization.reconciliation import reconcile_stale_runs


def test_pipeline_run_provenance_defaults_and_pending_reconciliation():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    try:
        repo = Repository(
            name="ProvOrg/ProvRepo",
            owner="ProvOrg",
            clone_url="https://github.com/ProvOrg/ProvRepo",
        )
        db.add(repo)
        db.flush()
        commit = Commit(
            repository_id=repo.id,
            commit_hash="prov123456",
            branch="main",
            author_name="Dev",
            author_email="dev@example.com",
            message="test",
        )
        db.add(commit)
        db.flush()

        stale_pending = PipelineRun(
            repository_id=repo.id,
            commit_id=commit.id,
            status="PENDING",
            created_at=datetime.now(UTC) - timedelta(hours=5),
        )
        db.add(stale_pending)
        db.commit()

        assert stale_pending.execution_source == "unknown"
        assert stale_pending.is_simulated is False
        assert stale_pending.is_test_data is False

        summary = reconcile_stale_runs(db, stale_threshold_hours=2.0)
        assert summary["reconciled_count"] == 1
        db.refresh(stale_pending)
        assert stale_pending.status == "ABORTED"
    finally:
        db.close()


def test_simulator_tags_runs_as_simulated_provenance():
    client = TestClient(app)
    res = client.post(
        "/api/v1/simulator/run",
        json={
            "changed_files": [{"file_path": "sample_app/utils/math_ops.py", "lines_added": 2, "lines_deleted": 1}],
            "execute_pytest": False,
        },
    )
    assert res.status_code == 200
    run_id = res.json()["pipeline_run_id"]
    assert run_id is not None

    from app.database.session import SessionLocal

    db = SessionLocal()
    try:
        run = db.query(PipelineRun).filter(PipelineRun.id == run_id).first()
        assert run is not None
        assert run.is_simulated is True
        assert run.execution_source == "simulator"
    finally:
        db.close()


def test_duplicate_telemetry_delivery_is_idempotent():
    from app.core.config import settings
    from app.database.session import SessionLocal

    client = TestClient(app)
    db = SessionLocal()
    try:
        repo = Repository(
            name="IdempOrg/IdempRepo",
            owner="IdempOrg",
            clone_url="https://github.com/IdempOrg/IdempRepo",
        )
        db.add(repo)
        db.flush()
        run = PipelineRun(
            repository_id=repo.id,
            workflow_name="Idempotency Test",
            status="RUNNING",
            is_test_data=True,
            execution_source="test",
        )
        db.add(run)
        db.commit()
        run_id = run.id
    finally:
        db.close()

    headers = {"X-Runner-Token": settings.RUNNER_API_KEY}
    payload = {
        "pipeline_run_id": run_id,
        "cpu_percent_avg": 25.0,
        "memory_mb_peak": 128.0,
        "disk_io_mb": 4.0,
        "runner_os": "Linux",
        "total_duration_sec": 12.0,
        "status": "SUCCESS",
    }
    r1 = client.post("/api/v1/telemetry/record", json=payload, headers=headers)
    r2 = client.post("/api/v1/telemetry/record", json=payload, headers=headers)
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["telemetry_id"] == r2.json()["telemetry_id"]

    db = SessionLocal()
    try:
        count = db.query(Telemetry).filter(Telemetry.pipeline_run_id == run_id).count()
        assert count == 1
    finally:
        db.close()
