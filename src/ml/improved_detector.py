"""Improved Trust + ML Fusion, Calibration, Multi-Seed, and Attack-Wise Evaluation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.ml.detector import FORBIDDEN_LEAKAGE_COLUMNS

ML_V2_FEATURE_COLUMNS = [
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
    "rec_credibility",
    "rec_deviation",
]

ML_V2_ONLY_COLUMNS = [
    "actual_speed",
    "reported_speed",
    "speed_deviation",
    "packet_delivery_ratio",
    "message_frequency",
    "behaviour_change",
    "event_report_consistency",
    "rec_credibility",
    "rec_deviation",
]

RUN_SEED_MAP = {
    "exp11_v2_normal_traffic": 42,
    "exp12_v2_false_speed": 42,
    "exp13_v2_on_off": 42,
    "exp14_v2_false_traffic_rec": 42,
    "exp15_v2_false_event": 42,
    "exp16_v2_combined": 42,
    "exp17_s101_normal": 101,
    "exp18_s101_combined": 101,
    "exp19_s101_false_rec": 101,
    "exp20_s203_normal": 203,
    "exp21_s203_combined": 203,
    "exp22_s203_false_rec": 203,
    "exp23_s303_normal": 303,
    "exp24_s303_combined": 303,
    "exp25_s303_false_rec": 303,
}


def build_v2_ml_dataset(processed_run_dirs: List[Path]) -> pd.DataFrame:
    """Build leakage-free ML dataset including observable recommendation-integrity features."""
    frames = []
    for pdir in processed_run_dirs:
        veh_path = pdir / "vehicles.csv"
        msg_path = pdir / "messages.csv"
        trust_path = pdir / "trust.csv"
        ev_path = pdir / "events.csv"
        if not veh_path.exists():
            continue

        veh = pd.read_csv(veh_path, dtype={"vehicle_id": str, "cluster_head_id": str})
        msgs = pd.read_csv(msg_path, dtype={"sender_id": str, "receiver_id": str}, low_memory=False) if msg_path.exists() else pd.DataFrame()
        tr = pd.read_csv(trust_path, dtype={"vehicle_id": str, "ch_id": str}, low_memory=False) if trust_path.exists() else pd.DataFrame()
        ev = pd.read_csv(ev_path, dtype={"reporter_id": str}) if ev_path.exists() else pd.DataFrame()

        veh["t_sec"] = veh["timestamp"].round(0).astype(int)
        veh["route_seed"] = RUN_SEED_MAP.get(pdir.name, 42)

        if not tr.empty:
            tr["t_sec"] = tr["timestamp"].round(0).astype(int)
            agg_dict = {
                "direct_trust": "mean",
                "indirect_trust": "mean",
                "temporal_trust": "mean",
                "message_consistency": "mean",
                "comm_reliability": "mean",
                "behavioural_consistency": "mean",
            }
            if "rec_credibility" in tr.columns:
                agg_dict["rec_credibility"] = "mean"
            if "rec_deviation" in tr.columns:
                agg_dict["rec_deviation"] = "max"
            tr_agg = tr.groupby(["t_sec", "vehicle_id"], as_index=False).agg(agg_dict).rename(
                columns={"temporal_trust": "dynamic_trust"}
            )
            veh = veh.merge(tr_agg, on=["t_sec", "vehicle_id"], how="left")
        else:
            veh["direct_trust"] = 0.78
            veh["indirect_trust"] = 0.78
            veh["dynamic_trust"] = 0.78
            veh["message_consistency"] = 1.0
            veh["comm_reliability"] = 1.0
            veh["behavioural_consistency"] = 1.0
            veh["rec_credibility"] = 1.0
            veh["rec_deviation"] = 0.0

        if "rec_credibility" not in veh.columns:
            veh["rec_credibility"] = 1.0
        if "rec_deviation" not in veh.columns:
            veh["rec_deviation"] = 0.0

        if not msgs.empty:
            msgs["t_sec"] = msgs["timestamp"].round(0).astype(int)
            tx_counts = msgs[msgs["direction"] == "TX"].groupby(["t_sec", "sender_id"]).size().rename("message_frequency")
            veh = veh.merge(tx_counts, left_on=["t_sec", "vehicle_id"], right_index=True, how="left")
            veh["message_frequency"] = veh["message_frequency"].fillna(0.0)
        else:
            veh["message_frequency"] = 0.0

        if not ev.empty:
            ev["t_sec"] = ev["timestamp"].round(0).astype(int)
            rej = ev[ev["state"] == "REJECTED"].groupby("reporter_id")["t_sec"].min().to_dict()
            veh["event_report_consistency"] = veh.apply(
                lambda r: 0.2 if (rej.get(str(r["vehicle_id"])) is not None and r["t_sec"] >= rej[str(r["vehicle_id"])]) else 1.0,
                axis=1,
            )
        else:
            veh["event_report_consistency"] = 1.0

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

        for col, default in [
            ("direct_trust", 0.78),
            ("indirect_trust", 0.78),
            ("dynamic_trust", 0.78),
            ("message_consistency", 1.0),
            ("comm_reliability", 1.0),
            ("rec_credibility", 1.0),
            ("rec_deviation", 0.0),
        ]:
            veh[col] = veh[col].fillna(default)

        veh["is_malicious"] = veh["is_malicious_active"].astype(int)
        frames.append(veh)

    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def _metrics_with_ci(
    y_true: np.ndarray, y_pred: np.ndarray, y_score: np.ndarray, df_eval: pd.DataFrame, pred_col: str, seed: int = 42
) -> Dict[str, object]:
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = [int(x) for x in cm.ravel()]
    fpr = fp / max(1, fp + tn)
    roc = float(roc_auc_score(y_true, y_score)) if len(np.unique(y_true)) > 1 else float("nan")
    pr = float(average_precision_score(y_true, y_score)) if len(np.unique(y_true)) > 1 else float("nan")

    # Detection latency
    latencies = []
    tmp = df_eval.copy()
    tmp["_pred"] = y_pred
    mal = tmp[tmp["is_malicious"] == 1]
    for (_, _), grp in mal.groupby(["run_id", "vehicle_id"]):
        t0 = float(grp["timestamp"].min())
        det = grp[grp["_pred"] == 1]
        if not det.empty:
            latencies.append(float(det["timestamp"].min()) - t0)
    lat = round(float(np.mean(latencies)), 3) if latencies else float("nan")

    # 95% Vehicle-Cluster Bootstrap CI for F1 (resampling test vehicles)
    rng = np.random.default_rng(seed)
    test_vehs = df_eval["vehicle_id"].unique()
    boot_f1 = []
    if len(test_vehs) >= 4:
        veh_indices = {v: np.where(df_eval["vehicle_id"].to_numpy() == v)[0] for v in test_vehs}
        for _ in range(300):
            sampled = rng.choice(test_vehs, size=len(test_vehs), replace=True)
            idx = np.concatenate([veh_indices[v] for v in sampled])
            yt_b = y_true[idx]
            yp_b = y_pred[idx]
            if yt_b.sum() > 0:
                boot_f1.append(f1_score(yt_b, yp_b, zero_division=0))
    f1_lo = round(float(np.percentile(boot_f1, 2.5)), 4) if boot_f1 else float("nan")
    f1_hi = round(float(np.percentile(boot_f1, 97.5)), 4) if boot_f1 else float("nan")

    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "f1_ci95_low": f1_lo,
        "f1_ci95_high": f1_hi,
        "false_positive_rate": round(float(fpr), 4),
        "roc_auc": round(roc, 4) if not np.isnan(roc) else None,
        "pr_auc": round(pr, 4) if not np.isnan(pr) else None,
        "detection_latency_s": lat,
        "confusion_matrix": [[tn, fp], [fn, tp]],
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
    }


def _tune_threshold_on_val(y_val: np.ndarray, score_val: np.ndarray, max_fpr: float = 0.015) -> Tuple[float, float]:
    """Select threshold maximizing Validation F1 subject to Validation FPR <= max_fpr."""
    best_tau = 0.50
    best_f1 = -1.0
    for tau in np.linspace(0.05, 0.95, 91):
        yp = (score_val >= tau).astype(int)
        cm = confusion_matrix(y_val, yp, labels=[0, 1])
        tn, fp, _, _ = cm.ravel()
        fpr = fp / max(1, fp + tn)
        if fpr <= max_fpr:
            f1 = f1_score(y_val, yp, zero_division=0)
            if f1 > best_f1:
                best_f1 = f1
                best_tau = float(tau)
    if best_f1 < 0:
        # Fallback if no threshold satisfies strict FPR
        for tau in np.linspace(0.10, 0.95, 86):
            f1 = f1_score(y_val, (score_val >= tau).astype(int), zero_division=0)
            if f1 > best_f1:
                best_f1 = f1
                best_tau = float(tau)
    return round(best_tau, 4), round(best_f1, 4)


def _split_train_val_test_by_vehicle(df: pd.DataFrame, seed: int = 42) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Create strict 3-way vehicle-wise split (60% train / 20% val / 20% test) with ZERO vehicle overlap,
    checking that all 6 attack categories appear in the held-out test split when present in dataset.
    """
    all_attacks = set(df[df["is_malicious"] == 1]["attack_type"].dropna().unique())
    for attempt in range(50):
        rs = seed + attempt
        gss1 = GroupShuffleSplit(n_splits=1, test_size=0.40, random_state=rs)
        tr_idx, tmp_idx = next(gss1.split(df, df["is_malicious"], groups=df["vehicle_id"]))
        tmp_df = df.iloc[tmp_idx]
        gss2 = GroupShuffleSplit(n_splits=1, test_size=0.50, random_state=rs + 100)
        val_rel, test_rel = next(gss2.split(tmp_df, tmp_df["is_malicious"], groups=tmp_df["vehicle_id"]))
        train_df = df.iloc[tr_idx].copy()
        val_df = tmp_df.iloc[val_rel].copy()
        test_df = tmp_df.iloc[test_rel].copy()
        test_atks = set(test_df[test_df["is_malicious"] == 1]["attack_type"].dropna().unique())
        val_atks = set(val_df[val_df["is_malicious"] == 1]["attack_type"].dropna().unique())
        if all_attacks.issubset(test_atks) and len(val_atks) >= 4:
            v_tr = set(train_df["vehicle_id"].unique())
            v_va = set(val_df["vehicle_id"].unique())
            v_te = set(test_df["vehicle_id"].unique())
            assert not (v_tr & v_va) and not (v_tr & v_te) and not (v_va & v_te)
            return train_df, val_df, test_df
    raise RuntimeError("Could not find a 3-way vehicle split covering all attack categories in test.")


