"""Targeted tests for live simulation CSV reading, privacy, and 9-page dashboard compatibility."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dashboard.components.data_loader import (
    get_live_run_status,
    load_live_snapshot_bundle,
    safe_read_live_csv,
)


def test_safe_read_live_csv_partial_write_and_tail(tmp_path: Path):
    p = tmp_path / "mobility_telemetry.csv"
    header = "run_id,timestamp,vehicle_id,speed_actual\n"
    row1 = "live_test,1.000,0,12.5\n"
    partial_row2 = "live_test,2.000,1"  # Incomplete line (no newline yet)

    p.write_bytes((header + row1 + partial_row2).encode("utf-8"))
    df1 = safe_read_live_csv(p, dtype={"vehicle_id": str})
    assert len(df1) == 1
    assert df1.iloc[0]["vehicle_id"] == "0"

    # Complete row2 and append row3
    p.write_bytes((header + row1 + "live_test,2.000,1,14.2\n" + "live_test,3.000,2,9.8\n").encode("utf-8"))
    df2 = safe_read_live_csv(p, dtype={"vehicle_id": str})
    assert len(df2) == 3
    assert set(df2["vehicle_id"]) == {"0", "1", "2"}

    # Tail reader test
    df_tail = safe_read_live_csv(p, dtype={"vehicle_id": str}, tail_bytes=25)
    assert not df_tail.empty
    assert "2" in set(df_tail["vehicle_id"])


def test_live_status_and_pre_retrieval_privacy():
    # Use existing exp16_v2_combined raw outputs without modifying exp01-exp25
    rdir = ROOT / "results" / "runs" / "exp16_v2_combined"
    assert (rdir / "mobility_telemetry.csv").exists()

    # Check STOPPED status on completed run
    b_out = load_live_snapshot_bundle("exp16_v2_combined", viewer_role="Outside Observer")
    assert b_out["status"]["status"] in ("STOPPED", "STALLED / STOPPED")
    assert len(b_out["trust_authorized"]) == 0
    assert not b_out["latest_vehicles"].empty
    assert b_out["latest_vehicles"]["temporal_trust"].isna().all()
    assert b_out["trust_aggregate"]["record_count"] > 0

    # Cluster Head receives ONLY its own cluster's trust records
    lv = b_out["latest_vehicles"]
    sample_cl = str(lv[lv["cluster_id"].notna() & (lv["cluster_id"] != "")].iloc[0]["cluster_id"])
    b_ch = load_live_snapshot_bundle("exp16_v2_combined", viewer_role="Cluster Head", viewer_cluster=sample_cl)
    if not b_ch["trust_authorized"].empty:
        assert set(b_ch["trust_authorized"]["cluster_id"].unique()) == {sample_cl}


def test_live_status_json_running_detection(tmp_path: Path):
    (tmp_path / "mobility_telemetry.csv").write_text("run_id,timestamp\nr,5.0\n", encoding="utf-8")
    (tmp_path / "live_status.json").write_text(
        json.dumps({"run_id": "r", "status": "RUNNING", "sim_time": 5.0}),
        encoding="utf-8",
    )
    st_run = get_live_run_status(tmp_path, 5.0)
    assert st_run["status"] == "RUNNING"
    assert st_run["sim_time"] == 5.0

    (tmp_path / "live_status.json").write_text(
        json.dumps({"run_id": "r", "status": "STOPPED", "sim_time": 200.0}),
        encoding="utf-8",
    )
    st_stop = get_live_run_status(tmp_path, 200.0)
    assert st_stop["status"] == "STOPPED"


def test_dashboard_all_9_pages_compatibility():
    at = AppTest.from_file(str(ROOT / "dashboard" / "app.py"), default_timeout=30)
    at.run()
    assert not at.exception, f"Default page error: {at.exception}"
    pages = at.sidebar.radio[0].options
    assert "0. Live Simulation" in pages
    assert len(pages) == 9
    for p in pages:
        at.sidebar.radio[0].set_value(p).run()
        assert not at.exception, f"Page {p} failed: {at.exception}"
