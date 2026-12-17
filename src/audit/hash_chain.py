"""SHA-256 hash-linked tamper-evident audit log (NOT a distributed blockchain)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import pandas as pd


GENESIS_HASH = "0" * 64


def compute_record_hash(record: Dict[str, object], prev_hash: str) -> str:
    payload = {
        "timestamp": round(float(record.get("timestamp", 0.0)), 3),
        "vehicle_id": str(record.get("vehicle_id", "")),
        "cluster_id": str(record.get("cluster_id", "")),
        "cluster_head_id": str(record.get("cluster_head_id", "")),
        "trust_decision": str(record.get("trust_decision", "")),
        "event_id": str(record.get("event_id", "")),
        "detection_decision": str(record.get("detection_decision", "")),
        "prev_hash": str(prev_hash),
    }
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


class TamperEvidentAuditLog:
    """Append-only SHA-256 hash-chained audit ledger."""

    def __init__(self):
        self.records: List[Dict[str, object]] = []
        self._last_hash: str = GENESIS_HASH

    def append(
        self,
        timestamp: float,
        vehicle_id: str,
        cluster_id: str,
        cluster_head_id: str,
        trust_decision: str,
        event_id: str = "",
        detection_decision: str = "",
    ) -> Dict[str, object]:
        base = {
            "seq": len(self.records),
            "timestamp": round(float(timestamp), 3),
            "vehicle_id": str(vehicle_id),
            "cluster_id": str(cluster_id),
            "cluster_head_id": str(cluster_head_id),
            "trust_decision": str(trust_decision),
            "event_id": str(event_id),
            "detection_decision": str(detection_decision),
            "prev_hash": self._last_hash,
        }
        cur_hash = compute_record_hash(base, self._last_hash)
        base["current_hash"] = cur_hash
        self._last_hash = cur_hash
        self.records.append(base)
        return base

    def to_dataframe(self) -> pd.DataFrame:
        return pd.DataFrame(self.records)

    def save_csv(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_dataframe().to_csv(path, index=False)

    @staticmethod
    def verify_records(records: List[Dict[str, object]]) -> Tuple[bool, Optional[int], str]:
        """Verify entire SHA-256 hash chain from genesis. Returns (is_valid, first_bad_index, message)."""
        expected_prev = GENESIS_HASH
        for idx, rec in enumerate(records):
            if str(rec.get("prev_hash", "")) != expected_prev:
                return False, idx, f"Broken prev_hash link at record {idx}"
            recomputed = compute_record_hash(rec, expected_prev)
            if str(rec.get("current_hash", "")) != recomputed:
                return False, idx, f"Hash mismatch (tampering detected) at record {idx}"
            expected_prev = recomputed
        return True, None, f"Verified {len(records)} SHA-256 hash-chained audit records"

    @classmethod
    def verify_dataframe(cls, df: pd.DataFrame) -> Tuple[bool, Optional[int], str]:
        if df is None or df.empty:
            return True, None, "Empty audit log (0 records)"
        clean = df.copy()
        for col in ["vehicle_id", "cluster_id", "cluster_head_id", "trust_decision", "event_id", "detection_decision", "prev_hash", "current_hash"]:
            if col in clean.columns:
                clean[col] = clean[col].apply(
                    lambda v: "" if pd.isna(v) else (str(int(v)) if isinstance(v, float) and v.is_integer() else str(v))
                )
        return cls.verify_records(clean.to_dict(orient="records"))

    @classmethod
    def verify_csv(cls, path: Path) -> Tuple[bool, Optional[int], str]:
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
        return cls.verify_dataframe(df)


def build_audit_log_from_run(
    run_id: str,
    trust_df: pd.DataFrame,
    elections_df: pd.DataFrame,
    events_df: pd.DataFrame,
    predictions_df: Optional[pd.DataFrame] = None,
) -> TamperEvidentAuditLog:
    """Construct a unified chronologically ordered SHA-256 hash-chained audit log for a run."""
    entries = []

    if trust_df is not None and not trust_df.empty:
        # Sample notable or periodic trust decisions (keep chronological order)
        for _, r in trust_df.iterrows():
            entries.append((
                float(r["timestamp"]),
                str(r["vehicle_id"]),
                str(r["cluster_id"]),
                str(r["ch_id"]),
                f"{r['trust_category']} ({float(r['temporal_trust']):.3f})",
                "",
                "TRUST_ALERT" if float(r["temporal_trust"]) < 0.60 else "TRUST_OK",
            ))

    if elections_df is not None and not elections_df.empty:
        for _, r in elections_df.iterrows():
            entries.append((
                float(r["timestamp"]),
                str(r["new_ch_id"]),
                str(r["cluster_id"]),
                str(r["new_ch_id"]),
                f"CH_ELECTION:{r['reason']}",
                "",
                f"CH_CHANGE({r['old_ch_id']}->{r['new_ch_id']})",
            ))

    if events_df is not None and not events_df.empty:
        for _, r in events_df.iterrows():
            entries.append((
                float(r["timestamp"]),
                str(r["reporter_id"]),
                str(r["cluster_id"]),
                "",
                f"EVENT_{r['state']}",
                str(r["event_id"]),
                f"{r['event_type']}:{r['state']}",
            ))

    if predictions_df is not None and not predictions_df.empty:
        flagged = predictions_df[predictions_df["combined_pred"] == 1]
        for _, r in flagged.iterrows():
            entries.append((
                float(r["timestamp"]),
                str(r["vehicle_id"]),
                str(r.get("cluster_id", "")),
                str(r.get("cluster_head_id", "")),
                f"TRUST={float(r.get('dynamic_trust', 0.0)):.3f}",
                "",
                f"INTRUSION_DETECTED(rf={float(r.get('rf_prob', 0.0)):.2f})",
            ))

    entries.sort(key=lambda x: x[0])
    log = TamperEvidentAuditLog()
    for ts, vid, cid, chid, tdec, eid, ddec in entries:
        log.append(ts, vid, cid, chid, tdec, eid, ddec)
    return log
