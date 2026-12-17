"""Improved V2 & Multi-Seed Export, ML Calibration Benchmark, Audit & Plotting Pipeline.
Preserves exp01-exp10 original outputs completely untouched.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.attacks.validator import summarize_attacks
from src.audit.hash_chain import TamperEvidentAuditLog, build_audit_log_from_run
from src.communication.analytics import summarize_messages
from src.data_collection.pipeline import export_run_datasets
from src.ml.improved_detector import RUN_SEED_MAP, build_v2_ml_dataset, run_improved_ml_benchmark

V2_EXPERIMENTS = list(RUN_SEED_MAP.keys())


def generate_improved_plots(results_dir: Path, ml_out: Dict[str, object]) -> List[Path]:
    plots_dir = results_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)
    plt.style.use("dark_background")
    saved: List[Path] = []

    comp_df = pd.read_csv(results_dir / "IMPROVED_ML_COMPARISON.csv")
    atk_df = pd.read_csv(results_dir / "ATTACK_WISE_DETECTION.csv")
    seed_df = pd.read_csv(results_dir / "MULTI_SEED_RESULTS.csv")

    # 1. Improved 8-Method Comparison Chart
    fig, ax = plt.subplots(figsize=(12, 5.2), dpi=150)
    x = np.arange(len(comp_df))
    w = 0.2
    ax.bar(x - 1.5 * w, comp_df["precision"], w, label="Precision", color="#38bdf8")
    ax.bar(x - 0.5 * w, comp_df["recall"], w, label="Recall", color="#34d399")
    ax.bar(x + 0.5 * w, comp_df["f1_score"], w, label="F1-Score", color="#a78bfa")
    ax.bar(x + 1.5 * w, comp_df["false_positive_rate"], w, label="FPR", color="#f87171")
    ax.set_xticks(x)
    ax.set_xticklabels([m.replace("_", " ") for m in comp_df["method"]], rotation=22, ha="right", fontsize=8.5)
    ax.set_ylim(0, 1.08)
    ax.set_title("Improved Trust + Calibrated ML Fusion Comparison (Held-Out Vehicles)", fontsize=12, fontweight="bold")
    ax.legend(frameon=False, ncol=4)
    ax.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    p1 = plots_dir / "improved_ml_comparison.png"
    fig.savefig(p1)
    plt.close(fig)
    saved.append(p1)

    # 2. Confusion Matrices for Key Methods
    key_methods = [
        "A_Trust_Only",
        "Original_OR_Fusion",
        "D_Calibrated_RF_Trust_Fusion",
        "E_Calibrated_LR_Trust_Fusion",
        "F_Validation_Tuned_Fusion",
    ]
    fig, axes = plt.subplots(1, len(key_methods), figsize=(17, 3.6), dpi=150)
    for ax, mname in zip(axes, key_methods):
        m = ml_out["methods"][mname]
        cm = np.array(m["confusion_matrix"])
        ax.imshow(cm, cmap="Blues")
        for i in range(2):
            for j in range(2):
                ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center", color="white" if cm[i, j] > cm.max() * 0.45 else "#cbd5e1", fontsize=10, fontweight="bold")
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_xticklabels(["Pred 0", "Pred 1"], fontsize=8)
        ax.set_yticklabels(["True 0", "True 1"], fontsize=8)
        ax.set_title(f"{mname.replace('_', ' ')}\nF1={m['f1_score']:.3f} FPR={m['false_positive_rate']:.4f}", fontsize=8.5)
    fig.tight_layout()
    p2 = plots_dir / "improved_confusion_matrices.png"
    fig.savefig(p2)
    plt.close(fig)
    saved.append(p2)

    # 3. Attack-Wise Recall Breakdown (highlighting FALSE_TRAFFIC_REC & FALSE_ROAD_EVENT)
    piv = atk_df.pivot(index="attack_type", columns="method", values="recall")
    cols_order = [c for c in ["A_Trust_Only", "Original_OR_Fusion", "D_Calibrated_RF_Trust_Fusion", "E_Calibrated_LR_Trust_Fusion", "F_Validation_Tuned_Fusion"] if c in piv.columns]
    piv = piv[cols_order]
    fig, ax = plt.subplots(figsize=(11.5, 5.2), dpi=150)
    piv.plot(kind="bar", ax=ax, width=0.78)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Recall on Held-Out Test Vehicles")
    ax.set_title("Attack-Wise Detection Recall (Including FALSE_TRAFFIC_REC & FALSE_ROAD_EVENT)", fontsize=12, fontweight="bold")
    ax.tick_params(axis="x", rotation=18)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    p3 = plots_dir / "attack_wise_detection.png"
    fig.savefig(p3)
    plt.close(fig)
    saved.append(p3)

    # 4. Multi-Seed F1 Stability Across Route Seeds
    if not seed_df.empty:
        piv_s = seed_df.pivot(index="route_seed", columns="method", values="f1_score")
        fig, ax = plt.subplots(figsize=(10, 4.6), dpi=150)
        piv_s.plot(kind="bar", ax=ax, width=0.75)
        ax.set_ylim(0, 1.08)
        ax.set_ylabel("Held-Out Test F1-Score")
        ax.set_xlabel("SUMO Erlangen Route Seed")
        ax.set_title("Multi-Seed Generalization Stability Across Independent Route Seeds", fontsize=12, fontweight="bold")
        ax.tick_params(axis="x", rotation=0)
        ax.legend(frameon=False, fontsize=8)
        ax.grid(axis="y", alpha=0.2)
        fig.tight_layout()
        p4 = plots_dir / "multi_seed_stability.png"
        fig.savefig(p4)
        plt.close(fig)
        saved.append(p4)

    return saved


def main() -> None:
    raw_runs_root = ROOT / "results" / "runs"
    processed_root = ROOT / "data" / "processed"
    models_dir = ROOT / "models"
    results_dir = ROOT / "results"

    processed_dirs: List[Path] = []
    v2_summary_rows = []

    for exp in V2_EXPERIMENTS:
        rdir = raw_runs_root / exp
        if not rdir.exists() or not (rdir / "mobility_telemetry.csv").exists():
            continue
        meta = export_run_datasets(rdir, processed_root, exp)
        pdir = processed_root / exp
        processed_dirs.append(pdir)

        msgs_df = pd.read_csv(pdir / "messages.csv", dtype={"sender_id": str, "receiver_id": str}, low_memory=False)
        msg_stats = summarize_messages(msgs_df)
        tr_df = pd.read_csv(pdir / "trust.csv", dtype={"vehicle_id": str, "ch_id": str}, low_memory=False)
        el_df = pd.read_csv(pdir / "elections.csv", dtype={"old_ch_id": str, "new_ch_id": str})
        ev_df = pd.read_csv(pdir / "events.csv", dtype={"reporter_id": str})
        atk_df = pd.read_csv(pdir / "attacks.csv", dtype={"attacker_id": str})
        atk_stats = summarize_attacks(atk_df)

        audit_log = build_audit_log_from_run(exp, tr_df, el_df, ev_df)
        audit_log.save_csv(pdir / "audit_log.csv")
        ok, _, _ = TamperEvidentAuditLog.verify_csv(pdir / "audit_log.csv")

        v2_summary_rows.append({
            "run_id": exp,
            "route_seed": RUN_SEED_MAP[exp],
            "loaded": meta["sumo"]["loaded"],
            "inserted": meta["sumo"]["inserted"],
            "collisions": meta["sumo"]["collisions"],
            "teleports": meta["sumo"]["teleports"],
            "tx_messages": msg_stats["total_tx"],
            "rx_messages": msg_stats["total_rx"],
            "mean_delay_ms": msg_stats["mean_delay_ms"],
            "verified_events": int((ev_df["state"] == "VERIFIED").sum()) if not ev_df.empty else 0,
            "rejected_events": int((ev_df["state"] == "REJECTED").sum()) if not ev_df.empty else 0,
            "attack_records": atk_stats["total_attack_events"],
            "mean_trust": round(float(tr_df["temporal_trust"].mean()), 4) if not tr_df.empty else 1.0,
            "audit_valid": ok,
        })

    pd.DataFrame(v2_summary_rows).to_csv(results_dir / "v2_experiment_summary.csv", index=False)

    ml_v2_df = build_v2_ml_dataset(processed_dirs)
    ml_v2_df.to_csv(processed_root / "ml_v2_dataset.csv", index=False)

    ml_out = run_improved_ml_benchmark(ml_v2_df, models_dir, results_dir, random_state=42)
    plots = generate_improved_plots(results_dir, ml_out)

    print(json.dumps({
        "v2_runs_processed": [p.name for p in processed_dirs],
        "split_info": ml_out["split_info"],
        "hyperparameters_and_fusion": ml_out["hyperparameters_and_fusion"],
        "methods": ml_out["methods"],
        "plots": [str(p) for p in plots],
    }, indent=2))


if __name__ == "__main__":
    main()
