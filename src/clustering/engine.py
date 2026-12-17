"""Mobility-aware dynamic vehicular clustering and Cluster Head election engine."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class ClusteringConfig:
    comm_range: float = 400.0
    max_cluster_size: int = 12
    hysteresis_margin: float = 0.15
    min_residence_time: float = 5.0
    ch_hysteresis_margin: float = 0.12
    min_leadership_time: float = 6.0
    ch_trust_threshold: float = 0.50
    w_neighbour: float = 0.30
    w_link_quality: float = 0.25
    w_mobility_stability: float = 0.25
    w_trust: float = 0.20


@dataclass
class VehicleState:
    vehicle_id: str
    pos_x: float
    pos_y: float
    speed: float
    heading_deg: float
    link_quality: float = 0.9
    mobility_stability: float = 0.85
    trust_score: float = 0.75
    cluster_id: Optional[str] = None
    role: str = "UNCLUSTERED"
    ch_id: Optional[str] = None
    join_time: float = 0.0
    leadership_start: float = 0.0
    alive: bool = True


@dataclass
class ClusterRecord:
    cluster_id: str
    ch_id: str
    members: List[str] = field(default_factory=list)
    comm_range: float = 400.0
    membership_status: str = "ACTIVE"
    formation_time: float = 0.0
    last_update_time: float = 0.0
    comm_state: str = "CONNECTED"


def angle_diff_deg(a: float, b: float) -> float:
    d = abs(a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def compute_ch_score(
    neighbour_count: int,
    link_quality: float,
    mobility_stability: float,
    trust_score: float,
    cfg: ClusteringConfig = ClusteringConfig(),
) -> float:
    """Compute normalized weighted Cluster Head suitability score."""
    n_norm = min(1.0, max(0.0, neighbour_count / 10.0))
    l_norm = min(1.0, max(0.0, link_quality))
    m_norm = min(1.0, max(0.0, mobility_stability))
    t_norm = min(1.0, max(0.0, trust_score))
    return (
        cfg.w_neighbour * n_norm
        + cfg.w_link_quality * l_norm
        + cfg.w_mobility_stability * m_norm
        + cfg.w_trust * t_norm
    )


def compute_suitability(
    v: VehicleState,
    ch: VehicleState,
    ch_member_count: int,
    link_duration: float = 5.0,
    cfg: ClusteringConfig = ClusteringConfig(),
) -> float:
    """Multi-factor clustering suitability score (not plain K-means on coordinates)."""
    dist = math.hypot(v.pos_x - ch.pos_x, v.pos_y - ch.pos_y)
    if dist > cfg.comm_range:
        return -1.0
    if ch_member_count >= cfg.max_cluster_size and v.cluster_id != ch.cluster_id:
        return -1.0
    prox = max(0.0, 1.0 - dist / cfg.comm_range)
    reach = min(1.0, max(0.0, ch.link_quality))
    speed_sim = max(0.0, 1.0 - abs(v.speed - ch.speed) / 20.0)
    dir_sim = 0.5 * (1.0 + math.cos(math.radians(angle_diff_deg(v.heading_deg, ch.heading_deg))))
    link_stab = min(1.0, max(0.0, link_duration / 10.0))
    return 0.25 * prox + 0.20 * reach + 0.20 * speed_sim + 0.20 * dir_sim + 0.15 * link_stab


class DynamicClusterManager:
    """Standalone testable dynamic clustering & CH election state machine."""

    def __init__(self, cfg: Optional[ClusteringConfig] = None):
        self.cfg = cfg or ClusteringConfig()
        self.clusters: Dict[str, ClusterRecord] = {}
        self.elections: List[Dict[str, object]] = []

    def step(self, vehicles: Dict[str, VehicleState], now: float) -> Dict[str, ClusterRecord]:
        active_ids = [vid for vid, v in vehicles.items() if v.alive]
        # Compute reachable neighbor counts
        nbr_counts: Dict[str, int] = {vid: 0 for vid in active_ids}
        for i, vi in enumerate(active_ids):
            for vj in active_ids[i + 1 :]:
                d = math.hypot(vehicles[vi].pos_x - vehicles[vj].pos_x, vehicles[vi].pos_y - vehicles[vj].pos_y)
                if d <= self.cfg.comm_range:
                    nbr_counts[vi] += 1
                    nbr_counts[vj] += 1

        scores = {
            vid: compute_ch_score(
                nbr_counts[vid],
                vehicles[vid].link_quality,
                vehicles[vid].mobility_stability,
                vehicles[vid].trust_score,
                self.cfg,
            )
            for vid in active_ids
        }

        # Check existing CH validity (failed, departed, low trust)
        for cid, cl in list(self.clusters.items()):
            ch = vehicles.get(cl.ch_id)
            if ch is None or not ch.alive or ch.trust_score < self.cfg.ch_trust_threshold:
                reason = "CH_UNAVAILABLE" if (ch is None or not ch.alive) else "CH_LOW_TRUST"
                old_ch = cl.ch_id
                if ch is not None:
                    ch.role = "MEMBER" if ch.alive else "UNCLUSTERED"
                # Elect replacement among alive reachable members
                candidates = [
                    mid for mid in cl.members
                    if mid != old_ch and mid in vehicles and vehicles[mid].alive
                    and vehicles[mid].trust_score >= self.cfg.ch_trust_threshold
                ]
                if candidates:
                    new_ch_id = max(candidates, key=lambda m: scores[m])
                    new_ch = vehicles[new_ch_id]
                    new_ch.role = "CH"
                    new_ch.ch_id = new_ch_id
                    new_ch.cluster_id = cid
                    new_ch.leadership_start = now
                    cl.ch_id = new_ch_id
                    cl.last_update_time = now
                    cl.members = [m for m in cl.members if m in vehicles and vehicles[m].alive]
                    for m in cl.members:
                        vehicles[m].ch_id = new_ch_id
                    self.elections.append({
                        "timestamp": now,
                        "cluster_id": cid,
                        "old_ch_id": old_ch,
                        "new_ch_id": new_ch_id,
                        "reason": reason,
                        "new_score": scores[new_ch_id],
                    })
                else:
                    # Dissolve cluster
                    for m in cl.members:
                        if m in vehicles:
                            vehicles[m].cluster_id = None
                            vehicles[m].ch_id = None
                            vehicles[m].role = "UNCLUSTERED"
                    del self.clusters[cid]

        # Re-evaluate memberships with hysteresis
        for vid in active_ids:
            v = vehicles[vid]
            if v.role == "CH" and v.cluster_id in self.clusters:
                continue
            # Check if current CH is still valid & in range
            if v.cluster_id and v.cluster_id in self.clusters:
                cur_cl = self.clusters[v.cluster_id]
                cur_ch = vehicles[cur_cl.ch_id]
                cur_suit = compute_suitability(v, cur_ch, len(cur_cl.members), cfg=self.cfg)
                if cur_suit < 0:
                    if vid in cur_cl.members:
                        cur_cl.members.remove(vid)
                    v.cluster_id = None
                    v.ch_id = None
                    v.role = "UNCLUSTERED"
            else:
                v.cluster_id = None
                v.ch_id = None
                v.role = "UNCLUSTERED"

            # Find best reachable CH
            best_cid = None
            best_suit = -1.0
            for cid, cl in self.clusters.items():
                ch = vehicles[cl.ch_id]
                s = compute_suitability(v, ch, len(cl.members), cfg=self.cfg)
                if s > best_suit:
                    best_suit = s
                    best_cid = cid

            if v.cluster_id is None:
                if best_cid is not None:
                    self._assign_member(v, self.clusters[best_cid], now)
                elif v.trust_score >= self.cfg.ch_trust_threshold:
                    self._form_cluster(v, now, scores[vid])
            elif best_cid is not None and best_cid != v.cluster_id:
                if now - v.join_time >= self.cfg.min_residence_time:
                    cur_cl = self.clusters[v.cluster_id]
                    cur_suit = compute_suitability(v, vehicles[cur_cl.ch_id], len(cur_cl.members), cfg=self.cfg)
                    if best_suit > cur_suit + self.cfg.hysteresis_margin:
                        if vid in cur_cl.members:
                            cur_cl.members.remove(vid)
                        self._assign_member(v, self.clusters[best_cid], now)

        return self.clusters

    def _assign_member(self, v: VehicleState, cl: ClusterRecord, now: float) -> None:
        v.cluster_id = cl.cluster_id
        v.ch_id = cl.ch_id
        v.role = "MEMBER"
        v.join_time = now
        if v.vehicle_id not in cl.members:
            cl.members.append(v.vehicle_id)
        cl.last_update_time = now

    def _form_cluster(self, v: VehicleState, now: float, score: float) -> None:
        cid = f"CL_{v.vehicle_id}"
        v.cluster_id = cid
        v.ch_id = v.vehicle_id
        v.role = "CH"
        v.join_time = now
        v.leadership_start = now
        self.clusters[cid] = ClusterRecord(
            cluster_id=cid,
            ch_id=v.vehicle_id,
            members=[v.vehicle_id],
            comm_range=self.cfg.comm_range,
            formation_time=now,
            last_update_time=now,
        )
        self.elections.append({
            "timestamp": now,
            "cluster_id": cid,
            "old_ch_id": "",
            "new_ch_id": v.vehicle_id,
            "reason": "INITIAL_FORMATION",
            "new_score": score,
        })
