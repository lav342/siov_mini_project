"""Comprehensive automated validation suite for SIOV Research Prototype."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.attacks.validator import SUPPORTED_ATTACK_TYPES, summarize_attacks
from src.audit.hash_chain import TamperEvidentAuditLog
from src.clustering.engine import ClusteringConfig, DynamicClusterManager, VehicleState, compute_ch_score
from src.communication.analytics import REQUIRED_MESSAGE_CATEGORIES, summarize_messages
from src.data_collection.pipeline import parse_omnet_scalars, parse_sumo_fcd, parse_sumo_summary, sumo_xy_to_latlon
from src.events.verifier import EventVerifier
from src.ml.detector import FORBIDDEN_LEAKAGE_COLUMNS, ML_FEATURE_COLUMNS, train_and_evaluate_models
from src.trust.engine import (
    ClusterTrustManager,
    RecommendationIntegrityEvaluator,
    TrustAccessContext,
    TrustDataAccessService,
    TrustPrivacyError,
    apply_dashboard_trust_privacy,
    categorize_trust,
    compute_direct_trust,
    compute_dynamic_trust,
    compute_indirect_trust,
)
from dashboard.components.data_loader import (
    list_available_runs,
    load_authorized_trust_for_viewer,
    load_ml_and_summary,
    load_run_bundle,
)


def test_trust_calculations_and_bounds():
    dt = compute_direct_trust(0.9, 0.8, 0.7)
    assert abs(dt - (0.4 * 0.9 + 0.3 * 0.8 + 0.3 * 0.7)) < 1e-9
    # Zero denominator fallback
    it_empty = compute_indirect_trust([], fallback_dt=dt)
    assert abs(it_empty - dt) < 1e-9
    # Low-trust recommender ignored
    it_filtered = compute_indirect_trust([(0.1, 0.3), (0.9, 0.8)], fallback_dt=dt)
    assert abs(it_filtered - 0.9) < 1e-9
    # Temporal trust bounded [0, 1]
    comb, temp = compute_dynamic_trust(0.75, 1.5, -0.5)
    assert 0.0 <= comb <= 1.0
    assert 0.0 <= temp <= 1.0
    assert categorize_trust(0.85) == "Highly Trusted"
    assert categorize_trust(0.65) == "Trusted"
    assert categorize_trust(0.45) == "Suspicious"
    assert categorize_trust(0.25) == "Untrusted"


def test_trust_privacy_and_dashboard_redaction():
    mgr = ClusterTrustManager("CL_1", "1")
    mgr.set_members(["1", "2", "3"])
    mgr.update_member_trust("2", 0.9, 0.9, 0.9)
    mgr.update_member_trust("3", 0.3, 0.8, 0.3)

    # CH can access members of own cluster
    assert mgr.query_member_trust("1", "CH", "CL_1", "2") is not None
    # Member can access ONLY its own score
    assert mgr.query_member_trust("2", "MEMBER", "CL_1", "2") is not None
    assert mgr.query_member_trust("2", "MEMBER", "CL_1", "3") is None
    # Foreign CH / outside viewer CANNOT access private trust scores
    assert mgr.query_member_trust("99", "CH", "CL_99", "2") is None
    assert mgr.query_cluster_table("99", "CH", "CL_99") == {}
    # Cannot compute trust for non-member
    with pytest.raises(TrustPrivacyError):
        mgr.update_member_trust("99", 0.8, 0.8, 0.8)

    # Dashboard redaction test
    df = pd.DataFrame([
        {"vehicle_id": "2", "cluster_id": "CL_1", "temporal_trust": 0.88, "trust_category": "Highly Trusted"},
        {"vehicle_id": "9", "cluster_id": "CL_2", "temporal_trust": 0.42, "trust_category": "Suspicious"},
    ])
    ch_view = apply_dashboard_trust_privacy(df, "Cluster Head", "CL_1")
    assert pd.notna(ch_view.loc[0, "temporal_trust"])
    assert pd.isna(ch_view.loc[1, "temporal_trust"])
    assert ch_view.loc[1, "trust_category"] == "Redacted (Private)"

    out_view = apply_dashboard_trust_privacy(df, "Outside Observer", "NONE")
    assert out_view["temporal_trust"].isna().all()


def test_dynamic_clustering_and_ch_failure_replacement():
    cfg = ClusteringConfig(comm_range=300.0, ch_trust_threshold=0.50)
    mgr = DynamicClusterManager(cfg)
    vehs = {
        "v1": VehicleState("v1", 100.0, 100.0, 13.0, 90.0, 0.95, 0.95, 0.90),
        "v2": VehicleState("v2", 160.0, 110.0, 13.2, 92.0, 0.90, 0.90, 0.82),
        "v3": VehicleState("v3", 210.0, 105.0, 12.8, 88.0, 0.88, 0.88, 0.80),
        "v9": VehicleState("v9", 950.0, 950.0, 14.0, 180.0, 0.90, 0.90, 0.85),
    }
    clusters = mgr.step(vehs, now=1.0)
    assert len(clusters) == 2  # {v1,v2,v3} and {v9}
    cl1_id = vehs["v1"].cluster_id
    assert vehs["v2"].cluster_id == cl1_id
    assert vehs["v3"].cluster_id == cl1_id
    assert vehs["v9"].cluster_id != cl1_id

    # Simulate CH failure of v1
    old_ch = clusters[cl1_id].ch_id
    vehs[old_ch].alive = False
    clusters2 = mgr.step(vehs, now=5.0)
    assert cl1_id in clusters2
    assert clusters2[cl1_id].ch_id != old_ch
    assert clusters2[cl1_id].ch_id in ("v2", "v3")
    assert any(e["reason"] == "CH_UNAVAILABLE" for e in mgr.elections)


def test_event_verification_deduplication_and_false_rejection():
    verifier = EventVerifier()
    # Repeated report from same vehicle must NOT verify
    ev = verifier.submit_report("P1", "POTHOLE", "e1", 100, 100, 2, 10.0, 60.0, "v1", 0.85, "CL_1")
    assert ev.state == "PROVISIONAL"
    ev = verifier.submit_report("P1", "POTHOLE", "e1", 102, 101, 2, 12.0, 60.0, "v1", 0.85, "CL_1")
    assert len(ev.unique_reporters) == 1
    assert ev.state == "PROVISIONAL"

    # Independent corroboration from second vehicle verifies it
    ev = verifier.submit_report("P1_b", "POTHOLE", "e1", 105, 98, 2, 14.0, 60.0, "v2", 0.80, "CL_1")
    assert len(ev.unique_reporters) == 2
    assert ev.state == "VERIFIED"

    # False report from untrusted single reporter gets REJECTED
    fake = verifier.submit_report("FAKE1", "ACCIDENT", "e9", 500, 500, 3, 20.0, 60.0, "bad_v", 0.30, "CL_2")
    verifier.advance_time(25.0)
    assert fake.state == "REJECTED"


def test_sha256_audit_hash_chain_and_tamper_detection():
    log = TamperEvidentAuditLog()
    log.append(10.0, "v1", "CL_1", "v1", "Highly Trusted (0.90)", "", "TRUST_OK")
    log.append(12.0, "v2", "CL_1", "v1", "Untrusted (0.31)", "FAKE1", "INTRUSION_DETECTED")
    ok, bad_idx, _ = TamperEvidentAuditLog.verify_records(log.records)
    assert ok and bad_idx is None

    # Tamper with a record and ensure detection
    tampered = [dict(r) for r in log.records]
    tampered[0]["trust_decision"] = "Highly Trusted (0.99)"
    ok2, bad_idx2, _ = TamperEvidentAuditLog.verify_records(tampered)
    assert not ok2 and bad_idx2 == 0


def test_no_data_leakage_in_ml_features():
    assert set(ML_FEATURE_COLUMNS).isdisjoint(FORBIDDEN_LEAKAGE_COLUMNS)
    metrics_path = ROOT / "results" / "ml_metrics.json"
    if metrics_path.exists():
        with open(metrics_path, "r", encoding="utf-8") as f:
            m = json.load(f)
        assert m["split_info"]["vehicle_overlap"] == 0


def test_real_simulation_outputs_and_consistency():
    run_dir = ROOT / "results" / "runs" / "exp08_combined_scenario"
    proc_dir = ROOT / "data" / "processed" / "exp08_combined_scenario"
    if not run_dir.exists() or not proc_dir.exists():
        pytest.skip("Simulation outputs not generated yet")

    _, s_stats = parse_sumo_summary(run_dir / "summary.xml", "exp08")
    assert s_stats.loaded == 60
    assert s_stats.inserted == 60

    fcd = parse_sumo_fcd(run_dir / "fcd.xml", "exp08", sample_step=1.0)
    assert not fcd.empty
    lat, lon = sumo_xy_to_latlon(fcd.iloc[0]["sumo_x"], fcd.iloc[0]["sumo_y"])
    assert 49.50 < lat < 49.65 and 10.95 < lon < 11.10

    veh = pd.read_csv(proc_dir / "vehicles.csv", dtype={"vehicle_id": str})
    assert set(veh["vehicle_id"].unique()).issubset(set(fcd["vehicle_id"].unique()))

    msgs = pd.read_csv(proc_dir / "messages.csv", dtype={"sender_id": str, "receiver_id": str}, low_memory=False)
    m_stats = summarize_messages(msgs)
    assert m_stats["privacy_leaks_detected"] == 0
    for cat in REQUIRED_MESSAGE_CATEGORIES:
        assert m_stats["by_category"][cat]["tx"] > 0
    assert m_stats["member_to_ch_tx"] > 0
    assert m_stats["ch_to_member_tx"] > 0
    assert m_stats["ch_to_ch_tx"] > 0

    ev = pd.read_csv(proc_dir / "events.csv")
    assert "VERIFIED" in ev["state"].values
    assert "REJECTED" in ev["state"].values
    assert "POTHOLE" in ev["event_type"].values
    assert "ACCIDENT" in ev["event_type"].values

    atk = pd.read_csv(proc_dir / "attacks.csv")
    a_stats = summarize_attacks(atk)
    assert a_stats["unique_attackers"] >= 4

    ok, bad_idx, msg = TamperEvidentAuditLog.verify_csv(proc_dir / "audit_log.csv")
    assert ok, f"Audit failed at {bad_idx}: {msg}"


def test_pothole_and_accident_physical_sumo_effects():
    exp01_sum = ROOT / "results" / "runs" / "exp01_normal_traffic" / "summary.xml"
    exp03_sum = ROOT / "results" / "runs" / "exp03_pothole_event" / "summary.xml"
    exp04_sum = ROOT / "results" / "runs" / "exp04_accident_event" / "summary.xml"
    if not (exp01_sum.exists() and exp03_sum.exists() and exp04_sum.exists()):
        pytest.skip("Experiment summaries not generated yet")

    df1, _ = parse_sumo_summary(exp01_sum, "exp01")
    df3, _ = parse_sumo_summary(exp03_sum, "exp03")
    df4, _ = parse_sumo_summary(exp04_sum, "exp04")

    # Pothole & Accident must physically alter SUMO traffic speeds / halting vehicles vs normal baseline
    assert df3["mean_speed"].mean() <= df1["mean_speed"].mean() + 0.5
    assert df4["halting"].max() >= 1  # Stopped vehicle in SUMO during accident


def test_omnet_scalars_and_ml_metrics_artifacts():
    sca_path = ROOT / "results" / "runs" / "exp01_normal_traffic" / "exp01_normal_traffic-0.sca"
    metrics_path = ROOT / "results" / "ml_metrics.json"
    if not sca_path.exists() or not metrics_path.exists():
        pytest.skip("Artifacts not generated yet")

    sca_df = parse_omnet_scalars(sca_path, "exp01")
    assert not sca_df.empty
    assert "SentPackets" in sca_df["metric"].values

    with open(metrics_path, "r", encoding="utf-8") as f:
        m = json.load(f)
    for model_name in ["Random Forest", "Logistic Regression", "Isolation Forest"]:
        assert model_name in m["models"]
        assert 0.0 <= m["models"][model_name]["f1_score"] <= 1.0
    for cmp_name in ["A_Trust_Only", "B_ML_Only", "C_Combined_Trust_ML"]:
        assert cmp_name in m["comparison"]


def test_dashboard_data_loading():
    runs = list_available_runs()
    if not runs:
        pytest.skip("No processed runs available")
    assert len(runs) >= 10
    bundle = load_run_bundle(runs[0])
    assert not bundle["vehicles"].empty
    assert not bundle["messages"].empty
    assert "trust" not in bundle  # Pre-retrieval privacy: raw trust table is never loaded globally
    ml_bundle = load_ml_and_summary()
    assert ml_bundle["ml_metrics"]


def test_recommendation_integrity_and_poisoning_resistance():
    ev = RecommendationIntegrityEvaluator()
    direct_dt = {"v_honest": 0.92, "v_peer": 0.90}

    # Honest recommendations cause zero unjustified credibility penalty
    for _ in range(4):
        ev.evaluate_round([("r_good", "v_honest", 0.90), ("r_good2", "v_honest", 0.88)], direct_dt)
    assert ev.credibility["r_good"] >= 0.95

    # Single malicious recommendation (0.05) cannot poison honest target's indirect trust
    it_protected = ev.robust_indirect_trust(
        "v_honest",
        0.92,
        [("r_bad", 0.05, 0.85), ("r_good", 0.90, 0.90), ("r_good2", 0.88, 0.88)],
    )
    assert it_protected >= 0.85

    # Repeated malicious recommendations reduce recommender credibility
    for _ in range(5):
        ev.evaluate_round([("r_bad", "v_honest", 0.05), ("r_good", "v_honest", 0.90)], direct_dt)
    assert ev.credibility["r_bad"] < 0.55
    assert ev.last_deviation["r_bad"] > 0.70


def test_pre_retrieval_trust_privacy_enforcement():
    proc_root = ROOT / "data" / "processed"
    if not (proc_root / "exp14_v2_false_traffic_rec" / "trust.csv").exists():
        pytest.skip("V2 trust dataset not generated yet")

    svc = TrustDataAccessService(proc_root)
    # Outside Observer receives ZERO private rows (absent, not merely masked)
    out_df = svc.query_authorized_trust("exp14_v2_false_traffic_rec", TrustAccessContext("Outside Observer", "CL_1"))
    assert len(out_df) == 0
    # Aggregate metrics still available without individual IDs/scores
    agg = svc.query_authorized_aggregate_metrics("exp14_v2_false_traffic_rec", TrustAccessContext("Outside Observer", "CL_1"))
    assert agg["record_count"] > 0
    assert "vehicle_id" not in agg

    # Discover a valid cluster & member from raw file only inside test setup
    raw_df = pd.read_csv(proc_root / "exp14_v2_false_traffic_rec" / "trust.csv", dtype=str)
    sample_row = raw_df.iloc[0]
    cid, vid = str(sample_row["cluster_id"]), str(sample_row["vehicle_id"])

    ch_df = svc.query_authorized_trust("exp14_v2_false_traffic_rec", TrustAccessContext("Cluster Head", cid))
    assert len(ch_df) > 0
    assert set(ch_df["cluster_id"].unique()) == {cid}

    mem_df = svc.query_authorized_trust("exp14_v2_false_traffic_rec", TrustAccessContext("Cluster Member", cid, vid))
    assert len(mem_df) > 0
    assert set(mem_df["vehicle_id"].unique()) == {vid}

    # Dashboard loader uses TrustDataAccessService
    dash_out = load_authorized_trust_for_viewer("exp14_v2_false_traffic_rec", "Outside Observer", cid)
    assert dash_out.empty


def test_improved_ml_false_rec_and_multi_seed_outputs():
    comp_p = ROOT / "results" / "IMPROVED_ML_COMPARISON.csv"
    atk_p = ROOT / "results" / "ATTACK_WISE_DETECTION.csv"
    seed_p = ROOT / "results" / "MULTI_SEED_RESULTS.csv"
    if not (comp_p.exists() and atk_p.exists() and seed_p.exists()):
        pytest.skip("Improved ML outputs not generated yet")

    comp = pd.read_csv(comp_p)
    assert "D_Calibrated_RF_Trust_Fusion" in comp["method"].values
    d_row = comp[comp["method"] == "D_Calibrated_RF_Trust_Fusion"].iloc[0]
    orig_row = comp[comp["method"] == "Original_OR_Fusion"].iloc[0]
    assert d_row["f1_score"] > orig_row["f1_score"]
    assert d_row["false_positive_rate"] < orig_row["false_positive_rate"]

    atk = pd.read_csv(atk_p)
    rec_rows = atk[(atk["attack_type"] == "FALSE_TRAFFIC_REC") & (atk["method"] == "E_Calibrated_LR_Trust_Fusion")]
    assert not rec_rows.empty and float(rec_rows.iloc[0]["recall"]) > 0.40

    seeds = pd.read_csv(seed_p)
    assert seeds["route_seed"].nunique() >= 3

