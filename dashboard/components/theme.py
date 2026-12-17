"""Dark Cybersecurity Operations Centre (SOC) styling for Streamlit."""

import streamlit as st

CLUSTER_PALETTE = [
    "#38bdf8", "#34d399", "#a78bfa", "#fb7185", "#fbbf24",
    "#22d3ee", "#f472b6", "#818cf8", "#4ade80", "#f97316",
    "#2dd4bf", "#e879f9", "#60a5fa", "#a3e635", "#facc15",
]


def cluster_color(cluster_id: str) -> str:
    if not cluster_id or str(cluster_id) in ("", "nan", "None"):
        return "#64748b"
    h = sum(ord(c) * (i + 1) for i, c in enumerate(str(cluster_id)))
    return CLUSTER_PALETTE[h % len(CLUSTER_PALETTE)]


def inject_soc_theme() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: #070b14;
            color: #e2e8f0;
        }
        .stApp {
            background: radial-gradient(circle at 15% 10%, #0f172a 0%, #070b14 55%, #04070e 100%);
        }
        section[data-testid="stSidebar"] {
            background-color: #0b1120 !important;
            border-right: 1px solid #1e293b;
        }
        .soc-header {
            background: linear-gradient(90deg, rgba(15,23,42,0.95), rgba(30,41,59,0.75));
            border: 1px solid #1e3a5f;
            border-left: 4px solid #38bdf8;
            border-radius: 10px;
            padding: 14px 20px;
            margin-bottom: 16px;
        }
        .soc-title {
            font-size: 1.35rem;
            font-weight: 700;
            letter-spacing: 0.02em;
            color: #f8fafc;
            margin: 0;
        }
        .soc-subtitle {
            font-size: 0.84rem;
            color: #94a3b8;
            margin-top: 3px;
        }
        .kpi-card {
            background: linear-gradient(145deg, #0f172a, #111c33);
            border: 1px solid #1e293b;
            border-radius: 10px;
            padding: 14px 16px;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
        }
        .kpi-label {
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #94a3b8;
            margin-bottom: 6px;
        }
        .kpi-value {
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.55rem;
            font-weight: 700;
            color: #f8fafc;
            line-height: 1.1;
        }
        .kpi-sub {
            font-size: 0.74rem;
            color: #38bdf8;
            margin-top: 4px;
        }
        .badge-ok {
            display: inline-block; padding: 2px 9px; border-radius: 999px;
            background: rgba(16,185,129,0.16); color: #34d399; border: 1px solid rgba(52,211,153,0.4);
            font-size: 0.75rem; font-weight: 600;
        }
        .badge-warn {
            display: inline-block; padding: 2px 9px; border-radius: 999px;
            background: rgba(245,158,11,0.16); color: #fbbf24; border: 1px solid rgba(251,191,36,0.4);
            font-size: 0.75rem; font-weight: 600;
        }
        .badge-crit {
            display: inline-block; padding: 2px 9px; border-radius: 999px;
            background: rgba(239,68,68,0.16); color: #f87171; border: 1px solid rgba(248,113,113,0.4);
            font-size: 0.75rem; font-weight: 600;
        }
        div[data-testid="stDataFrame"] {
            border: 1px solid #1e293b;
            border-radius: 8px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str = "", accent: str = "#38bdf8") -> None:
    st.markdown(
        f"""
        <div class="kpi-card" style="border-top: 2px solid {accent};">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub" style="color: {accent};">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
