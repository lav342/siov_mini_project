"""All 8 Cybersecurity Operations Centre (SOC) dashboard page renderers."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dashboard.components.data_loader import (
    load_authorized_snapshot_trust,
    load_authorized_trust_for_viewer,
    load_authorized_trust_summary,
    load_erlangen_road_segments,
)
from dashboard.components.theme import cluster_color, render_kpi_card
from src.audit.hash_chain import TamperEvidentAuditLog
from src.communication.analytics import REQUIRED_MESSAGE_CATEGORIES, summarize_messages
from src.data_collection.pipeline import sumo_xy_to_latlon
from src.trust.engine import apply_dashboard_trust_privacy


def _dark_layout(fig: go.Figure, height: int = 380, title: str = "") -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(11,17,32,0.0)",
        plot_bgcolor="rgba(15,23,42,0.55)",
        font=dict(family="Inter, sans-serif", color="#e2e8f0", size=12),
        height=height,
        title=dict(text=title, font=dict(size=14, color="#f8fafc")) if title else None,
        margin=dict(l=20, r=20, t=42 if title else 16, b=20),
    )
    return fig


def _snapshot_at_time(vehicles: pd.DataFrame, sim_time: float) -> pd.DataFrame:
    if vehicles.empty:
        return vehicles
    veh = vehicles.copy()
    veh["t_sec"] = veh["timestamp"].round(0).astype(int)
    t_int = int(round(sim_time))
    snap = veh[veh["t_sec"] == t_int].copy()
    if snap.empty:
        # Nearest available second
        nearest_t = int(veh.iloc[(veh["t_sec"] - t_int).abs().argsort()[:1]]["t_sec"].iloc[0])
        snap = veh[veh["t_sec"] == nearest_t].copy()
    return snap.drop_duplicates(subset=["vehicle_id"])


def _enrich_snapshot_privacy(
    snap: pd.DataFrame,
    run_id: str,
    messages_df: pd.DataFrame,
    events_df: pd.DataFrame,
    sim_time: float,
    viewer_role: str,
    viewer_cluster: str,
    viewer_vehicle: str,
) -> pd.DataFrame:
    if snap.empty:
        return snap
    out = snap.copy()
    # Pre-retrieval authorization: ONLY authorized vehicles receive trust values from backend service
    auth_tr = load_authorized_snapshot_trust(run_id, sim_time, viewer_role, viewer_cluster, viewer_vehicle)
    if not auth_tr.empty:
        out = out.merge(auth_tr, on="vehicle_id", how="left")
    else:
        out["temporal_trust"] = np.nan
        out["direct_trust"] = np.nan
        out["indirect_trust"] = np.nan
        out["trust_category"] = "Redacted (Private)"

    out["trust_category"] = out["trust_category"].fillna("Redacted (Private)")

    # Last message timestamp per vehicle up to sim_time
    if not messages_df.empty:
        m_upto = messages_df[(messages_df["timestamp"] <= sim_time + 0.6) & (messages_df["direction"] == "TX")]
        last_m = m_upto.groupby("sender_id")["timestamp"].max().rename("last_msg_ts")
        out = out.merge(last_m, left_on="vehicle_id", right_index=True, how="left")
    else:
        out["last_msg_ts"] = np.nan

    out["comm_status"] = out["last_msg_ts"].apply(
        lambda t: "ACTIVE" if pd.notna(t) and (sim_time - float(t) <= 3.5) else "IDLE/LOST"
    )

    # Current event status involving or reported by vehicle up to sim_time
    if not events_df.empty:
        ev_upto = events_df[events_df["timestamp"] <= sim_time + 0.6].sort_values("timestamp")
        last_ev = ev_upto.groupby("reporter_id", as_index=False).last()[["reporter_id", "event_type", "state"]]
        last_ev["event_status"] = last_ev["event_type"] + " (" + last_ev["state"] + ")"
        out = out.merge(last_ev[["reporter_id", "event_status"]], left_on="vehicle_id", right_on="reporter_id", how="left")
        out["event_status"] = out["event_status"].fillna("Normal")
    else:
        out["event_status"] = "Normal"

    return apply_dashboard_trust_privacy(out, viewer_role, viewer_cluster, viewer_vehicle)


# ==============================================================================
# PAGE 1: COMMAND CENTRE
# ==============================================================================
def render_command_centre(bundle: Dict[str, object], sim_time: float, viewer_role: str, viewer_cluster: str, viewer_vehicle: str) -> None:
    meta = bundle["meta"]
    vehicles = bundle["vehicles"]
    messages = bundle["messages"]
    clusters = bundle["clusters"]
    events = bundle["events"]
    attacks = bundle["attacks"]

    snap = _snapshot_at_time(vehicles, sim_time)
    active_clusters = snap[snap["role"] == "CH"]["cluster_id"].nunique() if not snap.empty else 0
    ch_count = int((snap["role"] == "CH").sum()) if not snap.empty else 0

    msg_stats = summarize_messages(messages)
    verified_ev = int(events[events["state"] == "VERIFIED"]["event_id"].nunique()) if not events.empty else 0
    mal_vehs = int(vehicles[vehicles["is_malicious_active"] == 1]["vehicle_id"].nunique()) if not vehicles.empty else 0
    mac = meta["omnet_mac"]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Configured / Inserted", f"60 / {meta['sumo']['inserted']}", f"Peak active: {meta['sumo']['peak_running']} | t={sim_time:.0f}s", "#38bdf8")
    with c2:
        render_kpi_card("Active Vehicles & Clusters", f"{len(snap)} / {active_clusters}", f"Active CHs: {ch_count} | Collisions: {meta['sumo']['collisions']}", "#34d399")
    with c3:
        render_kpi_card("802.11p Messages (TX / RX)", f"{msg_stats['total_tx']:,} / {msg_stats['total_rx']:,}", f"Mean delay: {msg_stats['mean_delay_ms']:.2f} ms", "#a78bfa")
    with c4:
        render_kpi_card("Verified Events & Attackers", f"{verified_ev} / {mal_vehs}", f"MAC Sent: {mac['sent_packets']:,} | Lost: {mac['total_lost_packets']:,}", "#fb7185" if mal_vehs else "#34d399")

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1.3, 1.0])
    with col_left:
        sumo_sum = bundle["sumo_summary"]
        if not sumo_sum.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=sumo_sum["time"], y=sumo_sum["running"], name="Active Vehicles", line=dict(color="#38bdf8", width=2.5)))
            fig.add_trace(go.Scatter(x=sumo_sum["time"], y=sumo_sum["inserted"], name="Cumulative Inserted", line=dict(color="#34d399", width=1.8, dash="dot")))
            fig.add_trace(go.Scatter(x=sumo_sum["time"], y=sumo_sum["ended"], name="Arrived (Ended)", line=dict(color="#94a3b8", width=1.6)))
            fig.add_vline(x=sim_time, line_color="#fbbf24", line_dash="dash")
            _dark_layout(fig, height=340, title="SUMO Vehicle Lifecycle & Active Fleet (Erlangen)")
            fig.update_xaxes(title="Simulation Time (s)")
            fig.update_yaxes(title="Vehicles")
            st.plotly_chart(fig, width="stretch")

    with col_right:
        if not clusters.empty:
            cl_t = clusters.copy()
            cl_t["t_sec"] = cl_t["timestamp"].round(0).astype(int)
            cl_curve = cl_t.groupby("t_sec", as_index=False).agg(
                active_clusters=("cluster_id", "nunique"),
                avg_size=("member_count", "mean"),
            )
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(x=cl_curve["t_sec"], y=cl_curve["active_clusters"], name="Active Clusters", line=dict(color="#a78bfa", width=2.4)))
            fig2.add_trace(go.Scatter(x=cl_curve["t_sec"], y=cl_curve["avg_size"], name="Mean Cluster Size", line=dict(color="#fbbf24", width=2.0)))
            fig2.add_vline(x=sim_time, line_color="#fbbf24", line_dash="dash")
            _dark_layout(fig2, height=340, title="Cluster Count & Mean Cluster Size Over Time")
            fig2.update_xaxes(title="Simulation Time (s)")
            st.plotly_chart(fig2, width="stretch")

    st.markdown("#### Simulation Run Integrity & Packet Summary")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.json({
            "run_id": meta["run_id"],
            "sumo_loaded": meta["sumo"]["loaded"],
            "sumo_inserted": meta["sumo"]["inserted"],
            "fcd_records": meta["sumo"]["fcd_records"],
            "id_consistency_ok": meta["vehicle_id_consistency"]["is_consistent"],
        })
    with s2:
        st.json(mac)
    with s3:
        st.json({
            "member_to_ch_tx": msg_stats["member_to_ch_tx"],
            "ch_to_member_tx": msg_stats["ch_to_member_tx"],
            "ch_to_ch_tx": msg_stats["ch_to_ch_tx"],
            "privacy_leaks_detected": msg_stats["privacy_leaks_detected"],
        })


# ==============================================================================
# PAGE 2: LIVE VEHICLE MAP
# ==============================================================================
def render_live_vehicle_map(bundle: Dict[str, object], sim_time: float, viewer_role: str, viewer_cluster: str, viewer_vehicle: str) -> None:
    run_id = str(bundle["run_id"])
    vehicles = bundle["vehicles"]
    messages = bundle["messages"]
    events = bundle["events"]

    snap_raw = _snapshot_at_time(vehicles, sim_time)
    snap = _enrich_snapshot_privacy(snap_raw, run_id, messages, events, sim_time, viewer_role, viewer_cluster, viewer_vehicle)

    # Filters row
    f1, f2, f3, f4, f5 = st.columns(5)
    cluster_opts = ["All"] + sorted([str(c) for c in snap["cluster_id"].dropna().unique() if str(c) != ""])
    ch_opts = ["All"] + sorted([str(c) for c in snap["cluster_head_id"].dropna().unique() if str(c) != ""])
    trust_opts = ["All"] + sorted([str(t) for t in snap["trust_category"].dropna().unique()])
    ev_opts = ["All"] + sorted([str(e) for e in snap["event_status"].dropna().unique()])
    comm_opts = ["All", "ACTIVE", "IDLE/LOST"]

    sel_cl = f1.selectbox("Cluster Filter", cluster_opts, key="map_cl")
    sel_ch = f2.selectbox("Cluster Head Filter", ch_opts, key="map_ch")
    sel_tr = f3.selectbox("Trust Category", trust_opts, key="map_tr")
    sel_ev = f4.selectbox("Event Status", ev_opts, key="map_ev")
    sel_cm = f5.selectbox("Comm Status", comm_opts, key="map_cm")

    vid_search = st.text_input("Filter by Vehicle ID (optional)", value="", key="map_vid").strip()

    filtered = snap.copy()
    if sel_cl != "All":
        filtered = filtered[filtered["cluster_id"].astype(str) == sel_cl]
    if sel_ch != "All":
        filtered = filtered[filtered["cluster_head_id"].astype(str) == sel_ch]
    if sel_tr != "All":
        filtered = filtered[filtered["trust_category"].astype(str) == sel_tr]
    if sel_ev != "All":
        filtered = filtered[filtered["event_status"].astype(str) == sel_ev]
    if sel_cm != "All":
        filtered = filtered[filtered["comm_status"] == sel_cm]
    if vid_search:
        filtered = filtered[filtered["vehicle_id"].astype(str) == vid_search]

    # Verified event counts per cluster for CH hover
    ch_ver_counts = {}
    if not events.empty:
        ev_v = events[(events["state"] == "VERIFIED") & (events["timestamp"] <= sim_time + 0.6)]
        ch_ver_counts = ev_v.groupby("cluster_id")["event_id"].nunique().to_dict()

    # Cluster member counts for CH hover
    cl_mem_counts = snap.groupby("cluster_id")["vehicle_id"].count().to_dict() if not snap.empty else {}

    road_lats, road_lons = load_erlangen_road_segments()

    fig = go.Figure()

    # 1. Actual Erlangen Road Network
    if road_lats:
        fig.add_trace(
            go.Scattermap(
                lat=road_lats,
                lon=road_lons,
                mode="lines",
                line=dict(width=1.2, color="rgba(100,116,139,0.50)"),
                hoverinfo="skip",
                name="Erlangen Road Network",
            )
        )

    # 2. Cluster coverage rings around CHs
    chs = filtered[filtered["role"] == "CH"]
    if not chs.empty:
        ring_lats, ring_lons = [], []
        for _, ch in chs.iterrows():
            lat0, lon0 = float(ch["lat"]), float(ch["lon"])
            # ~400m radius in deg at Erlangen (lat ~49.57)
            dlat = 400.0 / 111320.0
            dlon = 400.0 / (111320.0 * math.cos(math.radians(lat0)))
            for a in range(0, 370, 15):
                rad = math.radians(a)
                ring_lats.append(lat0 + dlat * math.sin(rad))
                ring_lons.append(lon0 + dlon * math.cos(rad))
            ring_lats.append(None)
            ring_lons.append(None)
        fig.add_trace(
            go.Scattermap(
                lat=ring_lats,
                lon=ring_lons,
                mode="lines",
                line=dict(width=1.2, color="rgba(56,189,248,0.35)"),
                hoverinfo="skip",
                name="Cluster Comm Region (400m)",
            )
        )

    # 3. Intra-cluster communication links (Member <-> CH)
    link_lats, link_lons = [], []
    ch_pos_map = {str(r["vehicle_id"]): (float(r["lat"]), float(r["lon"])) for _, r in snap[snap["role"] == "CH"].iterrows()}
    for _, r in filtered[filtered["role"] == "MEMBER"].iterrows():
        ch_id = str(r["cluster_head_id"])
        if ch_id in ch_pos_map:
            clat, clon = ch_pos_map[ch_id]
            link_lats.extend([float(r["lat"]), clat, None])
            link_lons.extend([float(r["lon"]), clon, None])
    if link_lats:
        fig.add_trace(
            go.Scattermap(
                lat=link_lats,
                lon=link_lons,
                mode="lines",
                line=dict(width=1.4, color="rgba(52,211,153,0.45)"),
                hoverinfo="skip",
                name="Intra-Cluster Links",
            )
        )

    # 4. Inter-cluster verified event alert propagation links (recent CH -> CH)
    if not messages.empty:
        inter = messages[
            (messages["msg_category"] == "VERIFIED_EVENT_ALERT")
            & (messages["direction"] == "RX")
            & (messages["timestamp"] <= sim_time + 1.0)
            & (messages["timestamp"] >= max(0.0, sim_time - 30.0))
        ]
        if not inter.empty:
            pos_lookup = {str(r["vehicle_id"]): (float(r["lat"]), float(r["lon"])) for _, r in snap.iterrows()}
            ilats, ilons = [], []
            for _, m in inter.drop_duplicates(subset=["sender_id", "receiver_id"]).iterrows():
                s_id, r_id = str(m["sender_id"]), str(m["receiver_id"])
                if s_id in pos_lookup and r_id in pos_lookup:
                    ilats.extend([pos_lookup[s_id][0], pos_lookup[r_id][0], None])
                    ilons.extend([pos_lookup[s_id][1], pos_lookup[r_id][1], None])
            if ilats:
                fig.add_trace(
                    go.Scattermap(
                        lat=ilats,
                        lon=ilons,
                        mode="lines",
                        line=dict(width=2.3, color="rgba(251,191,36,0.85)"),
                        hoverinfo="skip",
                        name="Inter-Cluster Alert Propagation",
                    )
                )

    # 5. Vehicle markers (Members & Unclustered) colored by cluster
    non_ch = filtered[filtered["role"] != "CH"]
    if not non_ch.empty:
        hover_texts = []
        colors = []
        for _, r in non_ch.iterrows():
            cid = str(r["cluster_id"]) if pd.notna(r["cluster_id"]) and str(r["cluster_id"]) != "" else "UNCLUSTERED"
            colors.append(cluster_color(cid))
            t_str = f"{float(r['temporal_trust']):.3f}" if pd.notna(r["temporal_trust"]) else "Redacted (Private)"
            lmt = f"{float(r['last_msg_ts']):.1f}s" if pd.notna(r["last_msg_ts"]) else "N/A"
            hover_texts.append(
                f"<b>Vehicle {r['vehicle_id']}</b><br>"
                f"Cluster: {cid}<br>"
                f"Role: {r['role']}<br>"
                f"Cluster Head: {r['cluster_head_id']}<br>"
                f"Trust Score: {t_str}<br>"
                f"Trust Category: {r['trust_category']}<br>"
                f"Actual Speed: {float(r['speed_actual']):.2f} m/s<br>"
                f"Reported Speed: {float(r['speed_reported']):.2f} m/s<br>"
                f"Comm Status: {r['comm_status']}<br>"
                f"Last Msg: {lmt}<br>"
                f"Event Status: {r['event_status']}"
            )
        fig.add_trace(
            go.Scattermap(
                lat=non_ch["lat"],
                lon=non_ch["lon"],
                mode="markers",
                marker=dict(size=10, color=colors, opacity=0.92),
                text=hover_texts,
                hoverinfo="text",
                name="Cluster Members",
            )
        )

    # 6. Cluster Head distinct crown/star markers
    if not chs.empty:
        ch_hovers = []
        ch_colors = []
        for _, r in chs.iterrows():
            cid = str(r["cluster_id"])
            ch_colors.append(cluster_color(cid))
            mcnt = cl_mem_counts.get(cid, 1)
            vcnt = ch_ver_counts.get(cid, 0)
            ch_hovers.append(
                f"<b>♛ CLUSTER HEAD: Vehicle {r['vehicle_id']}</b><br>"
                f"Cluster ID: {cid}<br>"
                f"Member Count: {mcnt}<br>"
                f"Verified Events: {vcnt}<br>"
                f"Comm Status: {r['comm_status']}<br>"
                f"Role: Active Cluster Head (CH)"
            )
        fig.add_trace(
            go.Scattermap(
                lat=chs["lat"],
                lon=chs["lon"],
                mode="markers+text",
                marker=dict(size=18, color="#fbbf24", opacity=0.98),
                text=["♛ " + str(v) for v in chs["vehicle_id"]],
                textposition="top center",
                textfont=dict(size=10, color="#fef08a"),
                hovertext=ch_hovers,
                hoverinfo="text",
                name="Cluster Heads (♛)",
            )
        )

    # 7. Road Events: Potholes, Accidents, Verified vs Provisional
    if not events.empty:
        ev_now = events[events["timestamp"] <= sim_time + 0.6].sort_values("timestamp").drop_duplicates(subset=["event_id"], keep="last")
        ev_now = ev_now[ev_now["expiry_time"] >= sim_time]
        for label, sub, color, sz in [
            ("Pothole (Verified)", ev_now[(ev_now["event_type"] == "POTHOLE") & (ev_now["state"] == "VERIFIED")], "#f97316", 15),
            ("Accident (Verified)", ev_now[(ev_now["event_type"] == "ACCIDENT") & (ev_now["state"] == "VERIFIED")], "#ef4444", 17),
            ("Provisional Event", ev_now[ev_now["state"] == "PROVISIONAL"], "#facc15", 13),
        ]:
            if not sub.empty:
                fig.add_trace(
                    go.Scattermap(
                        lat=sub["lat"],
                        lon=sub["lon"],
                        mode="markers",
                        marker=dict(size=sz, color=color, opacity=0.95),
                        hovertext=[
                            f"<b>{r['event_type']} [{r['state']}]</b><br>"
                            f"ID: {r['event_id']}<br>Edge: {r['road_edge']}<br>"
                            f"Severity: {r['severity']}<br>Reporter: {r['reporter_id']}<br>"
                            f"Corroborations: {r['corroborating_count']}"
                            for _, r in sub.iterrows()
                        ],
                        hoverinfo="text",
                        name=label,
                    )
                )

    center_lat = float(snap["lat"].mean()) if not snap.empty else 49.574
    center_lon = float(snap["lon"].mean()) if not snap.empty else 11.016
    fig.update_layout(
        map=dict(
            style="carto-darkmatter",
            center=dict(lat=center_lat, lon=center_lon),
            zoom=13.4,
        ),
        paper_bgcolor="#070b14",
        font=dict(color="#e2e8f0"),
        height=610,
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(bgcolor="rgba(11,17,32,0.85)", bordercolor="#1e293b", borderwidth=1, x=0.01, y=0.99),
    )

    map_col, panel_col = st.columns([2.2, 1.0])
    with map_col:
        st.plotly_chart(fig, width="stretch")

    with panel_col:
        st.markdown("#### Vehicle Inspector & Trust History")
        v_ids = sorted(snap["vehicle_id"].astype(str).unique()) if not snap.empty else []
        if v_ids:
            chosen_vid = st.selectbox("Select Vehicle ID", v_ids, key="inspector_vid")
            v_row = snap[snap["vehicle_id"] == chosen_vid].iloc[0]
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">Vehicle {chosen_vid} Telemetry @ t={sim_time:.0f}s</div>
                    <div style="font-size:0.86rem; line-height:1.6;">
                        <b>Cluster:</b> {v_row['cluster_id'] or 'UNCLUSTERED'} &nbsp;|&nbsp; <b>Role:</b> {v_row['role']}<br>
                        <b>CH:</b> {v_row['cluster_head_id'] or 'N/A'} &nbsp;|&nbsp; <b>Edge:</b> <code>{v_row['road_edge']}</code><br>
                        <b>Actual Speed:</b> {float(v_row['speed_actual']):.2f} m/s<br>
                        <b>Reported Speed:</b> {float(v_row['speed_reported']):.2f} m/s<br>
                        <b>Trust Category:</b> {v_row['trust_category']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            # Historical trust graph retrieved ONLY via pre-retrieval authorized service!
            auth_hist = load_authorized_trust_for_viewer(run_id, viewer_role, viewer_cluster, viewer_vehicle)
            if not auth_hist.empty:
                tr_v = auth_hist[auth_hist["vehicle_id"] == chosen_vid].copy()
                if not tr_v.empty:
                    tfig = go.Figure()
                    tfig.add_trace(go.Scatter(x=tr_v["timestamp"], y=tr_v["direct_trust"], name="Direct Trust", line=dict(color="#38bdf8", width=1.6)))
                    tfig.add_trace(go.Scatter(x=tr_v["timestamp"], y=tr_v["indirect_trust"], name="Indirect Trust", line=dict(color="#a78bfa", width=1.6)))
                    tfig.add_trace(go.Scatter(x=tr_v["timestamp"], y=tr_v["temporal_trust"], name="Dynamic Temporal Trust", line=dict(color="#34d399", width=2.5)))
                    _dark_layout(tfig, height=280, title=f"Trust History: Vehicle {chosen_vid}")
                    tfig.update_yaxes(range=[0, 1.05])
                    st.plotly_chart(tfig, width="stretch")
                else:
                    st.info("Trust history is hidden under the active Trust Privacy Role (Outside-cluster or unauthorized viewer).")
            else:
                st.info("Trust history is hidden under the active Trust Privacy Role (Outside-cluster or unauthorized viewer).")


# ==============================================================================
# PAGE 3: CLUSTER INTELLIGENCE
# ==============================================================================
def render_cluster_intelligence(bundle: Dict[str, object], sim_time: float) -> None:
    clusters = bundle["clusters"]
    elections = bundle["elections"]
    vehicles = bundle["vehicles"]
    messages = bundle["messages"]

    snap = _snapshot_at_time(vehicles, sim_time)
    cl_now = clusters[clusters["timestamp"].round(0) == round(sim_time)].copy() if not clusters.empty else pd.DataFrame()
    if cl_now.empty and not clusters.empty:
        nearest = clusters.iloc[(clusters["timestamp"] - sim_time).abs().argsort()[:1]]["timestamp"].iloc[0]
        cl_now = clusters[clusters["timestamp"] == nearest].copy()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Active Clusters @ t", f"{len(cl_now)}", f"Unique lifetime clusters: {clusters['cluster_id'].nunique() if not clusters.empty else 0}", "#38bdf8")
    with c2:
        render_kpi_card("Mean Cluster Size", f"{cl_now['member_count'].mean():.2f}" if not cl_now.empty else "0", f"Max capacity: 12", "#34d399")
    with c3:
        render_kpi_card("CH Elections (Total)", f"{len(elections)}", "Hysteresis + failure recovery", "#a78bfa")
    with c4:
        inter_cnt = int((messages["msg_category"] == "VERIFIED_EVENT_ALERT").sum()) if not messages.empty else 0
        render_kpi_card("Inter-Cluster Alerts", f"{inter_cnt}", "CH-to-CH verified relays", "#fbbf24")

    col1, col2 = st.columns(2)
    with col1:
        if not cl_now.empty:
            fig = px.bar(
                cl_now.sort_values("member_count", ascending=False),
                x="cluster_id",
                y="member_count",
                color="cluster_id",
                color_discrete_sequence=px.colors.qualitative.Set3,
            )
            _dark_layout(fig, height=340, title=f"Members per Active Cluster @ t={sim_time:.0f}s")
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, width="stretch")

    with col2:
        if not elections.empty:
            rc = elections["reason"].value_counts().reset_index()
            rc.columns = ["reason", "count"]
            fig2 = px.pie(rc, names="reason", values="count", hole=0.45, color_discrete_sequence=px.colors.qualitative.Pastel)
            _dark_layout(fig2, height=340, title="Cluster Head Election & Transition Reasons")
            st.plotly_chart(fig2, width="stretch")

    # Interactive Cluster Topology Network Graph at sim_time
    st.markdown("#### Cluster Topology Visualization")
    if not snap.empty:
        fig_topo = go.Figure()
        ch_coords = {str(r["vehicle_id"]): (float(r["pos_x"]), float(r["pos_y"])) for _, r in snap[snap["role"] == "CH"].iterrows()}
        ex, ey = [], []
        for _, r in snap[snap["role"] == "MEMBER"].iterrows():
            chid = str(r["cluster_head_id"])
            if chid in ch_coords:
                ex.extend([float(r["pos_x"]), ch_coords[chid][0], None])
                ey.extend([float(r["pos_y"]), ch_coords[chid][1], None])
        if ex:
            fig_topo.add_trace(go.Scatter(x=ex, y=ey, mode="lines", line=dict(color="rgba(56,189,248,0.45)", width=1.4), name="Cluster Links"))
        for role, sym, sz in [("MEMBER", "circle", 10), ("CH", "star", 18), ("UNCLUSTERED", "x", 9)]:
            sub = snap[snap["role"] == role]
            if not sub.empty:
                fig_topo.add_trace(
                    go.Scatter(
                        x=sub["pos_x"],
                        y=sub["pos_y"],
                        mode="markers+text",
                        marker=dict(size=sz, symbol=sym, color=[cluster_color(str(c)) for c in sub["cluster_id"]]),
                        text=sub["vehicle_id"],
                        textposition="top center",
                        textfont=dict(size=9),
                        name=role,
                    )
                )
        _dark_layout(fig_topo, height=400, title=f"OMNeT++ Spatial Cluster Topology @ t={sim_time:.0f}s")
        fig_topo.update_xaxes(title="X (m)")
        fig_topo.update_yaxes(title="Y (m)")
        st.plotly_chart(fig_topo, width="stretch")

    t1, t2 = st.columns(2)
    with t1:
        st.markdown("#### Active Clusters Table")
        st.dataframe(cl_now[["cluster_id", "cluster_head_id", "member_count", "member_ids", "membership_status", "comm_state"]] if not cl_now.empty else cl_now, width="stretch", height=260)
    with t2:
        st.markdown("#### Cluster Head Elections Log")
        st.dataframe(elections.sort_values("timestamp", ascending=False).head(50) if not elections.empty else elections, width="stretch", height=260)


# ==============================================================================
# PAGE 4: TRUST INTELLIGENCE
# ==============================================================================
def render_trust_intelligence(bundle: Dict[str, object], viewer_role: str, viewer_cluster: str, viewer_vehicle: str) -> None:
    run_id = str(bundle["run_id"])
    st.info(f"**Active Trust Privacy Scope (Pre-Retrieval Enforced)**: `{viewer_role}` | Cluster `{viewer_cluster}` | Vehicle `{viewer_vehicle or 'N/A'}` — Unauthorized records are excluded before retrieval.")

    visible = load_authorized_trust_for_viewer(run_id, viewer_role, viewer_cluster, viewer_vehicle)
    agg = load_authorized_trust_summary(run_id, viewer_role, viewer_cluster, viewer_vehicle)

    if visible.empty:
        st.error("Access Denied by Cluster Trust Privacy Rule: Outside-cluster viewers cannot retrieve intra-cluster member trust records.")
        if agg.get("record_count", 0) > 0:
            st.markdown("#### Privacy-Preserving System Aggregate Summary (No Individual Scores Exposed)")
            st.json(agg)
        return

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Visible Trust Records", f"{len(visible):,}", f"Vehicles: {visible['vehicle_id'].nunique()}", "#38bdf8")
    with c2:
        render_kpi_card("Mean Temporal Trust", f"{visible['temporal_trust'].mean():.3f}", f"Min: {visible['temporal_trust'].min():.3f}", "#34d399")
    with c3:
        susp = int((visible["trust_category"] == "Suspicious").sum())
        untr = int((visible["trust_category"] == "Untrusted").sum())
        render_kpi_card("Suspicious / Untrusted", f"{susp} / {untr}", "Records below 0.60 / 0.40", "#f87171")
    with c4:
        render_kpi_card("Mean Direct / Indirect", f"{visible['direct_trust'].mean():.3f} / {visible['indirect_trust'].mean():.3f}", "0.7*DT + 0.3*IT", "#a78bfa")

    col1, col2 = st.columns(2)
    with col1:
        v_list = sorted(visible["vehicle_id"].unique())
        sel_v = st.selectbox("Inspect Vehicle Trust Evolution", v_list, key="trust_vid")
        sub = visible[visible["vehicle_id"] == sel_v].sort_values("timestamp")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=sub["timestamp"], y=sub["direct_trust"], name="Direct Trust (DT)", line=dict(color="#38bdf8", width=1.8)))
        fig.add_trace(go.Scatter(x=sub["timestamp"], y=sub["indirect_trust"], name="Indirect Trust (IT)", line=dict(color="#a78bfa", width=1.8)))
        fig.add_trace(go.Scatter(x=sub["timestamp"], y=sub["temporal_trust"], name="Dynamic Temporal Trust", line=dict(color="#34d399", width=2.8)))
        fig.add_hline(y=0.60, line_dash="dash", line_color="#fbbf24")
        fig.add_hline(y=0.40, line_dash="dot", line_color="#ef4444")
        _dark_layout(fig, height=350, title=f"Trust Evolution & Recovery: Vehicle {sel_v}")
        fig.update_yaxes(range=[0, 1.05])
        st.plotly_chart(fig, width="stretch")

    with col2:
        cat_counts = visible["trust_category"].value_counts().reset_index()
        cat_counts.columns = ["trust_category", "count"]
        fig2 = px.bar(
            cat_counts, x="trust_category", y="count", color="trust_category",
            color_discrete_map={"Highly Trusted": "#34d399", "Trusted": "#38bdf8", "Suspicious": "#fbbf24", "Untrusted": "#ef4444"},
        )
        _dark_layout(fig2, height=350, title="Cluster-Scoped Trust Category Distribution")
        st.plotly_chart(fig2, width="stretch")

    st.markdown("#### Cluster-Level Trust Records (Pre-Retrieval Authorized)")
    st.dataframe(visible.sort_values("timestamp", ascending=False).head(100), width="stretch", height=280)


# ==============================================================================
# PAGE 5: ROAD EVENTS AND CYBERSECURITY
# ==============================================================================
def render_road_events_cyber(bundle: Dict[str, object]) -> None:
    events = bundle["events"]
    attacks = bundle["attacks"]
    messages = bundle["messages"]

    n_pot = int((events["event_type"] == "POTHOLE").sum()) if not events.empty else 0
    n_acc = int((events["event_type"] == "ACCIDENT").sum()) if not events.empty else 0
    n_ver = int((events["state"] == "VERIFIED").sum()) if not events.empty else 0
    n_rej = int((events["state"] == "REJECTED").sum()) if not events.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Pothole Reports", f"{n_pot}", "SUMO lane speed restriction", "#f97316")
    with c2:
        render_kpi_card("Accident Reports", f"{n_acc}", "SUMO stoppage + congestion + reroute", "#ef4444")
    with c3:
        render_kpi_card("Verified vs Rejected", f"{n_ver} / {n_rej}", "Evidence-based corroboration", "#34d399")
    with c4:
        render_kpi_card("Injected Attacks", f"{len(attacks)}", f"Attackers: {attacks['attacker_id'].nunique() if not attacks.empty else 0}", "#fb7185")

    col1, col2 = st.columns(2)
    with col1:
        if not events.empty:
            fig = px.scatter(
                events, x="timestamp", y="event_type", color="state", symbol="state",
                hover_data=["event_id", "reporter_id", "corroborating_count", "road_edge"],
                color_discrete_map={"VERIFIED": "#34d399", "PROVISIONAL": "#fbbf24", "REJECTED": "#ef4444"},
            )
            _dark_layout(fig, height=340, title="Road Event & Verification Timeline")
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("No road events in this baseline run.")

    with col2:
        if not attacks.empty:
            atk_grp = attacks.groupby(["attacker_id", "attack_type"], as_index=False).size()
            fig2 = px.bar(atk_grp, x="attacker_id", y="size", color="attack_type", barmode="stack")
            _dark_layout(fig2, height=340, title="Injected Attack Events by Attacker & Type")
            st.plotly_chart(fig2, width="stretch")
        else:
            st.info("No attacks injected in this run.")

    st.markdown("#### Event Verification History & Dissemination Evidence")
    st.dataframe(events.sort_values("timestamp") if not events.empty else events, width="stretch", height=240)

    if not messages.empty:
        alerts = messages[messages["msg_category"] == "VERIFIED_EVENT_ALERT"]
        if not alerts.empty:
            st.markdown("#### Verified Alert Dissemination Path (CH → CH → Members)")
            st.dataframe(
                alerts[["timestamp", "sender_id", "receiver_id", "cluster_id", "target_cluster_id", "event_id", "event_type", "direction"]].head(100),
                width="stretch",
                height=220,
            )


# ==============================================================================
# PAGE 6: COMMUNICATION ANALYTICS
# ==============================================================================
def render_communication_analytics(bundle: Dict[str, object]) -> None:
    messages = bundle["messages"]
    meta = bundle["meta"]
    mac = meta["omnet_mac"]
    stats = summarize_messages(messages)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Member → CH (TX)", f"{stats['member_to_ch_tx']:,}", "Reports, Joins, Leaves", "#38bdf8")
    with c2:
        render_kpi_card("CH → Member (TX)", f"{stats['ch_to_member_tx']:,}", "Trust feedback & verifications", "#34d399")
    with c3:
        render_kpi_card("CH → CH Alerts (TX)", f"{stats['ch_to_ch_tx']:,}", f"Privacy leaks: {stats['privacy_leaks_detected']}", "#fbbf24")
    with c4:
        render_kpi_card("MAC 802.11p Loss Rate", f"{mac['mac_loss_rate']*100:.2f}%", f"SNIR lost: {mac['snir_lost_packets']:,} | RXTX: {mac['rxtx_lost_packets']:,}", "#fb7185")

    col1, col2 = st.columns(2)
    with col1:
        rows = [{"category": c, "TX": stats["by_category"][c]["tx"], "RX": stats["by_category"][c]["rx"]} for c in REQUIRED_MESSAGE_CATEGORIES]
        cat_df = pd.DataFrame(rows)
        fig = go.Figure()
        fig.add_trace(go.Bar(x=cat_df["category"], y=cat_df["TX"], name="TX", marker_color="#38bdf8"))
        fig.add_trace(go.Bar(x=cat_df["category"], y=cat_df["RX"], name="RX", marker_color="#34d399"))
        _dark_layout(fig, height=380, title="Actual OMNeT++ Message Counts by Category (All 9 Types)")
        fig.update_xaxes(tickangle=28)
        st.plotly_chart(fig, width="stretch")

    with col2:
        rx = messages[messages["direction"] == "RX"]
        if not rx.empty:
            rx_ms = rx["delay"].astype(float) * 1000.0
            fig2 = px.histogram(x=rx_ms, nbins=35, color_discrete_sequence=["#a78bfa"])
            _dark_layout(fig2, height=380, title="End-to-End 802.11p Packet Delay Distribution (ms)")
            fig2.update_xaxes(title="Delay (ms)")
            fig2.update_yaxes(title="Packet Count")
            st.plotly_chart(fig2, width="stretch")


# ==============================================================================
# PAGE 7: MACHINE LEARNING AND RESEARCH RESULTS
# ==============================================================================
def render_ml_research(ml_bundle: Dict[str, object]) -> None:
    ml = ml_bundle["ml_metrics"]
    exp_sum = ml_bundle["exp_summary"]

    if not ml:
        st.warning("ML metrics not found yet. Run `python src/run_pipeline.py`.")
        return

    sp = ml["split_info"]
    c1, c2, c3, c4 = st.columns(4)
    rf = ml["models"]["Random Forest"]
    comb = ml["comparison"]["C_Combined_Trust_ML"]
    with c1:
        render_kpi_card("Random Forest F1", f"{rf['f1_score']:.4f}", f"Prec: {rf['precision']:.3f} | Rec: {rf['recall']:.3f}", "#38bdf8")
    with c2:
        render_kpi_card("Combined Trust+ML F1", f"{comb['f1_score']:.4f}", f"Latency: {comb['detection_latency_s']}s | FPR: {comb['false_positive_rate']:.3f}", "#34d399")
    with c3:
        render_kpi_card("Vehicle-Wise Split", f"{sp['train_vehicles']} / {sp['test_vehicles']} veh", f"Vehicle overlap: {sp['vehicle_overlap']} (Zero leakage)", "#a78bfa")
    with c4:
        render_kpi_card("Test Samples", f"{sp['test_rows']:,}", f"Malicious rows in test: {sp['test_malicious_rows']}", "#fbbf24")

    # Table comparing Models & Trust vs ML vs Combined
    rows = []
    for name, m in {**ml["models"], **ml["comparison"]}.items():
        rows.append({
            "Method": name.replace("_", " "),
            "Accuracy": m["accuracy"],
            "Precision": m["precision"],
            "Recall": m["recall"],
            "F1-Score": m["f1_score"],
            "FPR": m["false_positive_rate"],
            "Latency (s)": m["detection_latency_s"],
        })
    st.markdown("#### Model & Detection Paradigm Comparison")
    st.dataframe(pd.DataFrame(rows), width="stretch")

    col1, col2 = st.columns(2)
    with col1:
        fi = ml["feature_importance"]
        fi_df = pd.DataFrame({"Feature": list(fi.keys()), "Importance": list(fi.values())}).sort_values("Importance")
        fig = px.bar(fi_df, x="Importance", y="Feature", orientation="h", color_discrete_sequence=["#38bdf8"])
        _dark_layout(fig, height=380, title="Random Forest Feature Importance")
        st.plotly_chart(fig, width="stretch")

    with col2:
        sel_m = st.selectbox("Confusion Matrix Model", list(ml["models"].keys()) + list(ml["comparison"].keys()))
        m_obj = ml["models"].get(sel_m) or ml["comparison"].get(sel_m)
        cm = m_obj["confusion_matrix"]
        fig_cm = px.imshow(
            cm,
            text_auto=True,
            x=["Predicted Normal", "Predicted Malicious"],
            y=["Actual Normal", "Actual Malicious"],
            color_continuous_scale="Blues",
        )
        _dark_layout(fig_cm, height=380, title=f"Confusion Matrix: {sel_m}")
        st.plotly_chart(fig_cm, width="stretch")

    if not exp_sum.empty:
        st.markdown("#### 10-Experiment Suite Results Summary")
        st.dataframe(exp_sum, width="stretch")


# ==============================================================================
# PAGE 8: AUDIT AND SYSTEM LOGS
# ==============================================================================
def render_audit_and_logs(bundle: Dict[str, object]) -> None:
    audit = bundle["audit"]
    omnet_log = bundle["omnet_log"]

    st.info("Note: This module implements a **SHA-256 tamper-evident hash chain** (`prev_hash -> current_hash`) for verifiable local audit integrity (not a distributed blockchain).")

    if not audit.empty:
        ok, bad_idx, msg = TamperEvidentAuditLog.verify_dataframe(audit)
        c1, c2, c3 = st.columns(3)
        with c1:
            render_kpi_card("Hash-Chain Records", f"{len(audit):,}", "Trust, Elections, Events, Detections", "#38bdf8")
        with c2:
            render_kpi_card("Chain Integrity", "VALID" if ok else "TAMPERED", msg, "#34d399" if ok else "#ef4444")
        with c3:
            if st.button("Simulate Tamper Test (Verify Detection)"):
                tampered = audit.copy()
                tampered.loc[0, "trust_decision"] = "TAMPERED_VALUE"
                tok, tbad, tmsg = TamperEvidentAuditLog.verify_dataframe(tampered)
                st.warning(f"Tamper test result -> Valid={tok}, Bad index={tbad}: {tmsg}")

        st.markdown("#### SHA-256 Hash-Chained Audit Ledger")
        st.dataframe(audit.head(200), width="stretch", height=320)
    else:
        st.warning("No audit log records found for this run.")

    st.markdown("#### OMNeT++ / Veins Simulation Console Log")
    st.text_area("omnetpp.log", value=omnet_log[-6000:] if omnet_log else "No log available", height=220)


# ==============================================================================
# PAGE 0: LIVE SIMULATION MONITOR (STREAMING CSV TELEMETRY)
# ==============================================================================
def render_live_simulation(live_bundle: Dict[str, object], viewer_role: str, viewer_cluster: str) -> None:
    st_info = live_bundle["status"]
    run_id = str(live_bundle["run_id"])
    latest = live_bundle["latest_vehicles"]
    events = live_bundle["events"]
    attacks = live_bundle["attacks"]
    msgs = live_bundle["messages_recent"]
    trust_auth = live_bundle["trust_authorized"]
    trust_agg = live_bundle["trust_aggregate"]
    live_alerts = live_bundle["live_alerts"]

    sim_status = st_info["status"]
    sim_t = st_info["sim_time"]
    age_s = st_info["last_update_age_s"]

    badge_cls = "badge-ok" if sim_status == "RUNNING" else ("badge-warn" if "STALLED" in sim_status else "badge-crit")
    st.markdown(
        f"""
        <div style="display:flex; align-items:center; gap:14px; margin-bottom:12px;">
            <span class="{badge_cls}">● {sim_status}</span>
            <span style="color:#94a3b8; font-size:0.86rem;">
                Live Run: <code>{run_id}</code> &nbsp;|&nbsp;
                Simulation Time: <b>{sim_t:.2f}s</b> &nbsp;|&nbsp;
                Last Disk Flush: <b>{age_s:.1f}s ago</b>
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    active_vehs = int(len(latest)) if not latest.empty else 0
    active_chs = int((latest["role"] == "CH").sum()) if not latest.empty else 0
    active_clusters = int(latest[latest["role"] == "CH"]["cluster_id"].nunique()) if not latest.empty else 0
    pothole_cnt = int((events["event_type"] == "POTHOLE").sum()) if not events.empty else 0
    accident_cnt = int((events["event_type"] == "ACCIDENT").sum()) if not events.empty else 0
    alert_cnt = int(len(live_alerts)) if not live_alerts.empty else 0
    mal_ids = sorted(live_alerts["vehicle_id"].astype(str).unique().tolist()) if not live_alerts.empty else []

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Live Active Vehicles", f"{active_vehs}", f"Sim time: {sim_t:.1f}s | Status: {sim_status}", "#38bdf8")
    with c2:
        render_kpi_card("Clusters & Heads", f"{active_clusters} / {active_chs}", f"Trust scope: {viewer_role}", "#34d399")
    with c3:
        render_kpi_card("Road Events (P / A)", f"{pothole_cnt} / {accident_cnt}", f"Total logged events: {len(events)}", "#fbbf24")
    with c4:
        render_kpi_card(
            "ML+Trust Alerts",
            f"{alert_cnt}",
            f"Flagged IDs: {', '.join(mal_ids[:5]) if mal_ids else 'None'}",
            "#ef4444" if alert_cnt else "#34d399",
        )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # Live Erlangen Map
    road_lats, road_lons = load_erlangen_road_segments()
    fig = go.Figure()
    if road_lats:
        fig.add_trace(
            go.Scattermap(
                lat=road_lats,
                lon=road_lons,
                mode="lines",
                line=dict(width=1.2, color="rgba(100,116,139,0.50)"),
                hoverinfo="skip",
                name="Erlangen Road Network",
            )
        )

    if not latest.empty:
        # Intra-cluster links
        ch_pos = {str(r["vehicle_id"]): (float(r["lat"]), float(r["lon"])) for _, r in latest[latest["role"] == "CH"].iterrows()}
        lx, ly = [], []
        for _, r in latest[latest["role"] == "MEMBER"].iterrows():
            chid = str(r["cluster_head_id"])
            if chid in ch_pos:
                lx.extend([float(r["lat"]), ch_pos[chid][0], None])
                ly.extend([float(r["lon"]), ch_pos[chid][1], None])
        if lx:
            fig.add_trace(
                go.Scattermap(
                    lat=lx,
                    lon=ly,
                    mode="lines",
                    line=dict(width=1.4, color="rgba(52,211,153,0.45)"),
                    hoverinfo="skip",
                    name="Intra-Cluster Links",
                )
            )

        members = latest[latest["role"] != "CH"]
        if not members.empty:
            hovers = []
            for _, r in members.iterrows():
                t_str = f"{float(r['temporal_trust']):.3f}" if pd.notna(r.get("temporal_trust")) else "Redacted (Private)"
                hovers.append(
                    f"<b>Vehicle {r['vehicle_id']}</b><br>"
                    f"Cluster: {r['cluster_id'] or 'UNCLUSTERED'} | Role: {r['role']}<br>"
                    f"CH: {r['cluster_head_id'] or 'N/A'}<br>"
                    f"Trust: {t_str} ({r['trust_category']})<br>"
                    f"Speed (Actual/Rep): {float(r['speed_actual']):.2f} / {float(r['speed_reported']):.2f} m/s<br>"
                    f"TX/RX: {int(r['tx_count'])} / {int(r['rx_count'])}"
                )
            fig.add_trace(
                go.Scattermap(
                    lat=members["lat"],
                    lon=members["lon"],
                    mode="markers",
                    marker=dict(size=10, color=[cluster_color(str(c)) for c in members["cluster_id"]], opacity=0.92),
                    text=hovers,
                    hoverinfo="text",
                    name="Vehicles",
                )
            )

        chs = latest[latest["role"] == "CH"]
        if not chs.empty:
            fig.add_trace(
                go.Scattermap(
                    lat=chs["lat"],
                    lon=chs["lon"],
                    mode="markers+text",
                    marker=dict(size=17, color="#fbbf24", opacity=0.98),
                    text=["♛ " + str(v) for v in chs["vehicle_id"]],
                    textposition="top center",
                    textfont=dict(size=10, color="#fef08a"),
                    hovertext=[
                        f"<b>♛ CH Vehicle {r['vehicle_id']}</b><br>Cluster: {r['cluster_id']}<br>Speed: {float(r['speed_actual']):.2f} m/s"
                        for _, r in chs.iterrows()
                    ],
                    hoverinfo="text",
                    name="Cluster Heads (♛)",
                )
            )

    if not events.empty:
        ev_latest = events.sort_values("timestamp").drop_duplicates(subset=["event_id"], keep="last")
        ev_latest = ev_latest[ev_latest["expiry_time"] >= max(0.0, sim_t - 5.0)]
        for label, sub, col in [
            ("Pothole Event", ev_latest[ev_latest["event_type"] == "POTHOLE"], "#f97316"),
            ("Accident Event", ev_latest[ev_latest["event_type"] == "ACCIDENT"], "#ef4444"),
        ]:
            if not sub.empty:
                fig.add_trace(
                    go.Scattermap(
                        lat=sub["lat"],
                        lon=sub["lon"],
                        mode="markers",
                        marker=dict(size=16, color=col, opacity=0.95),
                        hovertext=[
                            f"<b>{r['event_type']} [{r['state']}]</b><br>ID: {r['event_id']}<br>Edge: {r['road_edge']}<br>Reporter: {r['reporter_id']}"
                            for _, r in sub.iterrows()
                        ],
                        hoverinfo="text",
                        name=label,
                    )
                )

    center_lat = float(latest["lat"].mean()) if not latest.empty else 49.574
    center_lon = float(latest["lon"].mean()) if not latest.empty else 11.016
    fig.update_layout(
        map=dict(style="carto-darkmatter", center=dict(lat=center_lat, lon=center_lon), zoom=13.4),
        paper_bgcolor="#070b14",
        font=dict(color="#e2e8f0"),
        height=540,
        margin=dict(l=0, r=0, t=8, b=0),
        legend=dict(bgcolor="rgba(11,17,32,0.85)", bordercolor="#1e293b", borderwidth=1, x=0.01, y=0.99),
    )

    map_col, side_col = st.columns([2.0, 1.0])
    with map_col:
        st.plotly_chart(fig, width="stretch")

    with side_col:
        st.markdown("#### Live Attack Detection Alerts (ML + Trust)")
        if not live_alerts.empty:
            st.dataframe(live_alerts, width="stretch", height=180)
        else:
            st.success("No active ML+Trust intrusion alerts at current tick.")

        st.markdown("#### Recent Inter-Vehicle & CH Messages")
        if not msgs.empty:
            recent_m = msgs.tail(25).sort_values("timestamp", ascending=False)[
                ["timestamp", "sender_id", "receiver_id", "msg_category", "direction", "cluster_id"]
            ]
            st.dataframe(recent_m, width="stretch", height=260)
        else:
            st.info("Waiting for messages...")

    c_bot1, c_bot2 = st.columns(2)
    with c_bot1:
        st.markdown(f"#### Live Authorized Dynamic Trust Scores (`{viewer_role}`)")
        if not trust_auth.empty:
            tr_disp = trust_auth.sort_values("timestamp", ascending=False).drop_duplicates(subset=["vehicle_id"]).head(30)
            st.dataframe(
                tr_disp[["timestamp", "vehicle_id", "cluster_id", "temporal_trust", "trust_category"]],
                width="stretch",
                height=240,
            )
        else:
            st.info(f"Individual trust records withheld under `{viewer_role}` scope (`{viewer_cluster}`). Aggregate stats: {trust_agg}")

    with c_bot2:
        st.markdown("#### Live Road Events & Ground-Truth Attack Log")
        if not events.empty:
            st.dataframe(events.sort_values("timestamp", ascending=False).head(15)[["timestamp", "event_id", "event_type", "state", "reporter_id", "road_edge"]], width="stretch", height=120)
        if not attacks.empty:
            st.dataframe(attacks.sort_values("timestamp", ascending=False).head(15)[["timestamp", "attacker_id", "attack_type", "original_value", "manipulated_value"]], width="stretch", height=120)
