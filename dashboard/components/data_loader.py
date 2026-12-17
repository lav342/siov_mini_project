"""Cached data loaders with pre-retrieval trust authorization for dashboard."""

from __future__ import annotations

import io
import json
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
import streamlit as st
import sumolib

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.data_collection.pipeline import sumo_xy_series_to_latlon
from src.trust.engine import TrustAccessContext, TrustDataAccessService


PROCESSED_ROOT = ROOT / "data" / "processed"
RESULTS_ROOT = ROOT / "results"
NET_PATH = ROOT / "simulation" / "scenarios" / "erlangen" / "erlangen.net.xml"
_TRUST_SERVICE = TrustDataAccessService(PROCESSED_ROOT)


@st.cache_data(show_spinner=False)
def list_available_runs() -> List[str]:
    if not PROCESSED_ROOT.exists():
        return []
    return [p.name for p in sorted(PROCESSED_ROOT.iterdir()) if p.is_dir() and (p / "vehicles.csv").exists()]


@st.cache_data(show_spinner=False)
def load_erlangen_road_segments() -> Tuple[List[float], List[float]]:
    """Extract road polyline coordinates in WGS84 (lat, lon) from actual erlangen.net.xml."""
    if not NET_PATH.exists():
        return [], []
    net = sumolib.net.readNet(str(NET_PATH))
    xs, ys = [], []
    for edge in net.getEdges():
        if edge.isSpecial():
            continue
        shape = edge.getShape()
        if len(shape) < 2:
            continue
        for x, y in shape:
            xs.append(x)
            ys.append(y)
        xs.append(None)
        ys.append(None)

    valid_idx = [i for i, v in enumerate(xs) if v is not None]
    s_x = pd.Series([xs[i] for i in valid_idx], dtype=float)
    s_y = pd.Series([ys[i] for i in valid_idx], dtype=float)
    lats, lons = sumo_xy_series_to_latlon(s_x, s_y)

    out_lats = [None] * len(xs)
    out_lons = [None] * len(ys)
    for k, orig_i in enumerate(valid_idx):
        out_lats[orig_i] = float(lats.iloc[k])
        out_lons[orig_i] = float(lons.iloc[k])
    return out_lats, out_lons


@st.cache_data(show_spinner=False)
def load_authorized_trust_for_viewer(
    run_id: str, viewer_role: str, viewer_cluster: str, viewer_vehicle: str = ""
) -> pd.DataFrame:
    """Enforce authorization BEFORE returning trust rows to the dashboard."""
    ctx = TrustAccessContext(viewer_role, viewer_cluster, viewer_vehicle)
    return _TRUST_SERVICE.query_authorized_trust(run_id, ctx)


@st.cache_data(show_spinner=False)
def load_authorized_trust_summary(
    run_id: str, viewer_role: str, viewer_cluster: str, viewer_vehicle: str = ""
) -> Dict[str, object]:
    """Retrieve aggregate trust metrics without exposing private individual scores."""
    ctx = TrustAccessContext(viewer_role, viewer_cluster, viewer_vehicle)
    return _TRUST_SERVICE.query_authorized_aggregate_metrics(run_id, ctx)


@st.cache_data(show_spinner=False)
def load_authorized_snapshot_trust(
    run_id: str, sim_time: float, viewer_role: str, viewer_cluster: str, viewer_vehicle: str = ""
) -> pd.DataFrame:
    """Retrieve latest trust up to sim_time ONLY for authorized vehicles."""
    ctx = TrustAccessContext(viewer_role, viewer_cluster, viewer_vehicle)
    return _TRUST_SERVICE.query_authorized_vehicle_trust_map(run_id, sim_time, ctx)


