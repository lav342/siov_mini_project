"""Evidence-based road event verification engine (Pothole & Accident)."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set


@dataclass
class VerificationConfig:
    spatial_radius_m: float = 120.0
    temporal_window_s: float = 30.0
    min_unique_reporters: int = 2
    min_weighted_support: float = 1.15
    untrusted_reject_threshold: float = 0.45
    single_report_timeout_s: float = 10.0


@dataclass
class EventCandidate:
    event_id: str
    event_type: str
    road_edge: str
    pos_x: float
    pos_y: float
    severity: int
    first_seen: float
    expiry_time: float
    cluster_id: str
    initial_reporter: str
    state: str = "PROVISIONAL"
    unique_reporters: Set[str] = field(default_factory=set)
    weighted_support: float = 0.0
    history: List[Dict[str, object]] = field(default_factory=list)


class EventVerifier:
    """
    Evaluates road hazard reports using reporter trust, unique independent
    corroborating reports, spatial proximity, and temporal consistency.
    Repeated reports from the same vehicle are deduplicated.
    """

    def __init__(self, cfg: Optional[VerificationConfig] = None):
        self.cfg = cfg or VerificationConfig()
        self.events: Dict[str, EventCandidate] = {}

    def submit_report(
        self,
        event_id: str,
        event_type: str,
        road_edge: str,
        pos_x: float,
        pos_y: float,
        severity: int,
        timestamp: float,
        expiry_time: float,
        reporter_id: str,
        reporter_trust: float,
        cluster_id: str,
    ) -> EventCandidate:
        matched: Optional[EventCandidate] = None
        for ev in self.events.values():
            if ev.event_type == event_type and timestamp <= ev.expiry_time:
                dist = math.hypot(ev.pos_x - pos_x, ev.pos_y - pos_y)
                if dist <= self.cfg.spatial_radius_m and abs(timestamp - ev.first_seen) <= self.cfg.temporal_window_s:
                    matched = ev
                    break

        if matched is None:
            matched = EventCandidate(
                event_id=event_id,
                event_type=event_type,
                road_edge=road_edge,
                pos_x=pos_x,
                pos_y=pos_y,
                severity=severity,
                first_seen=timestamp,
                expiry_time=expiry_time,
                cluster_id=cluster_id,
                initial_reporter=reporter_id,
                state="PROVISIONAL",
                unique_reporters={reporter_id},
                weighted_support=float(reporter_trust),
            )
            self.events[event_id] = matched
        else:
            # Prevent repeated reports from the same vehicle counting as independent evidence
            if reporter_id not in matched.unique_reporters:
                matched.unique_reporters.add(reporter_id)
                matched.weighted_support += float(reporter_trust)

        self._evaluate(matched, timestamp)
        return matched

    def advance_time(self, now: float) -> None:
        for ev in self.events.values():
            self._evaluate(ev, now)

    def _evaluate(self, ev: EventCandidate, now: float) -> None:
        prev_state = ev.state
        n_rep = len(ev.unique_reporters)
        if n_rep >= self.cfg.min_unique_reporters and ev.weighted_support >= self.cfg.min_weighted_support:
            ev.state = "VERIFIED"
        elif n_rep == 1 and ev.weighted_support < self.cfg.untrusted_reject_threshold and (now - ev.first_seen >= 4.0):
            ev.state = "REJECTED"
        elif n_rep == 1 and (now - ev.first_seen >= self.cfg.single_report_timeout_s):
            ev.state = "REJECTED"

        if ev.state != prev_state or not ev.history:
            ev.history.append({
                "timestamp": now,
                "state": ev.state,
                "unique_reporters": n_rep,
                "weighted_support": round(ev.weighted_support, 4),
            })
