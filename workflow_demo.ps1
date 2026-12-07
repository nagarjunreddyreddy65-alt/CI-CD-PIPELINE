$ErrorActionPreference = "Stop"
$BackendUrl = if ($env:BACKEND_URL) { $env:BACKEND_URL } else { "http://127.0.0.1:8000" }

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host " Autonomous DevOps v2.0.0 — 925,897-Build Live Platform Demo" -ForegroundColor Cyan
Write-Host " Target Backend: $BackendUrl" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan

Write-Host "`n[1/4] Verifying System Health..." -ForegroundColor Yellow
Invoke-RestMethod -Uri "$BackendUrl/api/v1/health" | ConvertTo-Json -Depth 4

Write-Host "`n[2/4] Verifying Certified 925,897-Build Model Registry (948 Repos)..." -ForegroundColor Yellow
Invoke-RestMethod -Uri "$BackendUrl/api/v1/predictions/model-status" | ConvertTo-Json -Depth 4

Write-Host "`n[3/4] Querying 128,755-Build Holdout CI Time-Savings Pareto Replay..." -ForegroundColor Yellow
$pareto = Invoke-RestMethod -Uri "$BackendUrl/api/v1/simulator/pareto"
[PSCustomObject]@{
    test_builds_evaluated = $pareto.test_builds_evaluated
    balanced_time_saved_pct = [math]::Round($pareto.portable_policies.test_pure_skip_balanced_35.ci_time_saved_pct, 2)
    streak_capped_time_saved_pct = [math]::Round($pareto.portable_policies.test_streak_capped_online_policy.ci_time_saved_pct, 2)
    caught_within_1_build_pct = [math]::Round($pareto.portable_policies.test_streak_capped_online_policy.caught_immediately_or_within_1_build_pct, 2)
} | ConvertTo-Json

Write-Host "`n[4/4] Running Live Interactive Commit + AST + 21-Rule Safety Simulation..." -ForegroundColor Yellow
$body = @{
    changed_files = @(@{ file_path = "sample_app/utils/math_ops.py"; change_type = "MODIFIED"; lines_added = 14; lines_deleted = 3 })
    branch = "main"
    trigger_event = "push"
    risk_threshold = 0.3655
    execute_pytest = $true
} | ConvertTo-Json -Depth 5
Invoke-RestMethod -Method Post -Uri "$BackendUrl/api/v1/simulator/run" -ContentType "application/json" -Body $body | ConvertTo-Json -Depth 4

Write-Host "`nDemo complete!" -ForegroundColor Green
