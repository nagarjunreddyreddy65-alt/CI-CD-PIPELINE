# START HERE — Autonomous DevOps Platform (`v2.0.0`)

Welcome to **Autonomous DevOps: ML-Driven Intelligent CI/CD Pipeline Optimization**, trained and evaluated chronologically on **925,897 genuine TravisTorrent builds** (collapsed from **3,881,992 job rows** across **948 open-source repositories** in Python, Ruby, Java, and Go; `final-2017-01-25.csv`, SHA-256 `53c609755818de02a016077927e9829d7765e182dd3d3b1cd8c550c7f0ea75ed`).

---

## Certified Holdout Results (`15%` Untouched Chronological Test Split)

- **Failure Classification (`N = 128,756` builds):**
  - **HGB Full (`57` pre-build features):** **0.8968 ROC-AUC**, **0.7662 PR-AUC**, **89.86% Accuracy** (`81.25%` Precision at $\tau = 0.50$; `0.6754` F1 at Val-F1 $\tau = 0.306$; **91.19% Recall** at Val-90% $\tau = 0.073$), **0.64% ECE**.
  - **HGB Portable (`48` live Git+CI features):** **0.8964 ROC-AUC**, **0.7662 PR-AUC**, **89.89% Accuracy** (`81.42%` Precision at $\tau = 0.50$; **89.19% Accuracy, 72.27% Precision, 64.32% Recall, 0.6806 F1** at Val-F1 $\tau = 0.3655$), **0.61% ECE**.
  - **Cross-Project Generalization (`190` unseen repos, `N = 166,796` builds):** **0.8910 ROC-AUC**, **0.7473 PR-AUC**, **89.66% Accuracy**, **80.31% Precision**, **0.30% ECE**.
- **Build Duration Regression (`N = 138,033` builds):**
  - **HGB L1 Log-Duration (Portable 48-Feature):** **$R^2 = 0.9209$**, **MAE = 281.6 s**, **Median AE = 56.3 s**, **RMSE = 1,046.8 s**, **85.24% within $\pm 25\%$**.
- **CI Compute-Time Optimization Replay (`N = 128,755` builds, `74,993.3` CI hours):**
  - **ML Pure Skip — Balanced (Portable):** **51.18% builds skipped**, **31.31% wall-clock CI time saved (`23,478 h`)**, **91.20% failures caught immediately**.
  - **ML Streak-Capped Online ($\le 3$ skips, Portable):** **49.17% builds skipped**, **34.22% wall-clock CI time saved (`25,663 h`)**, **99.86% failures caught within $\le 1$ build**.

---

## Quickstart Commands

### 1. Launch the 8-Page Interactive Command Center Dashboard
```powershell
cd CI-CD-PIPELINE
.\start_dashboard.ps1
# Or directly:
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Open **http://127.0.0.1:8000/dashboard** (`/overview`, `/simulator`, `/ai-insights`, `/optimization`, `/history`, `/security`, `/observability`, `/health`).

### 2. Score Any Repository via CLI (GitHub Actions / Jenkins Gate)
```powershell
cd CI-CD-PIPELINE
python -m cicd_opt predict-repo . --mode balanced --out risk.json
```

### 3. Run the Full Automated Verification & Anti-Leakage Test Suite
```powershell
cd CI-CD-PIPELINE
python -m pytest -v
```

### 4. Docker Compose & Kubernetes
```powershell
cd CI-CD-PIPELINE
docker compose up --build -d
kubectl apply -k k8s/
```

See [README.md](README.md), [reports/EVALUATION_REPORT.md](reports/EVALUATION_REPORT.md), and [docs/PLACEMENT_AND_VIVA_GUIDE.md](docs/PLACEMENT_AND_VIVA_GUIDE.md) for complete documentation.
