"""One-command SIOV research data processing, ML training, audit logging, and plotting pipeline."""

from __future__ import annotations

import argparse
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
from src.ml.detector import build_ml_feature_dataset, train_and_evaluate_models

EXPERIMENTS = [
    "exp01_normal_traffic",
    "exp02_dynamic_clustering",
    "exp03_pothole_event",
    "exp04_accident_event",
    "exp05_false_speed_attack",
    "exp06_on_off_attack",
    "exp07_false_event_attack",
    "exp08_combined_scenario",
    "exp09_ch_failure",
    "exp10_trust_ml_benchmark",
]


def generate_research_plots(
    processed_root: Path,
    results_dir: Path,
    ml_metrics: Dict[str, object],
) -> List[Path]:
    plots_dir = results_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)
    saved: List[Path] = []

    plt.style.use("dark_background")

    # 1. Model & Detection Paradigm Comparison (Precision, Recall, F1, FPR)
    fig, ax = plt.subplots(figsize=(10, 5), dpi=150)
    labels = []
    prec, rec, f1, fpr = [], [], [], []
    for k, m in ml_metrics["models"].items():
        labels.append(k)
        prec.append(m["precision"])
        rec.append(m["recall"])
        f1.append(m["f1_score"])
        fpr.append(m["false_positive_rate"])
    for k, m in ml_metrics["comparison"].items():
        labels.append(k.replace("_", " "))
        prec.append(m["precision"])
        rec.append(m["recall"])
        f1.append(m["f1_score"])
        fpr.append(m["false_positive_rate"])

    x = np.arange(len(labels))
    w = 0.2
    ax.bar(x - 1.5 * w, prec, w, label="Precision", color="#38bdf8")
    ax.bar(x - 0.5 * w, rec, w, label="Recall", color="#34d399")
    ax.bar(x + 0.5 * w, f1, w, label="F1-Score", color="#a78bfa")
    ax.bar(x + 1.5 * w, fpr, w, label="FPR", color="#f87171")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=20, ha="right", fontsize=9)
    ax.set_ylim(0, 1.08)
    ax.set_title("Intrusion Detection Performance: Models & Trust-ML Comparison", fontsize=12, fontweight="bold")
    ax.legend(frameon=False, ncol=4)
    ax.grid(axis="y", alpha=0.2)
    fig.tight_layout()
    p1 = plots_dir / "ml_comparison.png"
    fig.savefig(p1)
    plt.close(fig)
    saved.append(p1)

    # 2. Trust Evolution under Combined Attack Scenario (exp08)
    exp08_trust = processed_root / "exp08_combined_scenario" / "trust.csv"
    exp08_veh = processed_root / "exp08_combined_scenario" / "vehicles.csv"
    if exp08_trust.exists() and exp08_veh.exists():
        tr = pd.read_csv(exp08_trust, dtype={"vehicle_id": str})
        veh = pd.read_csv(exp08_veh, dtype={"vehicle_id": str})
        mal_ids = set(veh[veh["is_malicious_active"] == 1]["vehicle_id"].unique())
        tr["status"] = tr["vehicle_id"].apply(lambda v: "Malicious" if v in mal_ids else "Honest")
        tr["t_bin"] = (tr["timestamp"] // 5) * 5
        curve = tr.groupby(["t_bin", "status"], as_index=False)["temporal_trust"].mean()

        fig, ax = plt.subplots(figsize=(9, 4.5), dpi=150)
        for st, col in [("Honest", "#34d399"), ("Malicious", "#f87171")]:
            sub = curve[curve["status"] == st]
            if not sub.empty:
                ax.plot(sub["t_bin"], sub["temporal_trust"], marker="o", markersize=3, linewidth=2.2, label=st, color=col)
        ax.axhline(0.60, color="#fbbf24", linestyle="--", linewidth=1, label="Trusted Threshold (0.60)")
        ax.axhline(0.40, color="#ef4444", linestyle=":", linewidth=1, label="Untrusted Threshold (0.40)")
        ax.set_ylim(0, 1.05)
        ax.set_xlabel("Simulation Time (s)")
        ax.set_ylabel("Mean Temporal Trust")
        ax.set_title("Dynamic Trust Evolution: Honest vs Malicious Vehicles (exp08)", fontsize=12, fontweight="bold")
        ax.legend(frameon=False)
        ax.grid(alpha=0.2)
        fig.tight_layout()
        p2 = plots_dir / "trust_evolution_exp08.png"
        fig.savefig(p2)
        plt.close(fig)
        saved.append(p2)

    # 3. Feature Importance (Random Forest)
    fi = ml_metrics.get("feature_importance", {})
    if fi:
        fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
        cols = list(fi.keys())[::-1]
        vals = [fi[c] for c in cols]
        ax.barh(cols, vals, color="#38bdf8")
        ax.set_xlabel("Gini Importance")
        ax.set_title("Random Forest Intrusion Detection Feature Importance", fontsize=12, fontweight="bold")
        ax.grid(axis="x", alpha=0.2)
        fig.tight_layout()
        p3 = plots_dir / "feature_importance.png"
        fig.savefig(p3)
        plt.close(fig)
        saved.append(p3)

    return saved


def run_all_processing() -> Dict[str, object]:
    raw_runs_root = ROOT / "results" / "runs"
    processed_root = ROOT / "data" / "processed"
    models_dir = ROOT / "models"
    results_dir = ROOT / "results"

    processed_root.mkdir(parents=True, exist_ok=True)
    summary_rows = []
    processed_dirs: List[Path] = []

    for exp in EXPERIMENTS:
        rdir = raw_runs_root / exp
        if not rdir.exists() or not (rdir / "mobility_telemetry.csv").exists():
            continue
        meta = export_run_datasets(rdir, processed_root, exp)
        pdir = processed_root / exp
        processed_dirs.append(pdir)

        msgs_df = pd.read_csv(pdir / "messages.csv", dtype={"sender_id": str, "receiver_id": str})
        msg_stats = summarize_messages(msgs_df)
        tr_df = pd.read_csv(pdir / "trust.csv", dtype={"vehicle_id": str, "ch_id": str})
        el_df = pd.read_csv(pdir / "elections.csv", dtype={"old_ch_id": str, "new_ch_id": str})
        ev_df = pd.read_csv(pdir / "events.csv", dtype={"reporter_id": str})
        atk_df = pd.read_csv(pdir / "attacks.csv", dtype={"attacker_id": str})
        atk_stats = summarize_attacks(atk_df)

        summary_rows.append({
            "run_id": exp,
            "loaded_vehicles": meta["sumo"]["loaded"],
            "inserted_vehicles": meta["sumo"]["inserted"],
            "peak_running": meta["sumo"]["peak_running"],
            "fcd_records": meta["sumo"]["fcd_records"],
            "tx_messages": msg_stats["total_tx"],
            "rx_messages": msg_stats["total_rx"],
            "mean_delay_ms": msg_stats["mean_delay_ms"],
            "mac_sent_packets": meta["omnet_mac"]["sent_packets"],
            "mac_total_lost": meta["omnet_mac"]["total_lost_packets"],
            "unique_clusters": meta["counts"]["unique_clusters"],
            "ch_elections": meta["counts"]["elections"],
            "verified_events": int((ev_df["state"] == "VERIFIED").sum()) if not ev_df.empty else 0,
            "rejected_events": int((ev_df["state"] == "REJECTED").sum()) if not ev_df.empty else 0,
            "attack_records": atk_stats["total_attack_events"],
            "mean_trust": round(float(tr_df["temporal_trust"].mean()), 4) if not tr_df.empty else 1.0,
            "min_trust": round(float(tr_df["temporal_trust"].min()), 4) if not tr_df.empty else 1.0,
        })

    # Build ML dataset & train models across runs
    ml_df = build_ml_feature_dataset(processed_dirs)
    ml_df.to_csv(processed_root / "ml_dataset.csv", index=False)
    ml_metrics = train_and_evaluate_models(ml_df, models_dir, results_dir, random_state=42)

    # Load test predictions to include ML detections in audit log where available
    pred_df = pd.read_csv(results_dir / "ml_test_predictions.csv", dtype={"vehicle_id": str})

    # Build and verify SHA-256 tamper-evident audit logs for every run
    audit_status = {}
    for pdir in processed_dirs:
        exp = pdir.name
        tr_df = pd.read_csv(pdir / "trust.csv", dtype={"vehicle_id": str, "ch_id": str})
        el_df = pd.read_csv(pdir / "elections.csv", dtype={"old_ch_id": str, "new_ch_id": str})
        ev_df = pd.read_csv(pdir / "events.csv", dtype={"reporter_id": str})
        sub_pred = pred_df[pred_df["run_id"] == exp] if not pred_df.empty else pd.DataFrame()
        audit_log = build_audit_log_from_run(exp, tr_df, el_df, ev_df, sub_pred)
        audit_path = pdir / "audit_log.csv"
        audit_log.save_csv(audit_path)
        ok, bad_idx, msg = TamperEvidentAuditLog.verify_dataframe(audit_log.to_dataframe())
        audit_status[exp] = {"valid": ok, "records": len(audit_log.records), "message": msg}

    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv(results_dir / "experiment_summary.csv", index=False)
    with open(results_dir / "audit_verification.json", "w", encoding="utf-8") as f:
        json.dump(audit_status, f, indent=2)

    plots = generate_research_plots(processed_root, results_dir, ml_metrics)

    return {
        "processed_runs": [p.name for p in processed_dirs],
        "ml_metrics": ml_metrics,
        "audit_status": audit_status,
        "plots": [str(p) for p in plots],
    }


def main():
    parser = argparse.ArgumentParser(description="SIOV Research Data, ML, Audit & Plotting Pipeline")
    parser.parse_args()
    out = run_all_processing()
    print(json.dumps({
        "processed_runs": out["processed_runs"],
        "models": out["ml_metrics"]["models"],
        "comparison": out["ml_metrics"]["comparison"],
        "plots": out["plots"],
    }, indent=2))


if __name__ == "__main__":
    main()
