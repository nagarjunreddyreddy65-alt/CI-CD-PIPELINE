#!/usr/bin/env bash
set -euo pipefail

BACKEND_URL="${BACKEND_URL:-http://127.0.0.1:8000}"

echo "=================================================================="
echo " Autonomous DevOps v2.0.0 — 925,897-Build Live Platform Demo"
echo " Target Backend: ${BACKEND_URL}"
echo "=================================================================="

echo "[1/4] Verifying System Health..."
curl -fsS "${BACKEND_URL}/api/v1/health" | jq .

echo "[2/4] Verifying Certified 925,897-Build Model Registry (948 Repos)..."
curl -fsS "${BACKEND_URL}/api/v1/predictions/model-status" | jq '{
  version: .failure_predictor.version,
  algorithm: .failure_predictor.algorithm,
  risk_threshold: .failure_predictor.risk_threshold,
  sample_count: .provenance.sample_count,
  repositories_count: .provenance.repositories_count,
  is_certified: .certification.is_certified
}'

echo "[3/4] Querying 128,755-Build Holdout CI Time-Savings Pareto Replay..."
curl -fsS "${BACKEND_URL}/api/v1/simulator/pareto" | jq '{
  test_builds_evaluated: .test_builds_evaluated,
  balanced_pure_skip: .portable_policies.test_pure_skip_balanced_35,
  streak_capped_online: .portable_policies.test_streak_capped_online_policy
}'

echo "[4/4] Running Live Interactive Commit + AST + 21-Rule Safety Simulation..."
curl -fsS -X POST "${BACKEND_URL}/api/v1/simulator/run" \
  -H "Content-Type: application/json" \
  -d '{
    "changed_files": [{"file_path": "sample_app/utils/math_ops.py", "change_type": "MODIFIED", "lines_added": 14, "lines_deleted": 3}],
    "branch": "main",
    "trigger_event": "push",
    "risk_threshold": 0.3655,
    "execute_pytest": true
  }' | jq '{
    decision: .decision,
    is_optimized: .is_optimized,
    predicted_failure_probability: .predicted_failure_probability,
    predicted_duration_sec: .predicted_duration_sec,
    selected_tests_count: .selected_tests_count,
    total_tests_count: .total_tests_count,
    tests_reduction_pct: .tests_reduction_pct,
    pytest_status: .pytest_status,
    actual_duration_sec: .actual_duration_sec,
    model_version: .model_version
  }'

echo "Demo complete!"
