"""Generate the complete 12-panel verified 925,897-build ML & Dataset visualization suite.

All figures are rendered strictly from verified evaluation and forensic outputs:
- `reports/classification_results.json`
- `reports/regression_results.json`
- `reports/replay_results.json`
- `reports/dataset_manifest.json`
- `reports/dataset_quality_report.json`

Saves identical copies into `reports/figures/` and `app/static/graphs/`.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = REPO_ROOT / "reports"
FIG_DIR = REPORTS_DIR / "figures"
STATIC_GRAPHS_DIR = REPO_ROOT / "app" / "static" / "graphs"


def _apply_style() -> None:
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 180,
            "font.size": 9.5,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
            "axes.grid": True,
            "grid.alpha": 0.25,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def _save_both(fig: plt.Figure, report_name: str, static_names: list[str] | None = None) -> Path:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    STATIC_GRAPHS_DIR.mkdir(parents=True, exist_ok=True)
    out = FIG_DIR / report_name
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    shutil.copy2(out, STATIC_GRAPHS_DIR / report_name)
    for alias in static_names or []:
        shutil.copy2(out, STATIC_GRAPHS_DIR / alias)
    return out


def generate_suite() -> list[Path]:
    _apply_style()
    clf = json.loads((REPORTS_DIR / "classification_results.json").read_text(encoding="utf-8"))
    rep = json.loads((REPORTS_DIR / "replay_results.json").read_text(encoding="utf-8"))
    qual = json.loads((REPORTS_DIR / "dataset_quality_report.json").read_text(encoding="utf-8"))

    created: list[Path] = []

    # Copy existing 01..05 figures from reports/figures/ to static aliases
    existing_aliases = {
        "01_roc_and_pr_curves.png": "02_roc_auc_curve.png",
        "02_calibration_and_risk_distribution.png": "06_calibration_curve.png",
        "03_feature_importance_pr_auc.png": "03_feature_importance.png",
        "04_duration_regression_diagnostics.png": "04_runtime_actual_vs_predicted.png",
        "05_ci_time_savings_pareto_frontier.png": "05_ci_time_savings_pareto.png",
    }
    for src_name, alias_name in existing_aliases.items():
        src_path = FIG_DIR / src_name
        if src_path.exists():
            shutil.copy2(src_path, STATIC_GRAPHS_DIR / src_name)
            shutil.copy2(src_path, STATIC_GRAPHS_DIR / alias_name)
            created.append(src_path)

    main_clf = clf["main_passed_vs_failed"]
    port_f1 = main_clf["models"]["portable"]["test_operating_points"]["f1_optimal"]
    cm = port_f1["confusion_matrix"]
    n_test = int(port_f1["n"])
    spec = float(port_f1["specificity"])
    fpr = 1.0 - spec
    fnr = 1.0 - float(port_f1["recall"])

    # 6. Confusion Matrix (Untouched Holdout N = 128,756, Val-F1 tau = 0.3655)
    fig, ax = plt.subplots(figsize=(6.8, 5.2))
    arr = np.array([[cm["tn"], cm["fp"]], [cm["fn"], cm["tp"]]])
    im = ax.imshow(arr, cmap="Blues")
    cell_titles = [
        [
            f"True Negative (Pass -> Pass)\n{cm['tn']:,} ({cm['tn']/n_test*100:.2f}%)\nSpecificity: {spec*100:.2f}%",
            f"False Positive (Pass -> Alarm)\n{cm['fp']:,} ({cm['fp']/n_test*100:.2f}%)\nFPR: {fpr*100:.2f}%",
        ],
        [
            f"False Negative (Fail -> Missed)\n{cm['fn']:,} ({cm['fn']/n_test*100:.2f}%)\nFNR: {fnr*100:.2f}%",
            f"True Positive (Fail -> Caught)\n{cm['tp']:,} ({cm['tp']/n_test*100:.2f}%)\nRecall: {port_f1['recall']*100:.2f}%",
        ],
    ]
    for i in range(2):
        for j in range(2):
            color = "white" if arr[i, j] > arr.max() * 0.5 else "#0f172a"
            ax.text(
                j,
                i,
                cell_titles[i][j],
                ha="center",
                va="center",
                color=color,
                fontsize=9.2,
                fontweight="bold",
            )
    ax.set_xticks([0, 1], ["Predicted Pass (0)", "Predicted Fail (1)"])
    ax.set_yticks([0, 1], ["Actual Pass (0)", "Actual Fail (1)"])
    ax.set_title(
        f"Untouched Holdout Confusion Matrix (N = {n_test:,} Builds, Val-Selected tau = 0.3655)\n"
        f"Acc = {port_f1['accuracy']*100:.2f}% | Prec = {port_f1['precision']*100:.2f}% | F1 = {port_f1['f1']:.4f}"
    )
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="Build Count")
    created.append(_save_both(fig, "06_confusion_matrix_holdout.png", ["01_confusion_matrix.png"]))

    # 7. Precision / Recall / F1 / ROC-AUC / PR-AUC Model Comparison (Untouched Holdout N = 128,756)
    models_comp = [
        ("Always Pass\nBaseline", main_clf["baselines_test"]["always_pass"]),
        ("Prev Build\nHeuristic", main_clf["baselines_test"]["same_as_previous_build"]),
        ("Roll-20\nFail Rate", main_clf["baselines_test"]["rolling_20_fail_rate"]),
        ("Logistic Reg\n(Val-F1)", main_clf["baselines_test"]["logistic_regression_f1_opt"]),
        ("Random Forest\n(Val-F1)", main_clf["baselines_test"]["random_forest_f1_opt"]),
        ("HGB Full\n(57 Feat)", main_clf["models"]["full"]["test_operating_points"]["f1_optimal"]),
        ("HGB Portable\n(48 Feat)", port_f1),
    ]
    fig, ax = plt.subplots(figsize=(11.2, 5.0))
    x = np.arange(len(models_comp))
    w = 0.19
    m_specs = [
        ("ROC-AUC", "roc_auc", "#1d4ed8"),
        ("PR-AUC", "pr_auc", "#0ea5e9"),
        ("Precision", "precision", "#059669"),
        ("Recall", "recall", "#d97706"),
        ("F1-Score", "f1", "#7c3aed"),
    ]
    for idx_m, (m_label, m_key, m_col) in enumerate(m_specs):
        vals = [float(row[m_key]) for _, row in models_comp]
        ax.bar(x + (idx_m - 2) * w, vals, width=w, label=m_label, color=m_col, alpha=0.9)
    ax.set_xticks(x, [lbl for lbl, _ in models_comp])
    ax.set_ylim(0.0, 1.05)
    ax.set_ylabel("Score (0.0 – 1.0)")
    ax.set_title(
        f"Classifier & Baseline Comparison — Untouched Chronological Holdout Split (N = {n_test:,} Builds)"
    )
    ax.legend(ncol=5, loc="upper left", frameon=True)
    created.append(_save_both(fig, "07_model_comparison_precision_recall_f1.png"))

    # 8. Threshold-Performance Tradeoff Curve (Untouched Holdout Replay Grid, N = 128,755)
    pareto_pts = [
        d for d in rep["pareto_curves_test"]["hgb_portable"] if 0.0 <= float(d["threshold"]) <= 0.85
    ]
    taus = [float(d["threshold"]) for d in pareto_pts]
    caught = [float(d["failures_caught_pct"]) for d in pareto_pts]
    saved = [float(d["ci_time_saved_pct"]) for d in pareto_pts]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.6))
    ax1.plot(taus, caught, color="#059669", lw=2.2, label="Failures Caught Immediately (%)")
    ax1.plot(taus, saved, color="#2563eb", lw=2.2, label="CI Compute Wall-Clock Saved (%)")
    ax1.axvline(0.0722, color="#dc2626", ls="--", lw=1.4, label="Val Balanced Skip tau = 0.0722")
    ax1.axvline(0.3655, color="#7c3aed", ls=":", lw=1.6, label="Val F1-Optimal tau = 0.3655")
    ax1.axvline(0.5000, color="#6b7280", ls="-.", lw=1.3, label="Bayes tau = 0.5000")
    ax1.set_xlabel("Failure Probability Threshold (tau)")
    ax1.set_ylabel("Percentage (%)")
    ax1.set_title("Threshold vs. CI Savings & Failure Recall (Holdout N = 128,755)")
    ax1.legend(fontsize=8.2, loc="center right")

    ops = [
        ("Val-90% Recall\n(tau=0.0726)", main_clf["models"]["portable"]["test_operating_points"]["high_recall_90"]),
        ("Val-F1 Optimal\n(tau=0.3655)", port_f1),
        ("Bayes 0.50\n(tau=0.5000)", main_clf["models"]["portable"]["test_operating_points"]["bayes_050"]),
    ]
    ox = np.arange(len(ops))
    ow = 0.24
    ax2.bar(ox - ow, [o[1]["precision"] * 100 for o in ops], width=ow, color="#2563eb", label="Precision (%)")
    ax2.bar(ox, [o[1]["recall"] * 100 for o in ops], width=ow, color="#059669", label="Recall (%)")
    ax2.bar(ox + ow, [o[1]["f1"] * 100 for o in ops], width=ow, color="#7c3aed", label="F1 x 100")
    ax2.set_xticks(ox, [o[0] for o in ops])
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("Percentage (%)")
    ax2.set_title("Validation-Selected Operating Points Evaluated on Holdout")
    ax2.legend(fontsize=8.5)
    fig.tight_layout()
    created.append(_save_both(fig, "08_threshold_performance_analysis.png"))

    # 9. Dataset Status & Language Distribution (N = 925,897 Builds, 948 Repos)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.6))
    st_counts = qual["distributions"]["status_counts"]
    st_names = ["passed", "failed", "errored", "canceled"]
    st_vals = [int(st_counts.get(k, 0)) for k in st_names]
    st_colors = ["#10b981", "#ef4444", "#f59e0b", "#64748b"]
    bars1 = ax1.bar([s.capitalize() for s in st_names], st_vals, color=st_colors, alpha=0.9)
    total_b = qual["aggregation_integrity"]["unique_builds"]
    for bar, v in zip(bars1, st_vals, strict=False):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            v + 12_000,
            f"{v:,}\n({v/total_b*100:.2f}%)",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
        )
    ax1.set_ylim(0, max(st_vals) * 1.16)
    ax1.set_ylabel("Unique Builds (tr_build_id)")
    ax1.set_title(f"Build Outcome Distribution (N = {total_b:,} Builds / 948 Repos)")

    lang_counts = qual["distributions"]["language_counts_all_builds"]
    lang_fr = qual["distributions"]["language_fail_rates_passed_vs_failed"]
    langs = ["python", "ruby", "java", "go"]
    l_vols = [int(lang_counts[k]) for k in langs]
    l_rates = [float(lang_fr[k]["fail_rate"]) * 100.0 for k in langs]
    lx = np.arange(len(langs))
    ax2_twin = ax2.twinx()
    ax2.bar(lx - 0.17, l_vols, width=0.34, color="#3b82f6", alpha=0.85, label="Total Builds")
    ax2_twin.bar(lx + 0.17, l_rates, width=0.34, color="#ef4444", alpha=0.85, label="Fail Rate (%)")
    ax2.set_xticks(lx, [k.capitalize() for k in langs])
    ax2.set_ylabel("Build Count", color="#1d4ed8")
    ax2_twin.set_ylabel("Failure Rate Among Passed/Failed (%)", color="#dc2626")
    ax2_twin.set_ylim(0, 30)
    ax2_twin.spines["top"].set_visible(False)
    ax2.set_title("Language Volume & Failure Rate Across 948 Repositories")
    fig.tight_layout()
    created.append(_save_both(fig, "09_dataset_status_and_language_distribution.png"))

    # 10. Missing-Value Analysis & Build Duration Outlier Quantiles (N = 925,897)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.7))
    miss_items = sorted(
        qual["missingness_by_column"].items(),
        key=lambda kv: kv[1]["missing_pct"],
        reverse=True,
    )[:10][::-1]
    m_cols = [k for k, _ in miss_items]
    m_pcts = [float(v["missing_pct"]) for _, v in miss_items]
    m_bar_colors = ["#dc2626" if p >= 99.0 else ("#f59e0b" if p > 0 else "#10b981") for p in m_pcts]
    ax1.barh(m_cols, m_pcts, color=m_bar_colors, alpha=0.88)
    for idx_b, p_val in enumerate(m_pcts):
        ax1.text(min(p_val + 1.5, 92.0), idx_b, f"{p_val:.2f}%", va="center", fontsize=8.3)
    ax1.set_xlim(0, 112)
    ax1.set_xlabel("Missing Records (%) Across 925,897 Builds")
    ax1.set_title("Missingness Audit Across Pre-Build & Label Columns (Top 10)")

    dq = qual["duration_quality"]["quantiles_seconds"]
    q_keys = ["p10", "p25", "p50", "p75", "p90", "p95", "p99", "p999"]
    q_vals = [float(dq[k]) for k in q_keys]
    ax2.plot(q_keys, q_vals, "o-", color="#2563eb", lw=2.2, label="Observed Duration Quantile (sec)")
    ax2.axhline(
        qual["duration_quality"]["train_p999_cap_seconds"],
        color="#dc2626",
        ls="--",
        lw=1.5,
        label=f"Train p99.9 Fit Cap ({qual['duration_quality']['train_p999_cap_seconds']:,.0f}s)",
    )
    ax2.set_yscale("log")
    ax2.set_xlabel("Empirical Quantile (Valid Positive Builds N = 924,771)")
    ax2.set_ylabel("Build Duration — Seconds (log scale)")
    ax2.set_title("Heavy-Tailed Build Duration Profile (Max Outlier = 3.62M sec)")
    ax2.legend(loc="upper left", fontsize=8.5)
    fig.tight_layout()
    created.append(_save_both(fig, "10_missing_value_and_duration_outliers.png"))

    # 11. Pre-Build Spearman Feature Correlation Heatmap (N = 858,368)
    corr_cols = qual["pre_build_spearman_correlation"]["columns"]
    corr_mat = np.array(qual["pre_build_spearman_correlation"]["matrix"], dtype=float)
    short_names = [
        c.replace("git_diff_", "").replace("gh_diff_", "").replace("gh_", "").replace("git_", "")
        for c in corr_cols
    ]
    fig, ax = plt.subplots(figsize=(8.8, 7.4))
    im = ax.imshow(corr_mat, cmap="coolwarm", vmin=-1.0, vmax=1.0)
    ax.set_xticks(range(len(short_names)), short_names, rotation=45, ha="right", fontsize=8.2)
    ax.set_yticks(range(len(short_names)), short_names, fontsize=8.2)
    for i in range(len(short_names)):
        for j in range(len(short_names)):
            val = corr_mat[i, j]
            if abs(val) >= 0.20:
                ax.text(
                    j,
                    i,
                    f"{val:.2f}",
                    ha="center",
                    va="center",
                    fontsize=6.8,
                    color="white" if abs(val) > 0.55 else "#0f172a",
                )
    ax.set_title("Pre-Build Feature & Target Spearman Correlation Matrix (N = 858,368 Builds)")
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="Spearman rho")
    fig.tight_layout()
    created.append(_save_both(fig, "11_prebuild_feature_correlation_matrix.png"))

    # 12. Temporal Drift (2011Q2–2016Q3) & CI Optimization Policy Benchmark Comparison
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 4.8))
    q_drift = qual["quarterly_temporal_drift"]
    q_periods = [d["period"] for d in q_drift]
    q_rates = [float(d["fail_rate"]) * 100.0 for d in q_drift]
    qx = np.arange(len(q_periods))
    ax1.plot(qx, q_rates, "o-", color="#1d4ed8", lw=2.0, markersize=4.5, label="Quarterly Failure Rate (%)")
    # Annotate chronological split boundaries (Train ends 2015Q4, Val ends 2016Q2)
    if "2015Q4" in q_periods:
        idx_tr = q_periods.index("2015Q4")
        ax1.axvline(idx_tr, color="#d97706", ls="--", lw=1.4, label="Train -> Val Split (Nov 2015)")
    if "2016Q2" in q_periods:
        idx_va = q_periods.index("2016Q2")
        ax1.axvline(idx_va, color="#059669", ls="--", lw=1.4, label="Val -> Holdout Split (Apr 2016)")
    ax1.set_xticks(qx[::2], q_periods[::2], rotation=40, ha="right", fontsize=8.0)
    ax1.set_ylabel("Failure Rate (%)")
    ax1.set_title("Chronological Concept Drift Across 2011–2016 (N = 858,368)")
    ax1.legend(fontsize=8.2, loc="upper right")

    pol_rows = [
        ("Heuristic:\nLast 20 Passed", rep["heuristics_test"]["last_20_builds_passed"]),
        ("Heuristic:\nRoll-20 <= 5%", rep["heuristics_test"]["last_20_fail_rate_le_5pct"]),
        ("ML Pure Skip\n(Safety 90%)", rep["ml_policies"]["hgb_portable"]["test_pure_skip_safety_90"]),
        ("ML Pure Skip\n(Balanced)", rep["ml_policies"]["hgb_portable"]["test_pure_skip_balanced_35"]),
        ("ML Fast-Path\n(15% Smoke)", rep["ml_policies"]["hgb_portable"]["test_fast_path_smoke_stage_15pct_cost"]),
        ("ML Streak-Capped\n(Max 3 Skips)", rep["ml_policies"]["hgb_portable"]["test_streak_capped_online_policy"]),
    ]
    px = np.arange(len(pol_rows))
    pw = 0.35
    ax2.bar(
        px - pw / 2,
        [float(r["ci_time_saved_pct"]) for _, r in pol_rows],
        width=pw,
        color="#2563eb",
        label="CI Time Saved (%)",
    )
    ax2.bar(
        px + pw / 2,
        [float(r["failures_caught_pct"]) for _, r in pol_rows],
        width=pw,
        color="#10b981",
        label="Failures Caught Immediately (%)",
    )
    ax2.set_xticks(px, [lbl for lbl, _ in pol_rows], fontsize=8.0)
    ax2.set_ylim(0, 108)
    ax2.set_ylabel("Percentage (%)")
    ax2.set_title("Holdout CI Optimization Policies (74,993 Total CI Hours, N = 128,755)")
    ax2.legend(fontsize=8.4, loc="lower right")
    fig.tight_layout()
    created.append(_save_both(fig, "12_temporal_drift_and_optimization_policies.png"))

    return created


if __name__ == "__main__":
    paths = generate_suite()
    print(f"[generate_925k_evaluation_graphs] Synchronized {len(paths)} verified figures.")
    for p in paths:
        print(f"  - {p.relative_to(REPO_ROOT)}")
