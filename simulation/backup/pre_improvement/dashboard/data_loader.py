"""Cached data loaders and Erlangen road network geometry extractor for dashboard."""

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


PROCESSED_ROOT = ROOT / "data" / "processed"
RESULTS_ROOT = ROOT / "results"
NET_PATH = ROOT / "simulation" / "scenarios" / "erlangen" / "erlangen.net.xml"


@st.cache_data(show_spinner=False)
def list_available_runs() -> List[str]:
    if not PROCESSED_ROOT.exists():
        return []
    runs = [p.name for p in sorted(PROCESSED_ROOT.iterdir()) if p.is_dir() and (p / "vehicles.csv").exists()]
    return runs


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

    # Transform non-None coordinates in one vectorized call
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
def load_run_bundle(run_id: str) -> Dict[str, object]:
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
    trust = safe_csv("trust.csv", dtype={"vehicle_id": str, "ch_id": str, "cluster_id": str})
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
        "meta": meta,
        "vehicles": vehicles,
        "messages": messages,
        "clusters": clusters,
        "elections": elections,
        "trust": trust,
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
    exp_summary = pd.DataFrame()
    if (RESULTS_ROOT / "experiment_summary.csv").exists():
        exp_summary = pd.read_csv(RESULTS_ROOT / "experiment_summary.csv")
    preds = pd.DataFrame()
    if (RESULTS_ROOT / "ml_test_predictions.csv").exists():
        preds = pd.read_csv(RESULTS_ROOT / "ml_test_predictions.csv", dtype={"vehicle_id": str})
    return {"ml_metrics": ml_metrics, "exp_summary": exp_summary, "predictions": preds}