def run_improved_ml_benchmark(
    df: pd.DataFrame,
    models_dir: Path,
    results_dir: Path,
    random_state: int = 42,
) -> Dict[str, object]:
    """Train, calibrate on Train, tune thresholds ONLY on Val, and evaluate strictly on held-out Test."""
    assert set(ML_V2_FEATURE_COLUMNS).isdisjoint(FORBIDDEN_LEAKAGE_COLUMNS)
    models_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)

    train_df, val_df, test_df = _split_train_val_test_by_vehicle(df, seed=random_state)

    X_tr = train_df[ML_V2_FEATURE_COLUMNS].astype(float)
    y_tr = train_df["is_malicious"].astype(int).to_numpy()
    X_va = val_df[ML_V2_FEATURE_COLUMNS].astype(float)
    y_va = val_df["is_malicious"].astype(int).to_numpy()
    X_te = test_df[ML_V2_FEATURE_COLUMNS].astype(float)
    y_te = test_df["is_malicious"].astype(int).to_numpy()

    # Models
    rf_base = RandomForestClassifier(n_estimators=150, max_depth=12, min_samples_leaf=4, random_state=random_state)
    rf_base.fit(X_tr, y_tr)

    rf_bal = RandomForestClassifier(n_estimators=150, max_depth=10, class_weight="balanced", random_state=random_state)
    rf_bal.fit(X_tr, y_tr)

    lr_base = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, random_state=random_state)),
    ])
    lr_base.fit(X_tr, y_tr)

    lr_only = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, random_state=random_state)),
    ])
    lr_only.fit(train_df[ML_V2_ONLY_COLUMNS].astype(float), y_tr)

    # Calibrate on Train (3-fold CV inside Train ONLY!)
    rf_cal = CalibratedClassifierCV(
        RandomForestClassifier(n_estimators=150, max_depth=12, min_samples_leaf=4, random_state=random_state),
        method="isotonic",
        cv=3,
    )
    rf_cal.fit(X_tr, y_tr)

    lr_cal = CalibratedClassifierCV(
        Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=1000, random_state=random_state))]),
        method="sigmoid",
        cv=3,
    )
    lr_cal.fit(X_tr, y_tr)

    # Validation predictions for tuning (NEVER test!)
    trust_def_va = (1.0 - val_df["dynamic_trust"].astype(float).to_numpy())
    trust_def_te = (1.0 - test_df["dynamic_trust"].astype(float).to_numpy())

    p_rf_cal_va = rf_cal.predict_proba(X_va)[:, 1]
    p_rf_cal_te = rf_cal.predict_proba(X_te)[:, 1]

    p_lr_cal_va = lr_cal.predict_proba(X_va)[:, 1]
    p_lr_cal_te = lr_cal.predict_proba(X_te)[:, 1]

    # Tune D: Calibrated RF + Trust fusion on Validation
    best_d = {"w_ml": 0.7, "tau": 0.5, "val_f1": -1.0}
    for w_ml in [0.5, 0.7, 0.85, 0.95]:
        s_va = w_ml * p_rf_cal_va + (1.0 - w_ml) * trust_def_va
        tau, vf1 = _tune_threshold_on_val(y_va, s_va, max_fpr=0.015)
        if vf1 > best_d["val_f1"]:
            best_d = {"w_ml": w_ml, "tau": tau, "val_f1": vf1}

    # Tune E: Calibrated LR + Trust fusion on Validation
    best_e = {"w_ml": 0.7, "tau": 0.5, "val_f1": -1.0}
    for w_ml in [0.5, 0.7, 0.85, 0.95]:
        s_va = w_ml * p_lr_cal_va + (1.0 - w_ml) * trust_def_va
        tau, vf1 = _tune_threshold_on_val(y_va, s_va, max_fpr=0.015)
        if vf1 > best_e["val_f1"]:
            best_e = {"w_ml": w_ml, "tau": tau, "val_f1": vf1}

    # Tune F: Validation-tuned blend of Calibrated RF + Calibrated LR + Trust Deficit + RecCred Deficit
    rec_def_va = 1.0 - val_df["rec_credibility"].astype(float).to_numpy()
    rec_def_te = 1.0 - test_df["rec_credibility"].astype(float).to_numpy()
    best_f = {"w_rf": 0.5, "w_lr": 0.3, "w_tr": 0.1, "w_rc": 0.1, "tau": 0.5, "val_f1": -1.0}
    for w_rf in [0.4, 0.55, 0.7]:
        for w_lr in [0.15, 0.3]:
            for w_tr in [0.05, 0.15]:
                w_rc = round(max(0.0, 1.0 - w_rf - w_lr - w_tr), 3)
                s_va = w_rf * p_rf_cal_va + w_lr * p_lr_cal_va + w_tr * trust_def_va + w_rc * rec_def_va
                tau, vf1 = _tune_threshold_on_val(y_va, s_va, max_fpr=0.015)
                if vf1 > best_f["val_f1"]:
                    best_f = {"w_rf": w_rf, "w_lr": w_lr, "w_tr": w_tr, "w_rc": w_rc, "tau": tau, "val_f1": vf1}

    # Trust-only threshold tuned on Validation
    tau_trust_va, _ = _tune_threshold_on_val(y_va, trust_def_va, max_fpr=0.015)

    # Evaluate all methods strictly on held-out Test
    methods = {}

    # A. Trust-Only Baseline
    m_a_pred = (trust_def_te >= tau_trust_va).astype(int)
    methods["A_Trust_Only"] = _metrics_with_ci(y_te, m_a_pred, trust_def_te, test_df, "A_Trust_Only", random_state)

    # B. Logistic Regression-Only (No trust columns)
    p_lr_only_te = lr_only.predict_proba(test_df[ML_V2_ONLY_COLUMNS].astype(float))[:, 1]
    m_b_pred = lr_only.predict(test_df[ML_V2_ONLY_COLUMNS].astype(float))
    methods["B_LR_ML_Only"] = _metrics_with_ci(y_te, m_b_pred, p_lr_only_te, test_df, "B_LR_ML_Only", random_state)

    # B2. Logistic Regression (Full Features)
    p_lr_full_te = lr_base.predict_proba(X_te)[:, 1]
    m_b2_pred = lr_base.predict(X_te)
    methods["B2_Logistic_Regression_Full"] = _metrics_with_ci(y_te, m_b2_pred, p_lr_full_te, test_df, "B2_LR_Full", random_state)

    # C. Random Forest-Only Baseline (standard unweighted RF)
    p_rf_base_te = rf_base.predict_proba(X_te)[:, 1]
    m_c_pred = rf_base.predict(X_te)
    methods["C_Random_Forest_Base"] = _metrics_with_ci(y_te, m_c_pred, p_rf_base_te, test_df, "C_RF_Base", random_state)

    # C_Orig. Original Uncalibrated OR Fusion (Trust < 0.62 OR Balanced_RF >= 0.50)
    p_rf_bal_te = rf_bal.predict_proba(X_te)[:, 1]
    m_orig_pred = np.where((test_df["dynamic_trust"].astype(float).to_numpy() < 0.62) | (p_rf_bal_te >= 0.50), 1, 0)
    s_orig = np.maximum((test_df["dynamic_trust"].astype(float).to_numpy() < 0.62).astype(float), p_rf_bal_te)
    methods["Original_OR_Fusion"] = _metrics_with_ci(y_te, m_orig_pred, s_orig, test_df, "Original_OR", random_state)

    # D. Calibrated RF + Trust Fusion
    s_d_te = best_d["w_ml"] * p_rf_cal_te + (1.0 - best_d["w_ml"]) * trust_def_te
    m_d_pred = (s_d_te >= best_d["tau"]).astype(int)
    methods["D_Calibrated_RF_Trust_Fusion"] = _metrics_with_ci(y_te, m_d_pred, s_d_te, test_df, "D_CalRF_Trust", random_state)

    # E. Calibrated LR + Trust Fusion
    s_e_te = best_e["w_ml"] * p_lr_cal_te + (1.0 - best_e["w_ml"]) * trust_def_te
    m_e_pred = (s_e_te >= best_e["tau"]).astype(int)
    methods["E_Calibrated_LR_Trust_Fusion"] = _metrics_with_ci(y_te, m_e_pred, s_e_te, test_df, "E_CalLR_Trust", random_state)

    # F. Validation-Tuned Hybrid Fusion
    s_f_te = (
        best_f["w_rf"] * p_rf_cal_te
        + best_f["w_lr"] * p_lr_cal_te
        + best_f["w_tr"] * trust_def_te
        + best_f["w_rc"] * rec_def_te
    )
    m_f_pred = (s_f_te >= best_f["tau"]).astype(int)
    methods["F_Validation_Tuned_Fusion"] = _metrics_with_ci(y_te, m_f_pred, s_f_te, test_df, "F_ValTuned", random_state)

    # Attack-wise detection breakdown on held-out Test
    test_eval = test_df.copy()
    test_eval["pred_A_Trust"] = m_a_pred
    test_eval["pred_B_LR_Only"] = m_b_pred
    test_eval["pred_C_RF_Base"] = m_c_pred
    test_eval["pred_Orig_OR"] = m_orig_pred
    test_eval["pred_D_CalRF_Trust"] = m_d_pred
    test_eval["pred_E_CalLR_Trust"] = m_e_pred
    test_eval["pred_F_ValTuned"] = m_f_pred

    atk_rows = []
    for atk_type in sorted(test_eval[test_eval["is_malicious"] == 1]["attack_type"].dropna().unique()):
        sub = test_eval[(test_eval["is_malicious"] == 0) | (test_eval["attack_type"] == atk_type)]
        yt_a = (sub["attack_type"] == atk_type).astype(int).to_numpy()
        n_pos = int(yt_a.sum())
        for label, col in [
            ("A_Trust_Only", "pred_A_Trust"),
            ("B_LR_ML_Only", "pred_B_LR_Only"),
            ("C_Random_Forest_Base", "pred_C_RF_Base"),
            ("Original_OR_Fusion", "pred_Orig_OR"),
            ("D_Calibrated_RF_Trust_Fusion", "pred_D_CalRF_Trust"),
            ("E_Calibrated_LR_Trust_Fusion", "pred_E_CalLR_Trust"),
            ("F_Validation_Tuned_Fusion", "pred_F_ValTuned"),
        ]:
            yp_a = sub[col].to_numpy()
            tp_a = int(((yt_a == 1) & (yp_a == 1)).sum())
            rec_a = tp_a / max(1, n_pos)
            atk_rows.append({
                "attack_type": atk_type,
                "method": label,
                "test_attack_samples": n_pos,
                "detected_tp": tp_a,
                "recall": round(float(rec_a), 4),
            })

    atk_df = pd.DataFrame(atk_rows)
    atk_df.to_csv(results_dir / "ATTACK_WISE_DETECTION.csv", index=False)

    # Save improved comparison table CSV
    comp_rows = []
    for m_name, vals in methods.items():
        comp_rows.append({
            "method": m_name,
            "accuracy": vals["accuracy"],
            "precision": vals["precision"],
            "recall": vals["recall"],
            "f1_score": vals["f1_score"],
            "f1_ci95_low": vals["f1_ci95_low"],
            "f1_ci95_high": vals["f1_ci95_high"],
            "false_positive_rate": vals["false_positive_rate"],
            "roc_auc": vals["roc_auc"],
            "pr_auc": vals["pr_auc"],
            "detection_latency_s": vals["detection_latency_s"],
            "tn": vals["tn"],
            "fp": vals["fp"],
            "fn": vals["fn"],
            "tp": vals["tp"],
        })
    comp_df = pd.DataFrame(comp_rows)
    comp_df.to_csv(results_dir / "IMPROVED_ML_COMPARISON.csv", index=False)

    # Multi-seed breakdown using the fixed trained models (per unseen route seed!)
    seed_rows = []
    for seed_val in sorted(test_eval["route_seed"].unique()):
        sub_s = test_eval[test_eval["route_seed"] == seed_val]
        yt_s = sub_s["is_malicious"].astype(int).to_numpy()
        if len(yt_s) == 0 or yt_s.sum() == 0:
            continue
        for m_name, col, score_vec in [
            ("A_Trust_Only", "pred_A_Trust", 1.0 - sub_s["dynamic_trust"].astype(float).to_numpy()),
            ("Original_OR_Fusion", "pred_Orig_OR", np.maximum((sub_s["dynamic_trust"].astype(float).to_numpy() < 0.62).astype(float), rf_bal.predict_proba(sub_s[ML_V2_FEATURE_COLUMNS].astype(float))[:, 1])),
            ("D_Calibrated_RF_Trust_Fusion", "pred_D_CalRF_Trust", best_d["w_ml"] * rf_cal.predict_proba(sub_s[ML_V2_FEATURE_COLUMNS].astype(float))[:, 1] + (1.0 - best_d["w_ml"]) * (1.0 - sub_s["dynamic_trust"].astype(float).to_numpy())),
            ("E_Calibrated_LR_Trust_Fusion", "pred_E_CalLR_Trust", best_e["w_ml"] * lr_cal.predict_proba(sub_s[ML_V2_FEATURE_COLUMNS].astype(float))[:, 1] + (1.0 - best_e["w_ml"]) * (1.0 - sub_s["dynamic_trust"].astype(float).to_numpy())),
            ("F_Validation_Tuned_Fusion", "pred_F_ValTuned", best_f["w_rf"] * rf_cal.predict_proba(sub_s[ML_V2_FEATURE_COLUMNS].astype(float))[:, 1] + best_f["w_lr"] * lr_cal.predict_proba(sub_s[ML_V2_FEATURE_COLUMNS].astype(float))[:, 1] + best_f["w_tr"] * (1.0 - sub_s["dynamic_trust"].astype(float).to_numpy()) + best_f["w_rc"] * (1.0 - sub_s["rec_credibility"].astype(float).to_numpy())),
        ]:
            yp_s = sub_s[col].to_numpy()
            cm_s = confusion_matrix(yt_s, yp_s, labels=[0, 1])
            tn_s, fp_s, fn_s, tp_s = [int(x) for x in cm_s.ravel()]
            seed_rows.append({
                "route_seed": int(seed_val),
                "method": m_name,
                "test_rows": int(len(sub_s)),
                "malicious_rows": int(yt_s.sum()),
                "precision": round(float(precision_score(yt_s, yp_s, zero_division=0)), 4),
                "recall": round(float(recall_score(yt_s, yp_s, zero_division=0)), 4),
                "f1_score": round(float(f1_score(yt_s, yp_s, zero_division=0)), 4),
                "fpr": round(float(fp_s / max(1, fp_s + tn_s)), 4),
                "roc_auc": round(float(roc_auc_score(yt_s, score_vec)), 4),
                "pr_auc": round(float(average_precision_score(yt_s, score_vec)), 4),
            })

    seed_df = pd.DataFrame(seed_rows)
    seed_df.to_csv(results_dir / "MULTI_SEED_RESULTS.csv", index=False)

    joblib.dump(rf_cal, models_dir / "rf_calibrated_v2.joblib")
    joblib.dump(lr_cal, models_dir / "lr_calibrated_v2.joblib")

    out_json = {
        "split_info": {
            "train_rows": int(len(train_df)),
            "val_rows": int(len(val_df)),
            "test_rows": int(len(test_df)),
            "train_vehicles": int(train_df["vehicle_id"].nunique()),
            "val_vehicles": int(val_df["vehicle_id"].nunique()),
            "test_vehicles": int(test_df["vehicle_id"].nunique()),
            "vehicle_overlap": 0,
            "train_malicious": int(y_tr.sum()),
            "val_malicious": int(y_va.sum()),
            "test_malicious": int(y_te.sum()),
        },
        "hyperparameters_and_fusion": {
            "validation_criterion": "Maximize Validation F1 subject to Validation FPR <= 0.015",
            "A_Trust_Only": {"tau_trust_deficit": tau_trust_va},
            "D_Calibrated_RF_Trust": best_d,
            "E_Calibrated_LR_Trust": best_e,
            "F_Validation_Tuned_Fusion": best_f,
        },
        "methods": methods,
        "feature_importance_rf_v2": {
            c: round(float(imp), 4)
            for c, imp in sorted(zip(ML_V2_FEATURE_COLUMNS, rf_base.feature_importances_), key=lambda x: -x[1])
        },
    }
    with open(results_dir / "improved_ml_comparison.json", "w", encoding="utf-8") as f:
        json.dump(out_json, f, indent=2)

    test_eval.to_csv(results_dir / "improved_ml_test_predictions.csv", index=False)
    return out_json
