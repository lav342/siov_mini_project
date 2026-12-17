"""Cluster-based dynamic trust calculation and strict cluster-privacy enforcement."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass
class TrustConfig:
    w_mc: float = 0.40
    w_cr: float = 0.30
    w_bc: float = 0.30
    w_dt: float = 0.70
    w_it: float = 0.30
    alpha_temporal: float = 0.20  # T(t) = 0.8*T(t-1) + 0.2*COMBINED(t)
    rec_trust_min: float = 0.60
    highly_trusted_min: float = 0.80
    trusted_min: float = 0.60
    suspicious_min: float = 0.40


def clamp01(val: float) -> float:
    return max(0.0, min(1.0, float(val)))


def categorize_trust(score: float, cfg: TrustConfig = TrustConfig()) -> str:
    if score >= cfg.highly_trusted_min:
        return "Highly Trusted"
    if score >= cfg.trusted_min:
        return "Trusted"
    if score >= cfg.suspicious_min:
        return "Suspicious"
    return "Untrusted"


def compute_direct_trust(
    message_consistency: float,
    comm_reliability: float,
    behavioural_consistency: float,
    cfg: TrustConfig = TrustConfig(),
) -> float:
    dt = (
        cfg.w_mc * clamp01(message_consistency)
        + cfg.w_cr * clamp01(comm_reliability)
        + cfg.w_bc * clamp01(behavioural_consistency)
    )
    return clamp01(dt)


def compute_indirect_trust(
    recommendations: List[Tuple[float, float]],
    fallback_dt: float,
    cfg: TrustConfig = TrustConfig(),
) -> float:
    """
    IT(i,j) = sum(DT(k,j) * T(i,k)) / sum(T(i,k))
    Safely filters trustworthy recommenders and handles zero denominators.
    """
    num = 0.0
    den = 0.0
    for dt_kj, t_ik in recommendations:
        if t_ik >= cfg.rec_trust_min:
            num += clamp01(dt_kj) * clamp01(t_ik)
            den += clamp01(t_ik)
    if den <= 1e-9:
        return clamp01(fallback_dt)
    return clamp01(num / den)


def compute_dynamic_trust(
    prev_temporal: float,
    dt: float,
    it: float,
    cfg: TrustConfig = TrustConfig(),
) -> Tuple[float, float]:
    combined = clamp01(cfg.w_dt * clamp01(dt) + cfg.w_it * clamp01(it))
    temporal = clamp01((1.0 - cfg.alpha_temporal) * clamp01(prev_temporal) + cfg.alpha_temporal * combined)
    return combined, temporal


class TrustPrivacyError(PermissionError):
    """Raised when an unauthorized cross-cluster trust access is attempted."""


class ClusterTrustManager:
    """Maintains cluster-isolated trust tables and enforces the Trust Privacy Rule."""

    def __init__(self, cluster_id: str, ch_id: str, cfg: Optional[TrustConfig] = None):
        self.cluster_id = str(cluster_id)
        self.ch_id = str(ch_id)
        self.cfg = cfg or TrustConfig()
        self._members: set[str] = {str(ch_id)}
        self._table: Dict[str, Dict[str, float]] = {}

    def set_members(self, member_ids: List[str]) -> None:
        self._members = {str(m) for m in member_ids} | {self.ch_id}

    def update_member_trust(
        self,
        vehicle_id: str,
        mc: float,
        cr: float,
        bc: float,
        recommendations: Optional[List[Tuple[float, float]]] = None,
    ) -> Dict[str, float]:
        vid = str(vehicle_id)
        if vid not in self._members:
            raise TrustPrivacyError(
                f"Cluster {self.cluster_id} CH {self.ch_id} cannot compute trust for non-member {vid}"
            )
        prev = self._table.get(vid, {}).get("temporal_trust", 0.75)
        dt = compute_direct_trust(mc, cr, bc, self.cfg)
        it = compute_indirect_trust(recommendations or [], dt, self.cfg)
        combined, temporal = compute_dynamic_trust(prev, dt, it, self.cfg)
        rec = {
            "vehicle_id": vid,
            "cluster_id": self.cluster_id,
            "ch_id": self.ch_id,
            "direct_trust": dt,
            "indirect_trust": it,
            "combined_trust": combined,
            "temporal_trust": temporal,
            "trust_category": categorize_trust(temporal, self.cfg),
        }
        self._table[vid] = rec
        return rec

    def query_member_trust(
        self,
        requester_id: str,
        requester_role: str,
        requester_cluster_id: str,
        target_vehicle_id: str,
    ) -> Optional[Dict[str, float]]:
        """
        Enforce Trust Privacy Rule:
        - CH of this cluster can read all members of THIS cluster.
        - A member of this cluster can read ONLY its own trust score.
        - Any outside-cluster vehicle or foreign CH is denied.
        """
        req_id = str(requester_id)
        req_cl = str(requester_cluster_id)
        tgt_id = str(target_vehicle_id)

        if req_cl != self.cluster_id:
            return None
        if requester_role == "CH" and req_id == self.ch_id:
            return self._table.get(tgt_id)
        if requester_role == "MEMBER" and req_id == tgt_id and tgt_id in self._members:
            return self._table.get(tgt_id)
        return None

    def query_cluster_table(
        self,
        requester_id: str,
        requester_role: str,
        requester_cluster_id: str,
    ) -> Dict[str, Dict[str, float]]:
        if str(requester_cluster_id) != self.cluster_id:
            return {}
        if requester_role == "CH" and str(requester_id) == self.ch_id:
            return dict(self._table)
        if requester_role == "MEMBER" and str(requester_id) in self._table:
            return {str(requester_id): self._table[str(requester_id)]}
        return {}


def apply_dashboard_trust_privacy(
    df,
    viewer_role: str,
    viewer_cluster_id: str,
    viewer_vehicle_id: str = "",
):
    """
    Filter/redact a trust or vehicle DataFrame for dashboard/API queries.
    - 'System Auditor / CH View (Cluster-Scoped)': shows trust ONLY for viewer_cluster_id.
    - 'Member View': shows trust ONLY for viewer_vehicle_id inside viewer_cluster_id.
    - 'Outside Observer': redacts ALL private member trust scores!
    """
    if df is None or df.empty:
        return df
    out = df.copy()
    trust_cols = [c for c in ["temporal_trust", "direct_trust", "indirect_trust", "combined_trust", "trust_category"] if c in out.columns]

    if viewer_role == "Cluster Head":
        mask = out["cluster_id"].astype(str) == str(viewer_cluster_id)
    elif viewer_role == "Cluster Member":
        mask = (out["cluster_id"].astype(str) == str(viewer_cluster_id)) & (
            out["vehicle_id"].astype(str) == str(viewer_vehicle_id)
        )
    else:
        # Outside-cluster viewer: never expose private member trust scores
        mask = out["cluster_id"].astype(str) == "__NONE__"

    for col in trust_cols:
        if col == "trust_category":
            out.loc[~mask, col] = "Redacted (Private)"
        else:
            out.loc[~mask, col] = float("nan")
    return out