@st.cache_data(show_spinner=False)
def load_run_bundle(run_id: str) -> Dict[str, object]:
    """Load non-trust simulation bundle (private trust records are NOT loaded here)."""
    pdir = PROCESSED_ROOT / run_id
    rdir = RESULTS_ROOT / "runs" / run_id

    def safe_csv(name: str, dtype=None) -> pd.DataFrame:
        p = pdir / name
        if p.exists():
            return pd.read_csv(p, dtype=dtype, low_memory=False)
        return pd.DataFrame()

    with open(pdir / "run_metadata.json", "r", encoding="utf-8") as f:
        meta = json.load(f)

    vehicles = safe_csv("vehicles.csv", dtype={"vehicle_id": str, "cluster_head_id": str, "cluster_id": str})
    messages = safe_csv("messages.csv", dtype={"sender_id": str, "receiver_id": str, "cluster_id": str})
    clusters = safe_csv("clusters.csv", dtype={"cluster_head_id": str, "cluster_id": str})
    elections = safe_csv("elections.csv", dtype={"old_ch_id": str, "new_ch_id": str, "cluster_id": str})
    events = safe_csv("events.csv", dtype={"reporter_id": str, "cluster_id": str})
    attacks = safe_csv("attacks.csv", dtype={"attacker_id": str})
    audit = safe_csv("audit_log.csv", dtype=str)
    if not audit.empty:
        audit = audit.fillna("")
    sumo_summary = safe_csv("sumo_summary.csv")

    omnet_log = ""
    if (rdir / "omnetpp.log").exists():
        omnet_log = (rdir / "omnetpp.log").read_text(encoding="utf-8", errors="ignore")

    return {
        "run_id": run_id,
        "meta": meta,
        "vehicles": vehicles,
        "messages": messages,
        "clusters": clusters,
        "elections": elections,
        "events": events,
        "attacks": attacks,
        "audit": audit,
        "sumo_summary": sumo_summary,
        "omnet_log": omnet_log,
    }


@st.cache_data(show_spinner=False)
def load_ml_and_summary() -> Dict[str, object]:
    ml_metrics = {}
    if (RESULTS_ROOT / "ml_metrics.json").exists():
        with open(RESULTS_ROOT / "ml_metrics.json", "r", encoding="utf-8") as f:
            ml_metrics = json.load(f)
    improved_ml = {}
    if (RESULTS_ROOT / "improved_ml_comparison.json").exists():
        with open(RESULTS_ROOT / "improved_ml_comparison.json", "r", encoding="utf-8") as f:
            improved_ml = json.load(f)
    exp_summary = pd.DataFrame()
    if (RESULTS_ROOT / "experiment_summary.csv").exists():
        exp_summary = pd.read_csv(RESULTS_ROOT / "experiment_summary.csv")
    preds = pd.DataFrame()
    if (RESULTS_ROOT / "ml_test_predictions.csv").exists():
        preds = pd.read_csv(RESULTS_ROOT / "ml_test_predictions.csv", dtype={"vehicle_id": str}, low_memory=False)
    return {"ml_metrics": ml_metrics, "improved_ml": improved_ml, "exp_summary": exp_summary, "predictions": preds}


# ==============================================================================
# LIVE SIMULATION READERS (UNCACHED, PARTIAL-WRITE SAFE, PRIVACY-ENFORCED)
# ==============================================================================
def list_live_runs() -> List[str]:
    """List raw simulation run directories under results/runs/ ordered by most recently updated."""
    runs_root = RESULTS_ROOT / "runs"
    if not runs_root.exists():
        return []
    candidates = [
        p for p in runs_root.iterdir()
        if p.is_dir() and (p / "mobility_telemetry.csv").exists()
    ]
    candidates.sort(key=lambda p: (p / "mobility_telemetry.csv").stat().st_mtime, reverse=True)
    return [p.name for p in candidates]


