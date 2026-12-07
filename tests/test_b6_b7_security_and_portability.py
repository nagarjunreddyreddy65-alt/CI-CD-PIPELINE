"""Regression tests for Workgroups B6 & B7: Security, Redaction, Privilege Separation & Portability."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi import HTTPException

from app.api.routes.analysis import _validate_repo_path
from app.core.config import BASE_DIR, settings
from app.core.logging import redact_sensitive_text
from app.core.security import verify_admin_token, verify_simulator_access

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_github_pat_redaction_strips_entire_secret_without_leaking():
    classic_pat = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
    fine_pat = "github_pat_" + "1234567890abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMN"
    msg = f"Cloning with {classic_pat} and {fine_pat} failed"
    redacted = redact_sensitive_text(msg)

    assert classic_pat not in redacted
    assert fine_pat not in redacted
    assert "ghp_" not in redacted
    assert "github_pat_" not in redacted
    assert "[REDACTED_SECRET]" in redacted


def test_verify_admin_token_rejects_runner_token_in_production(monkeypatch):
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    monkeypatch.setattr(settings, "ADMIN_API_KEY", "super-admin-secret-key-0001")
    monkeypatch.setattr(settings, "RUNNER_API_KEY", "runner-only-token-0002")

    # Runner token MUST be rejected with 403 in production
    with pytest.raises(HTTPException) as exc_info:
        verify_admin_token(x_admin_token=None, x_runner_token="runner-only-token-0002")
    assert exc_info.value.status_code == 403

    with pytest.raises(HTTPException) as exc_info2:
        verify_admin_token(x_admin_token="runner-only-token-0002", x_runner_token=None)
    assert exc_info2.value.status_code == 403

    # Valid admin token passes
    assert verify_admin_token(x_admin_token="super-admin-secret-key-0001", x_runner_token=None) is True


def test_verify_simulator_access_requires_auth_in_production(monkeypatch):
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    monkeypatch.setattr(settings, "ADMIN_API_KEY", "super-admin-secret-key-0001")
    monkeypatch.setattr(settings, "RUNNER_API_KEY", "runner-only-token-0002")

    with pytest.raises(HTTPException) as exc_info:
        verify_simulator_access(x_admin_token=None, x_runner_token=None)
    assert exc_info.value.status_code == 401

    assert verify_simulator_access(x_admin_token=None, x_runner_token="runner-only-token-0002") is True


def test_analysis_repo_path_resolves_against_base_dir_not_cwd(monkeypatch, tmp_path: Path):
    monkeypatch.chdir(tmp_path)
    resolved = _validate_repo_path(".")
    assert Path(resolved).resolve() == Path(BASE_DIR).resolve()


def test_k8s_readiness_probe_and_dockerignore():
    k8s_deploy = (REPO_ROOT / "k8s" / "deployment.yaml").read_text(encoding="utf-8")
    assert "path: /api/v1/ready" in k8s_deploy

    dockerignore = (REPO_ROOT / ".dockerignore").read_text(encoding="utf-8")
    assert "research/" in dockerignore
    assert "scratch/" in dockerignore
