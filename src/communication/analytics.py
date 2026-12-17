"""Communication analytics and inter-cluster trust privacy verification."""

from __future__ import annotations

from typing import Dict, List
import pandas as pd

REQUIRED_MESSAGE_CATEGORIES = [
    "MEMBER_REPORT",
    "TRUST_FEEDBACK",
    "EVENT_REPORT",
    "EVENT_VERIFICATION",
    "VERIFIED_EVENT_ALERT",
    "CLUSTER_HEAD_ANNOUNCEMENT",
    "CLUSTER_JOIN_REQUEST",
    "CLUSTER_LEAVE_NOTIFICATION",
    "CLUSTER_STATUS_UPDATE",
]


def summarize_messages(messages_df: pd.DataFrame) -> Dict[str, object]:
    """Compute directional and category-level communication metrics from real OMNeT++ logs."""
    if messages_df is None or messages_df.empty:
        return {
            "total_tx": 0,
            "total_rx": 0,
            "mean_delay_ms": 0.0,
            "max_delay_ms": 0.0,
            "by_category": {},
            "member_to_ch_tx": 0,
            "ch_to_member_tx": 0,
            "ch_to_ch_tx": 0,
            "privacy_leaks_detected": 0,
        }

    tx = messages_df[messages_df["direction"] == "TX"]
    rx = messages_df[messages_df["direction"] == "RX"]

    by_cat = {}
    for cat in REQUIRED_MESSAGE_CATEGORIES:
        by_cat[cat] = {
            "tx": int((tx["msg_category"] == cat).sum()),
            "rx": int((rx["msg_category"] == cat).sum()),
        }

    delays_ms = rx["delay"].astype(float) * 1000.0
    m2ch = int(tx["msg_category"].isin(["MEMBER_REPORT", "EVENT_REPORT", "CLUSTER_JOIN_REQUEST", "CLUSTER_LEAVE_NOTIFICATION"]).sum())
    ch2m = int(tx["msg_category"].isin(["TRUST_FEEDBACK", "EVENT_VERIFICATION", "CLUSTER_HEAD_ANNOUNCEMENT"]).sum())
    ch2ch = int(tx[(tx["msg_category"] == "VERIFIED_EVENT_ALERT") & (tx["receiver_id"] == "ALL_CHS")].shape[0])

    # Check that inter-cluster alerts never leak private trust tables
    inter_alerts = messages_df[messages_df["msg_category"] == "VERIFIED_EVENT_ALERT"]
    leaks = 0
    if not inter_alerts.empty and "target_cluster_id" in inter_alerts.columns:
        # Ensure TRUST_FEEDBACK never crosses cluster boundaries
        tf = messages_df[messages_df["msg_category"] == "TRUST_FEEDBACK"]
        if not tf.empty:
            leaks = int((tf["receiver_id"].isin(["ALL", "ALL_CHS"])).sum())

    return {
        "total_tx": int(len(tx)),
        "total_rx": int(len(rx)),
        "mean_delay_ms": round(float(delays_ms.mean()), 4) if len(delays_ms) else 0.0,
        "max_delay_ms": round(float(delays_ms.max()), 4) if len(delays_ms) else 0.0,
        "by_category": by_cat,
        "member_to_ch_tx": m2ch,
        "ch_to_member_tx": ch2m,
        "ch_to_ch_tx": ch2ch,
        "privacy_leaks_detected": leaks,
    }
