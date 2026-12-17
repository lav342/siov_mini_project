"""Attack metadata registry and validation (6 attack types, separate ground truth)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

SUPPORTED_ATTACK_TYPES = [
    "FALSE_SPEED",
    "ON_OFF",
    "FALSE_ROAD_EVENT",
    "FALSE_ACCIDENT",
    "FALSE_POTHOLE",
    "FALSE_TRAFFIC_REC",
]


@dataclass
class AttackEvent:
    attacker_id: str
    attack_type: str
    start_time: float
    end_time: float
    original_value: str
    manipulated_value: str
    is_malicious: int = 1


def summarize_attacks(attacks_df) -> Dict[str, object]:
    if attacks_df is None or attacks_df.empty:
        return {"total_attack_events": 0, "unique_attackers": 0, "by_type": {}}
    by_type = attacks_df["attack_type"].value_counts().to_dict()
    return {
        "total_attack_events": int(len(attacks_df)),
        "unique_attackers": int(attacks_df["attacker_id"].nunique()),
        "by_type": {str(k): int(v) for k, v in by_type.items()},
    }
