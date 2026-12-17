"""Cluster-based dynamic trust calculation, recommendation integrity, and pre-retrieval trust privacy."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from statistics import median
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd


@dataclass
class TrustConfig:
    w_mc: float = 0.40
    w_cr: float = 0.30
    w_bc: float = 0.30
    w_dt: float = 0.70
    w_it: float = 0.30
    alpha_temporal: float = 0.20  # T(t) = 0.8*T(t-1) + 0.2*COMBINED(t)
    rec_trust_min: float = 0.60
    rec_credibility_min: float = 0.55
    rec_deviation_threshold: float = 0.30
    extreme_mismatch_threshold: float = 0.35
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


class RecommendationIntegrityEvaluator:
    """
    Evaluates intra-cluster recommendation consistency against independently observed
    direct trust and peer consensus, updating recommender credibility while preventing
    a single malicious node from poisoning an honest target's indirect trust.
    """

    def __init__(self, cfg: Optional[TrustConfig] = None):
        self.cfg = cfg or TrustConfig()
        self.credibility: Dict[str, float] = {}
        self.inconsistent_counts: Dict[str, int] = {}
        self.last_deviation: Dict[str, float] = {}

    def evaluate_round(
        self,
        recommendations: List[Tuple[str, str, float]],  # (recommender_id, target_id, rec_dt)
        direct_trust_by_target: Dict[str, float],
    ) -> Dict[str, float]:
        """Update recommender credibility and deviation scores for this evaluation round."""
        by_target: Dict[str, List[float]] = {}
        by_recommender: Dict[str, List[Tuple[str, float]]] = {}
        for k_id, j_id, rec_dt in recommendations:
            by_target.setdefault(str(j_id), []).append(clamp01(rec_dt))
            by_recommender.setdefault(str(k_id), []).append((str(j_id), clamp01(rec_dt)))

        for k_id, items in by_recommender.items():
            devs = []
            for j_id, rec_dt in items:
                ch_dt = clamp01(direct_trust_by_target.get(j_id, 0.85))
                peers = by_target.get(j_id, [])
                if len(peers) >= 3:
                    ref_val = 0.5 * ch_dt + 0.5 * float(median(peers))
                else:
                    ref_val = ch_dt
                devs.append(abs(rec_dt - ref_val))

            mean_dev = sum(devs) / len(devs)
            self.last_deviation[k_id] = mean_dev
            prev_cred = self.credibility.get(k_id, 1.0)
            if mean_dev > self.cfg.rec_deviation_threshold:
                self.inconsistent_counts[k_id] = self.inconsistent_counts.get(k_id, 0) + 1
                inst = max(0.0, 1.0 - mean_dev)
                self.credibility[k_id] = clamp01(0.65 * prev_cred + 0.35 * inst)
            else:
                self.credibility[k_id] = clamp01(0.85 * prev_cred + 0.15 * 1.0)

        return dict(self.credibility)

    def robust_indirect_trust(
        self,
        target_id: str,
        target_direct_trust: float,
        recommendations: List[Tuple[str, float, float]],  # (recommender_id, rec_dt, t_ch_k)
    ) -> float:
        """
        Compute robust indirect trust for target_id, filtering out low-credibility
        recommenders and single uncorroborated extreme mismatches.
        """
        extreme_count = sum(
            1
            for _, rec_dt, _ in recommendations
            if abs(clamp01(rec_dt) - clamp01(target_direct_trust)) > self.cfg.extreme_mismatch_threshold
        )

        num = 0.0
        den = 0.0
        for k_id, rec_dt, t_ik in recommendations:
            k_cred = self.credibility.get(str(k_id), 1.0)
            if t_ik < self.cfg.rec_trust_min or k_cred < self.cfg.rec_credibility_min:
                continue
            if abs(clamp01(rec_dt) - clamp01(target_direct_trust)) > self.cfg.extreme_mismatch_threshold and extreme_count < 2:
                continue
            w = clamp01(t_ik) * clamp01(k_cred)
            num += clamp01(rec_dt) * w
            den += w

        if den <= 1e-9:
            return clamp01(target_direct_trust)
        return clamp01(num / den)


class TrustPrivacyError(PermissionError):
    """Raised when an unauthorized cross-cluster trust access is attempted."""


class ClusterTrustManager:
    """Maintains cluster-isolated trust tables and enforces the Trust Privacy Rule."""

    def __init__(self, cluster_id: str, ch_id: str, cfg: Optional[TrustConfig] = None):
        self.cluster_id = str(cluster_id)
        self.ch_id = str(ch_id)
        self.cfg = cfg or TrustConfig()
        self._members: set[str] = {str(ch_id)}
        self._table: Dict[str, Dict[str, object]] = {}
        self.rec_evaluator = RecommendationIntegrityEvaluator(self.cfg)

    def set_members(self, member_ids: List[str]) -> None:
        self._members = {str(m) for m in member_ids} | {self.ch_id}

    def update_member_trust(
        self,
        vehicle_id: str,
        mc: float,
        cr: float,
        bc: float,
        recommendations: Optional[List[Tuple[float, float]]] = None,
    ) -> Dict[str, object]:
        vid = str(vehicle_id)
        if vid not in self._members:
            raise TrustPrivacyError(
                f"Cluster {self.cluster_id} CH {self.ch_id} cannot compute trust for non-member {vid}"
            )
        prev = float(self._table.get(vid, {}).get("temporal_trust", 0.75))
        dt = compute_direct_trust(mc, cr, bc, self.cfg)
        it = compute_indirect_trust(recommendations or [], dt, self.cfg)
        combined, temporal = compute_dynamic_trust(prev, dt, it, self.cfg)
        rec: Dict[str, object] = {
            "vehicle_id": vid,
            "cluster_id": self.cluster_id,
            "ch_id": self.ch_id,
            "direct_trust": dt,
            "indirect_trust": it,
            "combined_trust": combined,
            "temporal_trust": temporal,
            "trust_category": categorize_trust(temporal, self.cfg),
            "rec_credibility": self.rec_evaluator.credibility.get(vid, 1.0),
            "rec_deviation": self.rec_evaluator.last_deviation.get(vid, 0.0),
        }
        self._table[vid] = rec
        return rec

    def query_member_trust(
        self,
        requester_id: str,
        requester_role: str,
        requester_cluster_id: str,
        target_vehicle_id: str,
    ) -> Optional[Dict[str, object]]:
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
    ) -> Dict[str, Dict[str, object]]:
        if str(requester_cluster_id) != self.cluster_id:
            return {}
        if requester_role == "CH" and str(requester_id) == self.ch_id:
            return dict(self._table)
        if requester_role == "MEMBER" and str(requester_id) in self._table:
            return {str(requester_id): self._table[str(requester_id)]}
        return {}


@dataclass(frozen=True)
class TrustAccessContext:
    """Authorization context checked BEFORE trust data retrieval."""
    viewer_role: str  # "Cluster Head" | "Cluster Member" | "Outside Observer"
    viewer_cluster_id: str
    viewer_vehicle_id: str = ""


class TrustDataAccessService:
    """
    Backend data-access gate enforcing trust authorization BEFORE returning records
    to callers, dashboards, or export endpoints. Unauthorized records are absent
    from returned DataFrames rather than merely masked at render time.
    """

    def __init__(self, processed_root: Path):
        self.processed_root = Path(processed_root)

    def _authorization_mask(self, df: pd.DataFrame, ctx: TrustAccessContext) -> pd.Series:
        if df.empty:
            return pd.Series([], dtype=bool)
        if ctx.viewer_role == "Cluster Head":
            return df["cluster_id"].astype(str) == str(ctx.viewer_cluster_id)
        if ctx.viewer_role == "Cluster Member":
            return (df["cluster_id"].astype(str) == str(ctx.viewer_cluster_id)) & (
                df["vehicle_id"].astype(str) == str(ctx.viewer_vehicle_id)
            )
        return pd.Series(False, index=df.index, dtype=bool)

    def query_authorized_trust(self, run_id: str, ctx: TrustAccessContext) -> pd.DataFrame:
        """
        Retrieve ONLY authorized trust rows for (run_id, ctx).
        Unauthorized rows are filtered out BEFORE return and are absent from the result.
        """
        p = self.processed_root / run_id / "trust.csv"
        if not p.exists():
            return pd.DataFrame()
        df = pd.read_csv(p, dtype={"vehicle_id": str, "ch_id": str, "cluster_id": str}, low_memory=False)
        if df.empty:
            return df
        mask = self._authorization_mask(df, ctx)
        return df.loc[mask].reset_index(drop=True)

    def query_authorized_vehicle_trust_map(
        self, run_id: str, sim_time: float, ctx: TrustAccessContext
    ) -> pd.DataFrame:
        """
        Return latest trust metrics up to sim_time ONLY for vehicles authorized by ctx.
        Unauthorized vehicles are absent from the returned table.
        """
        authorized = self.query_authorized_trust(run_id, ctx)
        if authorized.empty:
            return pd.DataFrame(
                columns=["vehicle_id", "temporal_trust", "direct_trust", "indirect_trust", "trust_category"]
            )
        upto = authorized[authorized["timestamp"] <= sim_time + 0.6].sort_values("timestamp")
        if upto.empty:
            return pd.DataFrame(
                columns=["vehicle_id", "temporal_trust", "direct_trust", "indirect_trust", "trust_category"]
            )
        cols = [
            c for c in ["vehicle_id", "temporal_trust", "direct_trust", "indirect_trust", "trust_category", "rec_credibility", "rec_deviation"]
            if c in upto.columns
        ]
        return upto.groupby("vehicle_id", as_index=False).last()[cols]

    def query_authorized_aggregate_metrics(self, run_id: str, ctx: TrustAccessContext) -> Dict[str, object]:
        """
        Return privacy-preserving research aggregate metrics. Individual private scores
        and vehicle IDs are never returned to unauthorized viewers.
        """
        p = self.processed_root / run_id / "trust.csv"
        if not p.exists():
            return {"authorized_scope": ctx.viewer_role, "record_count": 0}
        df = pd.read_csv(p, dtype={"vehicle_id": str, "ch_id": str, "cluster_id": str}, low_memory=False)
        if df.empty:
            return {"authorized_scope": ctx.viewer_role, "record_count": 0}

        if ctx.viewer_role in ("Cluster Head", "Cluster Member"):
            scoped = df.loc[self._authorization_mask(df, ctx)]
        else:
            # Outside Observer receives ONLY system-wide non-identifying aggregates
            scoped = df

        if scoped.empty:
            return {"authorized_scope": ctx.viewer_role, "record_count": 0}

        return {
            "authorized_scope": ctx.viewer_role,
            "record_count": int(len(scoped)),
            "mean_temporal_trust": round(float(scoped["temporal_trust"].mean()), 4),
            "min_temporal_trust": round(float(scoped["temporal_trust"].min()), 4),
            "category_counts": {str(k): int(v) for k, v in scoped["trust_category"].value_counts().items()},
        }


def apply_dashboard_trust_privacy(
    df: pd.DataFrame,
    viewer_role: str,
    viewer_cluster_id: str,
    viewer_vehicle_id: str = "",
) -> pd.DataFrame:
    """
    Enforce trust privacy filtering by removing/redacting unauthorized trust scores
    (kept for backward compatibility with snapshot DataFrame checks).
    """
    if df is None or df.empty:
        return df
    out = df.copy()
    trust_cols = [
        c for c in ["temporal_trust", "direct_trust", "indirect_trust", "combined_trust", "trust_category", "rec_credibility", "rec_deviation"]
        if c in out.columns
    ]

    if viewer_role == "Cluster Head":
        mask = out["cluster_id"].astype(str) == str(viewer_cluster_id)
    elif viewer_role == "Cluster Member":
        mask = (out["cluster_id"].astype(str) == str(viewer_cluster_id)) & (
            out["vehicle_id"].astype(str) == str(viewer_vehicle_id)
        )
    else:
        mask = out["cluster_id"].astype(str) == "__NONE__"

    for col in trust_cols:
        if col == "trust_category":
            out.loc[~mask, col] = "Redacted (Private)"
        else:
            out.loc[~mask, col] = float("nan")
    return out
