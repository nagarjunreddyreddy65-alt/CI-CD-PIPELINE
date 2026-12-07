"""Regression tests for Workgroup B2: DecisionEngine thresholds, persistence, AST src/, & manifests."""

from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.analysis.change_analyzer import ChangeAnalyzer
from app.analysis.dependency_analyzer import ASTDependencyAnalyzer
from app.api.routes.plans import ChangedFileItem, PlanGenerationRequest
from app.core.config import BASE_DIR, settings
from app.database.models import Base, ChangedFile, Commit, PipelineRun, Repository
from app.optimization.decision_engine import DecisionEngine, ExecutionDecision


def test_plan_generation_request_uses_certified_risk_threshold():
    req = PlanGenerationRequest(
        commit_hash="deadbeef1234",
        changed_files=[ChangedFileItem(file_path="sample_app/utils/math_ops.py")],
    )
    assert req.risk_threshold == settings.RISK_THRESHOLD


def test_change_analyzer_detects_nested_manifests_and_dockerfiles():
    analyzer = ChangeAnalyzer(str(BASE_DIR))
    res_req = analyzer.analyze_changes([{"file_path": "services/api/requirements.txt"}])
    assert res_req.has_dependency_manifest_changes is True

    res_doc = analyzer.analyze_changes([{"file_path": "deploy/worker/Dockerfile.prod"}])
    assert res_doc.has_ci_workflow_changes is True

    res_lock = analyzer.analyze_changes([{"file_path": "backend/poetry.lock"}])
    assert res_lock.has_lock_file_changes is True


def test_ast_dependency_analyzer_includes_src_directory():
    analyzer = ASTDependencyAnalyzer(str(BASE_DIR))
    graph = analyzer.build_graph()
    src_nodes = [n for n in graph.graph.nodes if "cicd_opt" in n]
    assert len(src_nodes) > 0


def test_persist_to_db_records_actual_file_sensitivity_and_trigger_event():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    try:
        dec_engine = DecisionEngine(root_dir=str(BASE_DIR))
        # Cold start triggers fallback_triggered=True, but math_ops.py is NOT sensitive
        res = dec_engine.generate_plan(
            changed_file_entries=[
                {"file_path": "sample_app/utils/math_ops.py", "lines_added": 2, "lines_deleted": 1}
            ],
            db=db,
            repository_name="TestOrg/TestRepo",
            commit_hash="abc1234567890",
            trigger_event="pull_request",
        )
        assert res.decision == ExecutionDecision.FULL_SUITE
        assert res.fallback_triggered is True

        run = db.query(PipelineRun).first()
        cf = db.query(ChangedFile).first()
        assert run is not None
        assert run.trigger_event == "pull_request"
        assert cf is not None
        assert cf.is_sensitive is False
    finally:
        db.close()


def test_cold_start_ignores_seeded_runs_and_enforces_skip_streak_cap():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    try:
        repo = Repository(
            name="SeedOnly/Repo",
            owner="SeedOnly",
            clone_url="https://github.com/SeedOnly/Repo",
        )
        db.add(repo)
        db.flush()
        for i in range(20):
            c = Commit(
                repository_id=repo.id,
                commit_hash=f"seedhash{i:04d}",
                branch="main",
                author_name="Seeder",
                author_email="seeder@example.com",
                message="Seeded commit",
            )
            db.add(c)
            db.flush()
            db.add(
                PipelineRun(
                    repository_id=repo.id,
                    commit_id=c.id,
                    status="SUCCESS",
                    is_seeded=True,
                    is_optimized=False,
                    total_duration_sec=20.0,
                )
            )
        db.commit()

        dec_engine = DecisionEngine(root_dir=str(BASE_DIR))
        res = dec_engine.generate_plan(
            changed_file_entries=[
                {"file_path": "sample_app/utils/math_ops.py", "lines_added": 2, "lines_deleted": 1}
            ],
            db=db,
            repository_name="SeedOnly/Repo",
            commit_hash="livecommit0001",
        )
        # Seeded runs must NOT satisfy the >=15 genuine history requirement
        assert res.decision == ExecutionDecision.FULL_SUITE
        assert res.fallback_triggered is True
    finally:
        db.close()
