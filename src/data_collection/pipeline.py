"""SUMO + OMNeT++/Veins data parsing, coordinate projection, and run-tagged export pipeline."""

from __future__ import annotations

import json
import os
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from pyproj import Transformer


# Erlangen network UTM Zone 32N -> WGS84 (from erlangen.net.xml <location>)
_UTM32_TO_WGS84 = Transformer.from_crs(
    "+proj=utm +zone=32 +ellps=WGS84 +datum=WGS84 +units=m +no_defs",
    "EPSG:4326",
    always_xy=True,
)


def sumo_xy_to_latlon(sumo_x: float, sumo_y: float) -> Tuple[float, float]:
    """Convert SUMO Erlangen UTM coordinates (x, y) to (lat, lon)."""
    lon, lat = _UTM32_TO_WGS84.transform(float(sumo_x), float(sumo_y))
    return float(lat), float(lon)


def sumo_xy_series_to_latlon(xs: pd.Series, ys: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """Vectorized conversion of SUMO UTM coordinates to WGS84 (lat, lon)."""
    if len(xs) == 0:
        return pd.Series([], dtype=float), pd.Series([], dtype=float)
    lons, lats = _UTM32_TO_WGS84.transform(xs.to_numpy(dtype=float), ys.to_numpy(dtype=float))
    return pd.Series(lats, index=xs.index), pd.Series(lons, index=xs.index)


@dataclass
class SumoSummaryStats:
    run_id: str
    loaded: int
    inserted: int
    running_at_end: int
    waiting_at_end: int
    ended_arrived: int
    collisions: int
    teleports: int
    mean_speed_end: float
    mean_travel_time: float
    peak_running: int
    fcd_records: int
    unique_fcd_vehicles: int


def parse_sumo_summary(summary_path: Path, run_id: str) -> Tuple[pd.DataFrame, SumoSummaryStats]:
    """Parse SUMO summary.xml into per-timestep DataFrame and aggregate counts."""
    tree = ET.parse(summary_path)
    root = tree.getroot()
    rows = []
    for step in root.findall("step"):
        a = step.attrib
        rows.append({
            "run_id": run_id,
            "time": float(a["time"]),
            "loaded": int(a["loaded"]),
            "inserted": int(a["inserted"]),
            "running": int(a["running"]),
            "waiting": int(a["waiting"]),
            "ended": int(a["ended"]),
            "arrived": int(a.get("arrived", a["ended"])),
            "collisions": int(a.get("collisions", 0)),
            "teleports": int(a.get("teleports", 0)),
            "halting": int(a.get("halting", 0)),
            "mean_speed": float(a.get("meanSpeed", 0.0)),
            "mean_travel_time": float(a.get("meanTravelTime", 0.0)),
        })
    df = pd.DataFrame(rows)
    if df.empty:
        stats = SumoSummaryStats(run_id, 0, 0, 0, 0, 0, 0, 0, 0.0, 0.0, 0, 0, 0)
    else:
        last = df.iloc[-1]
        stats = SumoSummaryStats(
            run_id=run_id,
            loaded=int(last["loaded"]),
            inserted=int(last["inserted"]),
            running_at_end=int(last["running"]),
            waiting_at_end=int(last["waiting"]),
            ended_arrived=int(last["arrived"]),
            collisions=int(df["collisions"].max()),
            teleports=int(df["teleports"].max()),
            mean_speed_end=float(last["mean_speed"]),
            mean_travel_time=float(last["mean_travel_time"]),
            peak_running=int(df["running"].max()),
            fcd_records=0,
            unique_fcd_vehicles=0,
        )
    return df, stats


def parse_sumo_fcd(fcd_path: Path, run_id: str, sample_step: Optional[float] = 1.0) -> pd.DataFrame:
    """Parse SUMO fcd.xml cleanly using streaming iterparse."""
    rows = []
    for event, elem in ET.iterparse(fcd_path, events=("end",)):
        if elem.tag == "timestep":
            t = float(elem.attrib["time"])
            if sample_step is None or abs(t - round(t / sample_step) * sample_step) < 1e-4:
                for v in elem.findall("vehicle"):
                    a = v.attrib
                    lane = a.get("lane", "")
                    edge = lane.rsplit("_", 1)[0] if "_" in lane else lane
                    rows.append({
                        "run_id": run_id,
                        "timestamp": round(t, 3),
                        "vehicle_id": str(a["id"]),
                        "sumo_x": float(a["x"]),
                        "sumo_y": float(a["y"]),
                        "speed": float(a["speed"]),
                        "angle": float(a.get("angle", 0.0)),
                        "lane": lane,
                        "road_edge": edge,
                    })
            elem.clear()
    df = pd.DataFrame(rows)
    if not df.empty:
        df["lat"], df["lon"] = sumo_xy_series_to_latlon(df["sumo_x"], df["sumo_y"])
    return df


def parse_omnet_scalars(sca_path: Path, run_id: str) -> pd.DataFrame:
    """Parse OMNeT++ .sca file for application and MAC 1609.4 packet statistics."""
    rows = []
    scalar_re = re.compile(r'^scalar\s+(\S+)\s+(\S+)\s+([-+0-9.eE]+|nan|inf)\s*$')
    node_re = re.compile(r'node\[(\d+)\]')
    with open(sca_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            m = scalar_re.match(line)
            if not m:
                continue
            module_name, metric_name, val_str = m.groups()
            try:
                val = float(val_str)
            except ValueError:
                continue
            nm = node_re.search(module_name)
            omnet_idx = int(nm.group(1)) if nm else -1
            rows.append({
                "run_id": run_id,
                "module": module_name,
                "omnet_node_idx": omnet_idx,
                "metric": metric_name,
                "value": val,
            })
    return pd.DataFrame(rows)


def summarize_mac_scalars(sca_df: pd.DataFrame) -> Dict[str, float]:
    """Aggregate Veins Mac1609_4 and DemoBaseApplLayer scalars."""
    if sca_df.empty:
        return {
            "sent_packets": 0,
            "snir_lost_packets": 0,
            "rxtx_lost_packets": 0,
            "total_lost_packets": 0,
            "dropped_in_mac": 0,
            "generated_wsms": 0,
            "received_wsms": 0,
            "mac_loss_rate": 0.0,
        }
    def sum_metric(name: str) -> float:
        sub = sca_df[sca_df["metric"] == name]
        return float(sub["value"].sum()) if not sub.empty else 0.0

    sent = sum_metric("SentPackets")
    snir_lost = sum_metric("SNIRLostPackets")
    rxtx_lost = sum_metric("RXTXLostPackets")
    total_lost = sum_metric("TotalLostPackets")
    dropped = sum_metric("DroppedPacketsInMac")
    gen_wsm = sum_metric("generatedWSMs")
    rcv_wsm = sum_metric("receivedWSMs")
    denom = max(1.0, rcv_wsm + total_lost)
    return {
        "sent_packets": int(sent),
        "snir_lost_packets": int(snir_lost),
        "rxtx_lost_packets": int(rxtx_lost),
        "total_lost_packets": int(total_lost),
        "dropped_in_mac": int(dropped),
        "generated_wsms": int(gen_wsm),
        "received_wsms": int(rcv_wsm),
        "mac_loss_rate": round(float(total_lost) / denom, 4),
    }


def export_run_datasets(run_dir: Path, processed_root: Path, run_id: str) -> Dict[str, object]:
    """Process one simulation run directory into structured, lat/lon-enriched datasets."""
    out_dir = processed_root / run_id
    out_dir.mkdir(parents=True, exist_ok=True)

    summary_path = run_dir / "summary.xml"
    fcd_path = run_dir / "fcd.xml"
    sca_files = list(run_dir.glob("*.sca"))

    summary_df, sumo_stats = parse_sumo_summary(summary_path, run_id)
    fcd_df = parse_sumo_fcd(fcd_path, run_id, sample_step=1.0)
    sumo_stats.fcd_records = int(len(fcd_df))
    sumo_stats.unique_fcd_vehicles = int(fcd_df["vehicle_id"].nunique()) if not fcd_df.empty else 0

    sca_df = parse_omnet_scalars(sca_files[0], run_id) if sca_files else pd.DataFrame()
    mac_stats = summarize_mac_scalars(sca_df)

    # Load coordinator CSVs and enrich with exact WGS84 coordinates
    telemetry_df = pd.read_csv(run_dir / "mobility_telemetry.csv", dtype={"vehicle_id": str, "cluster_head_id": str})
    if not fcd_df.empty:
        # Join exact SUMO (x, y) from fcd.xml where available for exact consistency
        fcd_lookup = fcd_df[["timestamp", "vehicle_id", "sumo_x", "sumo_y", "lat", "lon", "speed"]].rename(
            columns={"sumo_x": "fcd_x", "sumo_y": "fcd_y", "speed": "fcd_speed"}
        )
        telemetry_df["timestamp_round"] = telemetry_df["timestamp"].round(0)
        fcd_lookup["timestamp_round"] = fcd_lookup["timestamp"].round(0)
        merged = telemetry_df.merge(
            fcd_lookup.drop(columns=["timestamp"]),
            on=["timestamp_round", "vehicle_id"],
            how="left",
        )
        merged["sumo_x"] = merged["fcd_x"].fillna(merged["sumo_x"])
        merged["sumo_y"] = merged["fcd_y"].fillna(merged["sumo_y"])
        miss_mask = merged["lat"].isna()
        if miss_mask.any():
            lats, lons = sumo_xy_series_to_latlon(merged.loc[miss_mask, "sumo_x"], merged.loc[miss_mask, "sumo_y"])
            merged.loc[miss_mask, "lat"] = lats
            merged.loc[miss_mask, "lon"] = lons
        telemetry_df = merged.drop(columns=["timestamp_round", "fcd_x", "fcd_y", "fcd_speed"], errors="ignore")
    else:
        telemetry_df["lat"], telemetry_df["lon"] = sumo_xy_series_to_latlon(
            telemetry_df["sumo_x"], telemetry_df["sumo_y"]
        )

    messages_df = pd.read_csv(run_dir / "messages.csv", dtype={"sender_id": str, "receiver_id": str})
    clusters_df = pd.read_csv(run_dir / "clusters.csv", dtype={"cluster_head_id": str})
    elections_df = pd.read_csv(run_dir / "elections.csv", dtype={"old_ch_id": str, "new_ch_id": str})
    trust_df = pd.read_csv(run_dir / "trust_decisions.csv", dtype={"ch_id": str, "vehicle_id": str})
    events_df = pd.read_csv(run_dir / "events.csv", dtype={"reporter_id": str})
    if not events_df.empty:
        events_df["lat"], events_df["lon"] = sumo_xy_series_to_latlon(events_df["sumo_x"], events_df["sumo_y"])
    attacks_df = pd.read_csv(run_dir / "attacks.csv", dtype={"attacker_id": str})

    # Verify vehicle ID consistency across SUMO FCD, OMNeT++ telemetry, and messages
    fcd_ids = set(fcd_df["vehicle_id"].astype(str).unique()) if not fcd_df.empty else set()
    omnet_ids = set(telemetry_df["vehicle_id"].astype(str).unique()) if not telemetry_df.empty else set()
    id_overlap = len(fcd_ids & omnet_ids)

    # Save structured datasets
    summary_df.to_csv(out_dir / "sumo_summary.csv", index=False)
    fcd_df.to_csv(out_dir / "fcd.csv", index=False)
    telemetry_df.to_csv(out_dir / "vehicles.csv", index=False)
    messages_df.to_csv(out_dir / "messages.csv", index=False)
    clusters_df.to_csv(out_dir / "clusters.csv", index=False)
    elections_df.to_csv(out_dir / "elections.csv", index=False)
    trust_df.to_csv(out_dir / "trust.csv", index=False)
    events_df.to_csv(out_dir / "events.csv", index=False)
    attacks_df.to_csv(out_dir / "attacks.csv", index=False)
    if not sca_df.empty:
        sca_df.to_csv(out_dir / "omnet_scalars.csv", index=False)

    metadata = {
        "run_id": run_id,
        "sumo": asdict(sumo_stats),
        "omnet_mac": mac_stats,
        "vehicle_id_consistency": {
            "fcd_unique_ids": len(fcd_ids),
            "omnet_unique_ids": len(omnet_ids),
            "exact_overlap": id_overlap,
            "is_consistent": len(omnet_ids - fcd_ids) == 0 if fcd_ids else True,
        },
        "counts": {
            "telemetry_rows": int(len(telemetry_df)),
            "message_rows": int(len(messages_df)),
            "tx_messages": int((messages_df["direction"] == "TX").sum()),
            "rx_messages": int((messages_df["direction"] == "RX").sum()),
            "cluster_snapshots": int(len(clusters_df)),
            "unique_clusters": int(clusters_df["cluster_id"].nunique()) if not clusters_df.empty else 0,
            "elections": int(len(elections_df)),
            "trust_records": int(len(trust_df)),
            "events": int(len(events_df)),
            "attacks": int(len(attacks_df)),
        },
    }
    with open(out_dir / "run_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    return metadata