def safe_read_live_csv(
    path: Path,
    dtype: Optional[Dict[str, object]] = None,
    tail_bytes: Optional[int] = None,
) -> pd.DataFrame:
    """
    Safely read a CSV that may be actively written by opp_run:
    - Trims an incomplete trailing line lacking '\\n' so partial flushes never raise ParserError.
    - Optionally reads header + last tail_bytes for large streaming logs like messages.csv.
    """
    if not path.exists():
        return pd.DataFrame()
    try:
        size = path.stat().st_size
        if size == 0:
            return pd.DataFrame()
        with open(path, "rb") as f:
            if tail_bytes is not None and size > tail_bytes:
                header_line = f.readline()
                f.seek(max(len(header_line), size - tail_bytes))
                # Discard partial line at seek offset
                _ = f.readline()
                body = f.read()
                raw = header_line + body
            else:
                raw = f.read()
    except OSError:
        return pd.DataFrame()

    # Drop incomplete trailing line if file does not end with newline
    last_nl = raw.rfind(b"\n")
    if last_nl == -1:
        return pd.DataFrame()
    raw = raw[: last_nl + 1]
    text = raw.decode("utf-8", errors="ignore")
    if not text.strip():
        return pd.DataFrame()
    try:
        return pd.read_csv(io.StringIO(text), dtype=dtype, on_bad_lines="skip", low_memory=False)
    except Exception:
        return pd.DataFrame()


def get_live_run_status(run_dir: Path, latest_sim_time: float) -> Dict[str, object]:
    """Determine RUNNING vs STOPPED status cleanly from live_status.json, omnetpp.log, and mtime."""
    status_path = run_dir / "live_status.json"
    telem_path = run_dir / "mobility_telemetry.csv"
    log_path = run_dir / "omnetpp.log"

    now = time.time()
    telem_age_s = (now - telem_path.stat().st_mtime) if telem_path.exists() else 9999.0

    status = "STOPPED"
    sim_time = latest_sim_time
    if status_path.exists():
        try:
            data = json.loads(status_path.read_text(encoding="utf-8", errors="ignore"))
            sim_time = max(sim_time, float(data.get("sim_time", 0.0)))
            raw_st = str(data.get("status", "STOPPED")).upper()
            if raw_st == "RUNNING" and telem_age_s <= 15.0:
                status = "RUNNING"
            elif raw_st == "RUNNING" and telem_age_s > 15.0:
                status = "STALLED / STOPPED"
            else:
                status = "STOPPED"
        except Exception:
            pass
    else:
        # Legacy runs (exp01-exp25) without live_status.json
        if telem_age_s <= 10.0 and not (log_path.exists() and "End." in log_path.read_text(encoding="utf-8", errors="ignore")[-400:]):
            status = "RUNNING"
        else:
            status = "STOPPED"

    return {
        "status": status,
        "sim_time": round(float(sim_time), 2),
        "last_update_age_s": round(float(telem_age_s), 1),
    }


def _load_live_rf_model():
    p = ROOT / "models" / "rf_calibrated_v2.joblib"
    if p.exists():
        try:
            return joblib.load(p)
        except Exception:
            return None
    return None


