"""S-IoV Cybersecurity Operations Centre — Main Streamlit Application."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dashboard.components.data_loader import list_available_runs, load_ml_and_summary, load_run_bundle
from dashboard.components.theme import inject_soc_theme
from dashboard.pages_impl import (
    render_audit_and_logs,
    render_cluster_intelligence,
    render_command_centre,
    render_communication_analytics,
    render_live_vehicle_map,
    render_ml_research,
    render_road_events_cyber,
    render_trust_intelligence,
)

st.set_page_config(
    page_title="S-IoV SOC | Dynamic Trust & Intrusion Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_soc_theme()

PAGES = [
    "1. Command Centre",
    "2. Live Vehicle Map",
    "3. Cluster Intelligence",
    "4. Trust Intelligence",
    "5. Road Events & Cybersecurity",
    "6. Communication Analytics",
    "7. ML & Research Results",
    "8. Audit & System Logs",
]


def main() -> None:
    runs = list_available_runs()
    if not runs:
        st.error("No processed simulation runs found in `data/processed/`. Run `python src/run_pipeline.py` first.")
        return

    with st.sidebar:
        st.markdown("### 🛡️ S-IoV SOC Controls")
        page = st.radio("Navigation", PAGES, index=1 if len(runs) > 0 else 0)

        default_idx = runs.index("exp08_combined_scenario") if "exp08_combined_scenario" in runs else 0
        run_id = st.selectbox("Simulation Run", runs, index=default_idx)

        bundle = load_run_bundle(run_id)
        vehicles = bundle["vehicles"]
        max_t = int(vehicles["timestamp"].max()) if not vehicles.empty else 199
        min_t = int(vehicles["timestamp"].min()) if not vehicles.empty else 0
        default_t = min(90, max_t) if max_t >= 90 else max_t
        sim_time = st.slider("Simulation Time (s)", min_value=min_t, max_value=max_t, value=default_t, step=1)

        st.markdown("---")
        st.markdown("#### 🔒 Trust Privacy Access Control")
        viewer_role = st.selectbox(
            "Viewer Authorization Role",
            ["Cluster Head", "Cluster Member", "Outside Observer"],
            index=0,
        )
        cluster_ids = sorted([str(c) for c in vehicles["cluster_id"].dropna().unique() if str(c) != ""]) if not vehicles.empty else []
        viewer_cluster = st.selectbox("Viewer Cluster Scope", cluster_ids or ["NONE"])
        viewer_vehicle = ""
        if viewer_role == "Cluster Member" and not vehicles.empty:
            cl_vehs = sorted(vehicles[vehicles["cluster_id"].astype(str) == viewer_cluster]["vehicle_id"].unique())
            viewer_vehicle = st.selectbox("Viewer Vehicle ID", cl_vehs or [""])

    st.markdown(
        f"""
        <div class="soc-header">
            <div class="soc-title">Enhancing Vehicular Network Reliability Through Dynamic Trust Evaluation</div>
            <div class="soc-subtitle">
                Cluster-Based Trust-Aware S-IoV &nbsp;|&nbsp; Erlangen OMNeT++ 6.3.0 / Veins 5.3.1 / SUMO 1.22.0
                &nbsp;|&nbsp; Run: <code>{run_id}</code> &nbsp;|&nbsp; t = <b>{sim_time}s</b>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    ml_bundle = load_ml_and_summary()

    if page == PAGES[0]:
        render_command_centre(bundle, float(sim_time), viewer_role, viewer_cluster, viewer_vehicle)
    elif page == PAGES[1]:
        render_live_vehicle_map(bundle, float(sim_time), viewer_role, viewer_cluster, viewer_vehicle)
    elif page == PAGES[2]:
        render_cluster_intelligence(bundle, float(sim_time))
    elif page == PAGES[3]:
        render_trust_intelligence(bundle, viewer_role, viewer_cluster, viewer_vehicle)
    elif page == PAGES[4]:
        render_road_events_cyber(bundle)
    elif page == PAGES[5]:
        render_communication_analytics(bundle)
    elif page == PAGES[6]:
        render_ml_research(ml_bundle)
    elif page == PAGES[7]:
        render_audit_and_logs(bundle)


if __name__ == "__main__":
    main()
