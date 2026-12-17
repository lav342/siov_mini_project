"""Cached data loaders with pre-retrieval trust authorization for dashboard."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple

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
