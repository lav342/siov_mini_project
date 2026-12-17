"""Machine Learning Intrusion Detection & Trust-vs-ML-vs-Combined Evaluation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# STRICT FEATURE LIST: Zero ground-truth or attack-injection metadata allowed!
ML_FEATURE_COLUMNS = [
    "actual_speed",
    "reported_speed",
    "speed_deviation",
    "message_consistency",
    "comm_reliability",
    "packet_delivery_ratio",
    "direct_trust",
    "indirect_trust",
    "dynamic_trust",
    "message_frequency",
    "behaviour_change",
    "event_report_consistency",
]

ML_ONLY_FEATURE_COLUMNS = [
    "actual_speed",
    "reported_speed",
    "speed_deviation",
    "packet_delivery_ratio",
    "message_frequency",
    "behaviour_change",
    "event_report_consistency",
]

FORBIDDEN_LEAKAGE_COLUMNS = {
    "is_malicious",
    "is_malicious_active",
    "attack_type",
    "start_time",
    "end_time",
    "original_value",
    "manipulated_value",
}


def build_ml_feature_dataset(processed_run_dirs: List[Path]) -> pd.DataFrame:
    """
    Build clean per-(run_id, timestamp, vehicle_id) ML dataset from real simulation outputs.
    """
    frames = []
    for pdir in processed_run_dirs:
        veh_path = pdir / "vehicles.csv"
        msg_path = pdir / "messages.csv"
        trust_path = pdir / "trust.csv"
        ev_path = pdir / "events.csv"
        if not veh_path.exists():
            continue

        veh = pd.read_csv(veh_path, dtype={"vehicle_id": str, "cluster_head_id": str})
        msgs = pd.read_csv(msg_path, dtype={"sender_id": str, "receiver_id": str}) if msg_path.exists() else pd.DataFrame()
        tr = pd.read_csv(trust_path, dtype={"vehicle_id": str, "ch_id": str}) if trust_path.exists() else pd.DataFrame()
        ev = pd.read_csv(ev_path, dtype={"reporter_id": str}) if ev_path.exists() else pd.DataFrame()

        veh["t_sec"] = veh["timestamp"].round(0).astype(int)

        # Merge CH trust metrics per (t_sec, vehicle_id)
        if not tr.empty:
            tr["t_sec"] = tr["timestamp"].round(0).astype(int)
            tr_agg = tr.groupby(["t_sec", "vehicle_id"], as_index=False).agg({
                "direct_trust": "mean",
                "indirect_trust": "mean",
                "temporal_trust": "mean",
                "message_consistency": "mean",
                "comm_reliability": "mean",
                "behavioural_consistency": "mean",
            }).rename(columns={"temporal_trust": "dynamic_trust"})
            veh = veh.merge(tr_agg, on=["t_sec", "vehicle_id"], how="left")
        else:
            for col, default in [
                ("direct_trust", 0.75),
                ("indirect_trust", 0.75),
                ("dynamic_trust", 0.75),
                ("message_consistency", 1.0),
                ("comm_reliability", 1.0),
                ("behavioural_consistency", 1.0),
            ]:
                veh[col] = default

        # Message frequency & PDR per vehicle per second
        if not msgs.empty:
            msgs["t_sec"] = msgs["timestamp"].round(0).astype(int)
            tx_counts = msgs[msgs["direction"] == "TX"].groupby(["t_sec", "sender_id"]).size().rename("message_frequency")
            veh = veh.merge(tx_counts, left_on=["t_sec", "vehicle_id"], right_index=True, how="left")
            veh["message_frequency"] = veh["message_frequency"].fillna(0.0)
        else:
            veh["message_frequency"] = 0.0

        # Event report consistency (1.0 if no rejected events by this vehicle around t, lower if rejected)
        if not ev.empty:
            ev["t_sec"] = ev["timestamp"].round(0).astype(int)
            rej = ev[ev["state"] == "REJECTED"].groupby("reporter_id")["t_sec"].min().to_dict()
            def ev_cons(row):
                t_rej = rej.get(str(row["vehicle_id"]))
                if t_rej is not None and row["t_sec"] >= t_rej:
                    return 0.2
                return 1.0
            veh["event_report_consistency"] = veh.apply(ev_cons, axis=1)
        else:
            veh["event_report_consistency"] = 1.0

        # Sort per vehicle to compute temporal deltas cleanly
        veh = veh.sort_values(["vehicle_id", "timestamp"]).reset_index(drop=True)
        veh["actual_speed"] = veh["speed_actual"].astype(float)
        veh["reported_speed"] = veh["speed_reported"].astype(float)
        veh["speed_deviation"] = (veh["reported_speed"] - veh["actual_speed"]).abs()
        veh["packet_delivery_ratio"] = np.clip(
            veh["rx_count"].astype(float) / np.maximum(1.0, veh["tx_count"].astype(float) + veh["rx_count"].astype(float)),
            0.0,
            1.0,
        )
        veh["behaviour_change"] = (
            veh.groupby("vehicle_id")["speed_deviation"].diff().abs().fillna(0.0)
            + veh.groupby("vehicle_id")["message_consistency"].ffill().fillna(1.0).diff().abs().fillna(0.0) * 10.0
        )

        # Fill missing trust priors for CHs or first ticks
        for col, default in [
            ("direct_trust", 0.78),
            ("indirect_trust", 0.78),
            ("dynamic_trust", 0.78),
            ("message_consistency", 1.0),
            ("comm_reliability", 1.0),
        ]:
            veh[col] = veh[col].fillna(default)

        # Target label: ONLY used as y (never in X!)
        veh["is_malicious"] = veh["is_malicious_active"].astype(int)
        frames.append(veh)

    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def _compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, object]:
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = [int(x) for x in cm.ravel()]
    fpr = fp / max(1, fp + tn)
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "false_positive_rate": round(float(fpr), 4),
        "confusion_matrix": [[tn, fp], [fn, tp]],
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
    }


def _compute_detection_latency(df_test: pd.DataFrame, pred_col: str) -> float:
    """Mean seconds from first malicious tick per (run_id, vehicle_id) to first positive detection."""
    latencies = []
    mal = df_test[df_test["is_malicious"] == 1]
    for (rid, vid), grp in mal.groupby(["run_id", "vehicle_id"]):
        t_start = float(grp["timestamp"].min())
        det = grp[grp[pred_col] == 1]
        if not det.empty:
            latencies.append(float(det["timestamp"].min()) - t_start)
    if not latencies:
        return float("nan")
    return round(float(np.mean(latencies)), 3)


def train_and_evaluate_models(
    df: pd.DataFrame,
    models_dir: Path,
    results_dir: Path,
    random_state: int = 42,
    trust_threshold: float = 0.62,
) -> Dict[str, object]:
    """
    Train Random Forest, Logistic Regression, and Isolation Forest with strict
    vehicle-wise GroupShuffleSplit (zero data leakage), compare Trust-only vs
    ML-only vs Combined Trust+ML, and save models & metrics.
    """
    assert set(ML_FEATURE_COLUMNS).isdisjoint(FORBIDDEN_LEAKAGE_COLUMNS), "Data leakage detected in feature list!"

    models_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)

    # Group by (run_id + vehicle_id) OR vehicle_id alone so the same vehicle never straddles train & test
    groups = df["vehicle_id"].astype(str)
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.30, random_state=random_state)
    train_idx, test_idx = next(splitter.split(df, df["is_malicious"], groups=groups))

    train_df = df.iloc[train_idx].copy()
    test_df = df.iloc[test_idx].copy()

    # Verify zero vehicle overlap between train and test!
    overlap = set(train_df["vehicle_id"].unique()) & set(test_df["vehicle_id"].unique())
    assert len(overlap) == 0, f"Vehicle-wise split leakage: {overlap}"

    X_train = train_df[ML_FEATURE_COLUMNS].astype(float)
    y_train = train_df["is_malicious"].astype(int).to_numpy()
    X_test = test_df[ML_FEATURE_COLUMNS].astype(float)
    y_test = test_df["is_malicious"].astype(int).to_numpy()

    # 1. Random Forest (Full features)
    rf = RandomForestClassifier(n_estimators=150, max_depth=10, class_weight="balanced", random_state=random_state)
    rf.fit(X_train, y_train)
    rf_pred = rf.predict(X_test)
    rf_prob = rf.predict_proba(X_test)[:, 1] if len(rf.classes_) == 2 else rf_pred.astype(float)

    # 2. Logistic Regression
    lr = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=random_state)),
    ])
    lr.fit(X_train, y_train)
    lr_pred = lr.predict(X_test)

    # 3. Isolation Forest (trained ONLY on normal training samples!)
    normal_train = X_train[y_train == 0]
    iso = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", IsolationForest(contamination=0.05, random_state=random_state)),
    ])
    iso.fit(normal_train if len(normal_train) > 20 else X_train)
    iso_raw = iso.predict(X_test)
    iso_pred = np.where(iso_raw == -1, 1, 0)

    # A. Trust-only detection
    trust_pred = (test_df["dynamic_trust"].astype(float) < trust_threshold).astype(int).to_numpy()

    # B. ML-only detection (RF trained WITHOUT trust columns)
    rf_ml_only = RandomForestClassifier(n_estimators=150, max_depth=10, class_weight="balanced", random_state=random_state)
    rf_ml_only.fit(train_df[ML_ONLY_FEATURE_COLUMNS].astype(float), y_train)
    ml_only_pred = rf_ml_only.predict(test_df[ML_ONLY_FEATURE_COLUMNS].astype(float))

    # C. Combined Trust + ML detection
    combined_pred = np.where((trust_pred == 1) | (rf_prob >= 0.50), 1, 0)

    test_df["rf_pred"] = rf_pred
    test_df["rf_prob"] = rf_prob
    test_df["lr_pred"] = lr_pred
    test_df["iso_pred"] = iso_pred
    test_df["trust_only_pred"] = trust_pred
    test_df["ml_only_pred"] = ml_only_pred
    test_df["combined_pred"] = combined_pred

    metrics = {
        "split_info": {
            "train_rows": int(len(train_df)),
            "test_rows": int(len(test_df)),
            "train_vehicles": int(train_df["vehicle_id"].nunique()),
            "test_vehicles": int(test_df["vehicle_id"].nunique()),
            "vehicle_overlap": 0,
            "train_malicious_rows": int(y_train.sum()),
            "test_malicious_rows": int(y_test.sum()),
        },
        "models": {
            "Random Forest": {
                **_compute_metrics(y_test, rf_pred),
                "detection_latency_s": _compute_detection_latency(test_df, "rf_pred"),
            },
            "Logistic Regression": {
                **_compute_metrics(y_test, lr_pred),
                "detection_latency_s": _compute_detection_latency(test_df, "lr_pred"),
            },
            "Isolation Forest": {
                **_compute_metrics(y_test, iso_pred),
                "detection_latency_s": _compute_detection_latency(test_df, "iso_pred"),
            },
        },
        "comparison": {
            "A_Trust_Only": {
                **_compute_metrics(y_test, trust_pred),
                "detection_latency_s": _compute_detection_latency(test_df, "trust_only_pred"),
            },
            "B_ML_Only": {
                **_compute_metrics(y_test, ml_only_pred),
                "detection_latency_s": _compute_detection_latency(test_df, "ml_only_pred"),
            },
            "C_Combined_Trust_ML": {
                **_compute_metrics(y_test, combined_pred),
                "detection_latency_s": _compute_detection_latency(test_df, "combined_pred"),
            },
        },
        "feature_importance": {
            col: round(float(imp), 4)
            for col, imp in sorted(zip(ML_FEATURE_COLUMNS, rf.feature_importances_), key=lambda x: -x[1])
        },
    }

    joblib.dump(rf, models_dir / "random_forest.joblib")
    joblib.dump(lr, models_dir / "logistic_regression.joblib")
    joblib.dump(iso, models_dir / "isolation_forest.joblib")
    joblib.dump(rf_ml_only, models_dir / "random_forest_ml_only.joblib")

    with open(results_dir / "ml_metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    test_df.to_csv(results_dir / "ml_test_predictions.csv", index=False)

    return metrics