def load_live_snapshot_bundle(
    run_id: str,
    viewer_role: str = "Cluster Head",
    viewer_cluster: str = "",
    viewer_vehicle: str = "",
) -> Dict[str, object]:
    """
    Uncached live loader for an active or completed run in results/runs/<run_id>/.
    Enforces pre-retrieval trust privacy BEFORE returning trust records.
    """
    rdir = RESULTS_ROOT / "runs" / run_id
    telem = safe_read_live_csv(
        rdir / "mobility_telemetry.csv",
        dtype={"vehicle_id": str, "cluster_head_id": str, "cluster_id": str},
    )
    clusters = safe_read_live_csv(
        rdir / "clusters.csv",
        dtype={"cluster_head_id": str, "cluster_id": str},
    )
    trust_raw = safe_read_live_csv(
        rdir / "trust_decisions.csv",
        dtype={"vehicle_id": str, "ch_id": str, "cluster_id": str},
    )
    events = safe_read_live_csv(
        rdir / "events.csv",
        dtype={"reporter_id": str, "cluster_id": str},
    )
    attacks = safe_read_live_csv(
        rdir / "attacks.csv",
        dtype={"attacker_id": str},
    )
    # Read tail of messages.csv (250 KB) for fast responsive live refresh
    messages_recent = safe_read_live_csv(
        rdir / "messages.csv",
        dtype={"sender_id": str, "receiver_id": str, "cluster_id": str},
        tail_bytes=262144,
    )

    latest_t = float(telem["timestamp"].max()) if not telem.empty else 0.0
    run_status = get_live_run_status(rdir, latest_t)

    # Project live SUMO coordinates to WGS84 (lat, lon)
    latest_vehicles = pd.DataFrame()
    if not telem.empty:
        # Latest record per vehicle within recent 2.5s window (active fleet)
        telem_sorted = telem.sort_values("timestamp")
        latest_all = telem_sorted.groupby("vehicle_id", as_index=False).last()
        latest_vehicles = latest_all[latest_all["timestamp"] >= max(0.0, latest_t - 2.5)].copy()
        if not latest_vehicles.empty:
            latest_vehicles["lat"], latest_vehicles["lon"] = sumo_xy_series_to_latlon(
                latest_vehicles["sumo_x"], latest_vehicles["sumo_y"]
            )

    if not events.empty:
        events["lat"], events["lon"] = sumo_xy_series_to_latlon(events["sumo_x"], events["sumo_y"])

    # Pre-retrieval trust privacy enforcement
    trust_authorized = pd.DataFrame()
    trust_agg: Dict[str, object] = {"authorized_scope": viewer_role, "record_count": 0}
    if not trust_raw.empty:
        if viewer_role == "Cluster Head":
            mask = trust_raw["cluster_id"].astype(str) == str(viewer_cluster)
            trust_authorized = trust_raw.loc[mask].copy()
            agg_df = trust_authorized
        elif viewer_role == "Cluster Member":
            mask = (trust_raw["cluster_id"].astype(str) == str(viewer_cluster)) & (
                trust_raw["vehicle_id"].astype(str) == str(viewer_vehicle)
            )
            trust_authorized = trust_raw.loc[mask].copy()
            agg_df = trust_authorized
        else:
            # Outside Observer gets 0 individual trust rows; only aggregate stats
            trust_authorized = pd.DataFrame(columns=trust_raw.columns)
            agg_df = trust_raw

        if not agg_df.empty:
            trust_agg = {
                "authorized_scope": viewer_role,
                "record_count": int(len(agg_df)),
                "mean_temporal_trust": round(float(agg_df["temporal_trust"].mean()), 4),
                "min_temporal_trust": round(float(agg_df["temporal_trust"].min()), 4),
            }

    # Attach ONLY authorized latest trust scores onto latest_vehicles
    if not latest_vehicles.empty:
        if not trust_authorized.empty:
            tr_latest = trust_authorized.sort_values("timestamp").groupby("vehicle_id", as_index=False).last()
            keep_cols = [
                c for c in ["vehicle_id", "temporal_trust", "direct_trust", "indirect_trust", "trust_category", "rec_credibility", "rec_deviation"]
                if c in tr_latest.columns
            ]
            latest_vehicles = latest_vehicles.merge(tr_latest[keep_cols], on="vehicle_id", how="left")
        else:
            latest_vehicles["temporal_trust"] = np.nan
            latest_vehicles["trust_category"] = "Redacted (Private)"
        latest_vehicles["trust_category"] = latest_vehicles["trust_category"].fillna("Redacted (Private)")

    # Live ML + Trust alert detection on latest active vehicles (inference only, no retraining)
    live_alerts = pd.DataFrame()
    if not latest_vehicles.empty:
        rf_model = _load_live_rf_model()
        feat_df = latest_vehicles.copy()
        # Use raw CH trust internals only inside backend inference (never returned to unauthorized UI!)
        if not trust_raw.empty:
            tr_all_latest = trust_raw.sort_values("timestamp").groupby("vehicle_id", as_index=False).last()
            for col, default in [
                ("direct_trust", 0.78), ("indirect_trust", 0.78), ("temporal_trust", 0.78),
                ("message_consistency", 1.0), ("comm_reliability", 1.0), ("rec_credibility", 1.0), ("rec_deviation", 0.0),
            ]:
                if col in tr_all_latest.columns:
                    mp = tr_all_latest.set_index("vehicle_id")[col].to_dict()
                    feat_df[f"_inf_{col}"] = feat_df["vehicle_id"].map(mp).fillna(default)
                else:
                    feat_df[f"_inf_{col}"] = default
        else:
            for col, default in [
                ("direct_trust", 0.78), ("indirect_trust", 0.78), ("temporal_trust", 0.78),
                ("message_consistency", 1.0), ("comm_reliability", 1.0), ("rec_credibility", 1.0), ("rec_deviation", 0.0),
            ]:
                feat_df[f"_inf_{col}"] = default

        feat_df["actual_speed"] = feat_df["speed_actual"].astype(float)
        feat_df["reported_speed"] = feat_df["speed_reported"].astype(float)
        feat_df["speed_deviation"] = (feat_df["reported_speed"] - feat_df["actual_speed"]).abs()
        feat_df["packet_delivery_ratio"] = np.clip(
            feat_df["rx_count"].astype(float) / np.maximum(1.0, feat_df["tx_count"].astype(float) + feat_df["rx_count"].astype(float)),
            0.0,
            1.0,
        )
        feat_df["message_frequency"] = 2.0
        feat_df["behaviour_change"] = 0.0
        feat_df["event_report_consistency"] = 1.0
        if not events.empty:
            rej_ids = set(events[events["state"] == "REJECTED"]["reporter_id"].astype(str).unique())
            feat_df.loc[feat_df["vehicle_id"].isin(rej_ids), "event_report_consistency"] = 0.2

        X_live = pd.DataFrame({
            "actual_speed": feat_df["actual_speed"],
            "reported_speed": feat_df["reported_speed"],
            "speed_deviation": feat_df["speed_deviation"],
            "message_consistency": feat_df["_inf_message_consistency"],
            "comm_reliability": feat_df["_inf_comm_reliability"],
            "packet_delivery_ratio": feat_df["packet_delivery_ratio"],
            "direct_trust": feat_df["_inf_direct_trust"],
            "indirect_trust": feat_df["_inf_indirect_trust"],
            "dynamic_trust": feat_df["_inf_temporal_trust"],
            "message_frequency": feat_df["message_frequency"],
            "behaviour_change": feat_df["behaviour_change"],
            "event_report_consistency": feat_df["event_report_consistency"],
            "rec_credibility": feat_df["_inf_rec_credibility"],
            "rec_deviation": feat_df["_inf_rec_deviation"],
        })

        if rf_model is not None:
            p_rf = rf_model.predict_proba(X_live)[:, 1]
            fusion_score = 0.95 * p_rf + 0.05 * (1.0 - X_live["dynamic_trust"].to_numpy())
            ml_flag = fusion_score >= 0.31
        else:
            fusion_score = np.clip(X_live["speed_deviation"].to_numpy() / 15.0, 0.0, 1.0)
            ml_flag = (X_live["speed_deviation"].to_numpy() > 4.0) | (X_live["dynamic_trust"].to_numpy() < 0.60)

        alert_rows = feat_df.loc[ml_flag, ["vehicle_id", "cluster_id", "role", "speed_actual", "speed_reported"]].copy()
        if not alert_rows.empty:
            alert_rows["fusion_risk_score"] = np.round(fusion_score[ml_flag], 4)
            alert_rows["timestamp"] = latest_t
            live_alerts = alert_rows.sort_values("fusion_risk_score", ascending=False)

    return {
        "run_id": run_id,
        "status": run_status,
        "latest_vehicles": latest_vehicles,
        "telemetry_all": telem,
        "clusters": clusters,
        "trust_authorized": trust_authorized,
        "trust_aggregate": trust_agg,
        "events": events,
        "attacks": attacks,
        "messages_recent": messages_recent,
        "live_alerts": live_alerts,
    }
