# Software Testing Documentation (Adapted IEEE 829)

**Project:** Enhancing Vehicular Network Reliability Through Dynamic Trust Evaluation (Cluster-Based Trust-Aware S-IoV with ML Intrusion Detection & Verified Road Event Dissemination)  
**Document Type:** Master Software Test Plan, Test Design, and Requirements Traceability Documentation  
**Standard Reference:** Adapted IEEE Std 829-2008 (Software and System Test Documentation)  
**Repository Workspace:** `siov-research`  
**Document Status:** Draft for Academic Evaluation (Static Codebase Analysis — Test Execution Pending)  

---

## Table of Contents

1. [Test Plan Identifier](#1-test-plan-identifier)
2. [Introduction](#2-introduction)
3. [Test Items](#3-test-items)
4. [Features to Be Tested](#4-features-to-be-tested)
5. [Features Not to Be Tested](#5-features-not-to-be-tested)
6. [Testing Approach](#6-testing-approach)
7. [Item Pass/Fail Criteria](#7-item-passfail-criteria)
8. [Suspension and Resumption Criteria](#8-suspension-and-resumption-criteria)
9. [Test Deliverables](#9-test-deliverables)
10. [Testing Tasks](#10-testing-tasks)
11. [Environmental Needs](#11-environmental-needs)
12. [Responsibilities](#12-responsibilities)
13. [Staffing and Training Needs](#13-staffing-and-training-needs)
14. [Testing Schedule](#14-testing-schedule)
15. [Risks and Contingencies](#15-risks-and-contingencies)
16. [Detailed Sample Test Cases](#16-detailed-sample-test-cases)
17. [Defect Severity Levels](#17-defect-severity-levels)
18. [Requirements Traceability Matrix (RTM)](#18-requirements-traceability-matrix-rtm)

---

## 1. Test Plan Identifier

| Attribute | Value |
|---|---|
| **Test Plan ID** | `STP-SIOV-2026-001` |
| **Version** | `1.0.0` |
| **Target System** | S-IoV Dynamic Trust, ML Intrusion Detection, Verified Road Event Dissemination & SOC Dashboard |
| **Configuration Scope** | Coupled OMNeT++ 6.3.0 / Veins 5.3.1 / INET 4.6.0 / SUMO 1.22.0 (`libsiov.so`), Python Analytics & ML Pipeline (`src/`), and 9-Page Streamlit SOC Dashboard (`dashboard/`) |
| **Baseline Covered** | Experiments `exp01_normal_traffic`–`exp10_trust_ml_benchmark` (V1) and `exp11_v2_normal_traffic`–`exp25_s303_false_rec` (V2 Multi-Seed) |
| **Author / Prepared By** | `[Student / Team Member Name(s)]` |
| **Academic Course / Institution** | `[Course Code & Name] — [Academic Institution Name]` |
| **Review / Approval Authority** | `[Faculty Advisor / Course Instructor Name]` |
| **Effective Date** | `2026-12-13` |
| **Supersedes** | None (Initial consolidated IEEE 829 Software Testing Documentation) |

---

## 2. Introduction

### 2.1 Purpose

The purpose of this Software Test Plan (`STP-SIOV-2026-001`) is to define a complete, traceable, and verifiable testing strategy for the **S-IoV (Social/Smart Internet of Vehicles) Research Prototype**. It establishes the scope, test items, functional and non-functional verification criteria, test methodologies, environment requirements, responsibilities, risk mitigations, concrete test cases, defect taxonomy, and end-to-end Requirements Traceability Matrix (RTM) derived strictly from the repository's actual C++, Python, simulation configuration, and dashboard implementations.

### 2.2 Project Overview

The `siov-research` repository implements a full-stack vehicular cybersecurity, dynamic trust evaluation, and road-hazard dissemination prototype over the **Erlangen, Germany** road network (`erlangen.net.xml`). The architecture spans three integrated tiers:

1. **Coupled Vehicular Simulation Layer (`simulation/`)**:
   - Couples **SUMO 1.22.0** (60 vehicles, `0.1s` SUMO step length, `200s` horizon) via TraCI (`veins_launchd`) with **OMNeT++ 6.3.0 / Veins 5.3.1** IEEE 802.11p DSRC wireless networking (`6 Mbps`, `20 mW`, `SimpleObstacleShadowing`).
   - Implements custom C++ modules compiled into `libsiov.so`: `SIOVVehicleApp` (mobility-aware dynamic clustering, Cluster Head election, intra-cluster trust computation, recommendation-integrity evaluation, physical hazard interaction, and 6-type attack injection), `SIOVRsuApp` (RSU alert forwarding), `SIOVCoordinator` (scenario configuration, physical hazard & failure orchestration, and per-run CSV/JSON telemetry logging), and `SIOVMessage` (9-category V2X packet definition).
   - Provides 25 configured experiments (`exp01`–`exp25`) in `simulation/scenarios/erlangen/omnetpp.ini` across four independent SUMO route seeds (`42`, `101`, `203`, `303`).
2. **Python Research, Analytics & ML Pipeline (`src/`)**:
   - **Data Collection (`src/data_collection/pipeline.py`)**: Parses SUMO `summary.xml`, `fcd.xml`, OMNeT++ `.sca` scalars, and coordinator CSVs; projects UTM Zone 32N coordinates to WGS84 (`EPSG:4326`); verifies vehicle ID consistency; and exports run-tagged datasets under `data/processed/<run_id>/`.
   - **Clustering (`src/clustering/engine.py`)**: Standalone Python state machine (`DynamicClusterManager`) mirroring multi-factor suitability, hysteresis, and CH failure re-election.
   - **Trust & Privacy (`src/trust/engine.py`)**: Computes Direct Trust (`DT`), Indirect Trust (`IT`), Temporal Trust (`T(t)`), `RecommendationIntegrityEvaluator`, `ClusterTrustManager`, and pre-retrieval authorization (`TrustDataAccessService` + `TrustAccessContext` + legacy `apply_dashboard_trust_privacy`).
   - **Event Verification (`src/events/verifier.py`)**: Corroboration engine (`EventVerifier`) enforcing unique-reporter deduplication, weighted trust support, and `PROVISIONAL` → `VERIFIED` / `REJECTED` transitions.
   - **Communication & Attack Analytics (`src/communication/analytics.py`, `src/attacks/validator.py`)**: Summarizes 9 V2X message categories, checks for `TRUST_FEEDBACK` privacy leaks, and summarizes 6 attack categories.
   - **Leakage-Free ML Intrusion Detection (`src/ml/detector.py`, `src/ml/improved_detector.py`)**: Trains Random Forest, Logistic Regression, Isolation Forest (V1), and isotonically/sigmoid-calibrated Trust+ML fusion models (V2) using vehicle-wise `GroupShuffleSplit` (`vehicle_overlap == 0`) and strict `FORBIDDEN_LEAKAGE_COLUMNS` exclusion.
   - **Tamper-Evident Audit (`src/audit/hash_chain.py`)**: Builds and verifies an append-only SHA-256 hash-chained local audit ledger (`TamperEvidentAuditLog`).
   - **Orchestrators (`src/run_pipeline.py`, `src/run_improved_pipeline.py`)**: End-to-end processing, ML training/evaluation, audit logging, and Matplotlib plot generation.
3. **9-Page Dark SOC Streamlit Dashboard (`dashboard/`)**:
   - Interactive Cybersecurity Operations Centre (`dashboard/app.py`, `dashboard/pages_impl.py`, `dashboard/components/data_loader.py`, `dashboard/components/theme.py`) offering **Page 0 (`0. Live Simulation`)** for live/raw run CSV tail monitoring with partial-write safety and real-time `rf_calibrated_v2.joblib` risk scoring, alongside **Pages 1–8** for replay, MapLibre/Plotly Erlangen road-geometry visualization, cluster analytics, privacy-scoped trust inspection, road event/cyber timelines, 802.11p communication metrics, ML benchmark results, and SHA-256 audit log verification.

### 2.3 Scope

This test plan covers static and dynamic verification requirements across all implemented software components in `simulation/src/`, `simulation/scenarios/erlangen/`, `src/`, `dashboard/`, and `tests/`:

- **In Scope**:
  - C++ simulation logic (`SIOVVehicleApp`, `SIOVCoordinator`, `SIOVRsuApp`, `SIOVMessage`) and `.ini`/`.ned`/`.rou.xml` scenario integrity.
  - All 8 Python domain packages under `src/` and both pipeline entry points (`run_pipeline.py`, `run_improved_pipeline.py`).
  - Pre-retrieval trust privacy enforcement (`ClusterTrustManager`, `TrustDataAccessService`, `load_authorized_*`, `load_live_snapshot_bundle`) and anti-leakage ML constraints (`GroupShuffleSplit`, `FORBIDDEN_LEAKAGE_COLUMNS`).
  - Data integrity, coordinate projection (`UTM32 -> WGS84`), SHA-256 hash-chain tamper detection, and live partial-CSV safety.
  - All 9 Streamlit SOC dashboard pages and UI rendering compatibility (`streamlit.testing.v1.AppTest`).
  - Existing automated test suites (`tests/test_siov_framework.py` and `tests/test_live_monitoring.py`) plus additional recommended boundary, negative, integration, and error-handling test cases.
- **Out of Scope**:
  - Internal correctness of third-party engines (`OMNeT++`, `Veins`, `INET`, `SUMO`, `scikit-learn`, `pandas`, `streamlit`, `pyproj`).
  - Hardware-in-the-loop (HIL), real OBU/RSU radio hardware, or real-world field V2X testing.
  - Distributed consensus/blockchain protocols (the system explicitly implements a local SHA-256 hash chain, not a distributed ledger).
  - Non-Erlangen road maps or live network socket streaming from `opp_run` (not implemented in current architecture).

### 2.4 References

| Ref ID | Document / Artifact | Repository Path |
|---|---|---|
| `REF-01` | Project Overview & Run Commands | [README.md](file:///c:/Users/dalav/siov-research/README.md) |
| `REF-02` | System Architecture & Privacy/ML Design | [ARCHITECTURE.md](file:///c:/Users/dalav/siov-research/ARCHITECTURE.md) |
| `REF-03` | Known Limitations & Honest Gaps | [KNOWN_LIMITATIONS.md](file:///c:/Users/dalav/siov-research/KNOWN_LIMITATIONS.md) |
| `REF-04` | Trust Privacy Validation Report | [PRIVACY_VALIDATION_REPORT.md](file:///c:/Users/dalav/siov-research/PRIVACY_VALIDATION_REPORT.md) |
| `REF-05` | Final V2 Improvement & Multi-Seed Report | [FINAL_IMPROVEMENT_REPORT.md](file:///c:/Users/dalav/siov-research/FINAL_IMPROVEMENT_REPORT.md) |
| `REF-06` | Session Resume Checkpoint | [SESSION_RESUME_STATUS.md](file:///c:/Users/dalav/siov-research/SESSION_RESUME_STATUS.md) |
| `REF-07` | Core Automated Framework Test Suite | [tests/test_siov_framework.py](file:///c:/Users/dalav/siov-research/tests/test_siov_framework.py) |
| `REF-08` | Live Monitoring & 9-Page Dashboard Test Suite | [tests/test_live_monitoring.py](file:///c:/Users/dalav/siov-research/tests/test_live_monitoring.py) |
| `REF-09` | Python Dependencies Specification | [requirements.txt](file:///c:/Users/dalav/siov-research/requirements.txt) |
| `REF-10` | Standard IEEE Std 829-2008 | IEEE Standard for Software and System Test Documentation (Adapted 18-Section Academic Template) |

### 2.5 Definitions and Acronyms

| Term / Acronym | Definition |
|---|---|
| **S-IoV** | Social / Smart Internet of Vehicles |
| **CH** | Cluster Head — elected vehicle coordinating intra-cluster trust, event corroboration, and inter-cluster alerts |
| **RSU** | Roadside Unit (`SIOVRsuApp`) — static infrastructure relay forwarding `VERIFIED_EVENT_ALERT` frames |
| **DT / IT / BC / CR / MC** | Direct Trust / Indirect Trust / Behavioural Consistency / Communication Reliability / Message Consistency |
| **FCD** | Floating Car Data (`fcd.xml`) exported by SUMO at each simulation step |
| **TraCI** | Traffic Control Interface coupling SUMO mobility and OMNeT++/Veins via `veins_launchd` |
| **PDR** | Packet Delivery Ratio (`rx_count / max(1, tx_count + rx_count)`) |
| **GroupShuffleSplit** | Scikit-learn splitter grouping rows by `vehicle_id` to guarantee zero vehicle overlap across Train/Val/Test |
| **SOC** | Cybersecurity Operations Centre (9-page dark-themed Streamlit web dashboard) |
| **RTM** | Requirements Traceability Matrix |
| **FPR / F1 / ROC-AUC / PR-AUC** | False Positive Rate / Harmonic mean of Precision & Recall / Area Under ROC Curve / Precision-Recall AUC |

---

## 3. Test Items

The following table catalogs all concrete software modules, configuration items, and data/model artifacts subject to verification, along with their current implementation status observed in the repository.

| Item ID | Module / Component Name | Repository Path | Version / Variant | Implementation Status |
|---|---|---|---|---|
| `MOD-01` | C++ Vehicle Application Layer | [SIOVVehicleApp.h](file:///c:/Users/dalav/siov-research/simulation/src/SIOVVehicleApp.h), [SIOVVehicleApp.cc](file:///c:/Users/dalav/siov-research/simulation/src/SIOVVehicleApp.cc), [SIOVVehicleApp.ned](file:///c:/Users/dalav/siov-research/simulation/src/SIOVVehicleApp.ned) | V2 (`libsiov.so`) | Implemented |
| `MOD-02` | C++ Simulation Coordinator & Logger | [SIOVCoordinator.h](file:///c:/Users/dalav/siov-research/simulation/src/SIOVCoordinator.h), [SIOVCoordinator.cc](file:///c:/Users/dalav/siov-research/simulation/src/SIOVCoordinator.cc), [SIOVCoordinator.ned](file:///c:/Users/dalav/siov-research/simulation/src/SIOVCoordinator.ned) | V2 (`15-col trust CSV`, `live_status.json`) | Implemented (writes global observer `trust_decisions.csv` for offline research) |
| `MOD-03` | C++ RSU Relay Application | [SIOVRsuApp.h](file:///c:/Users/dalav/siov-research/simulation/src/SIOVRsuApp.h), [SIOVRsuApp.cc](file:///c:/Users/dalav/siov-research/simulation/src/SIOVRsuApp.cc), [SIOVRsuApp.ned](file:///c:/Users/dalav/siov-research/simulation/src/SIOVRsuApp.ned) | V1 | Partially Complete (forwards `VERIFIED_EVENT_ALERT`, omits `coordinator->logMessage` TX logging) |
| `MOD-04` | V2X Message Schema & Scenarios | [SIOVMessage.msg](file:///c:/Users/dalav/siov-research/simulation/src/SIOVMessage.msg), [omnetpp.ini](file:///c:/Users/dalav/siov-research/simulation/scenarios/erlangen/omnetpp.ini), [SIOVErlangenScenario.ned](file:///c:/Users/dalav/siov-research/simulation/scenarios/erlangen/SIOVErlangenScenario.ned), [run_sim.sh](file:///c:/Users/dalav/siov-research/simulation/run_sim.sh) | `exp01`–`exp25` | Implemented (`erlangen_60_s202` unused due to known SUMO collision; seed `101` has 1 collision/teleport) |
| `MOD-05` | Data Collection & Projection Pipeline | [src/data_collection/pipeline.py](file:///c:/Users/dalav/siov-research/src/data_collection/pipeline.py) | V1/V2 compatible | Implemented |
| `MOD-06` | Dynamic Clustering Engine (Python) | [src/clustering/engine.py](file:///c:/Users/dalav/siov-research/src/clustering/engine.py) | V1 | Implemented (standalone Python model mirroring C++ clustering) |
| `MOD-07` | Dynamic Trust, Rec Integrity & Privacy | [src/trust/engine.py](file:///c:/Users/dalav/siov-research/src/trust/engine.py) | V2 (with `TrustDataAccessService`) | Implemented (CH self-trust not evaluated; static prior `0.78` used downstream) |
| `MOD-08` | Evidence-Based Event Verification | [src/events/verifier.py](file:///c:/Users/dalav/siov-research/src/events/verifier.py) | V1 | Implemented |
| `MOD-09` | Communication & Attack Analytics | [src/communication/analytics.py](file:///c:/Users/dalav/siov-research/src/communication/analytics.py), [src/attacks/validator.py](file:///c:/Users/dalav/siov-research/src/attacks/validator.py) | V1 | Implemented |
| `MOD-10` | V1 & V2 ML Intrusion Detectors | [src/ml/detector.py](file:///c:/Users/dalav/siov-research/src/ml/detector.py), [src/ml/improved_detector.py](file:///c:/Users/dalav/siov-research/src/ml/improved_detector.py) | V1 (12 feat) & V2 (14 feat) | Implemented (`FALSE_POTHOLE` held-out test recall remains `0.0%` in V2) |
| `MOD-11` | SHA-256 Tamper-Evident Audit Ledger | [src/audit/hash_chain.py](file:///c:/Users/dalav/siov-research/src/audit/hash_chain.py) | V1 | Implemented |
| `MOD-12` | End-to-End Pipeline Orchestrators | [src/run_pipeline.py](file:///c:/Users/dalav/siov-research/src/run_pipeline.py), [src/run_improved_pipeline.py](file:///c:/Users/dalav/siov-research/src/run_improved_pipeline.py) | V1 & V2 | Implemented |
| `MOD-13` | 9-Page Streamlit SOC Dashboard & Data Loader | [dashboard/app.py](file:///c:/Users/dalav/siov-research/dashboard/app.py), [dashboard/components/data_loader.py](file:///c:/Users/dalav/siov-research/dashboard/components/data_loader.py), [dashboard/components/theme.py](file:///c:/Users/dalav/siov-research/dashboard/components/theme.py), [dashboard/pages_impl.py](file:///c:/Users/dalav/siov-research/dashboard/pages_impl.py) | V2 (9 pages including Live Monitor) | Partially Complete (CSV tail polling instead of socket streaming; live ML uses static defaults for `message_frequency=2.0`, `behaviour_change=0.0`; `dashboard/pages/` and `dashboard/assets/` directories empty) |

---

## 4. Features to Be Tested

Each functional and non-functional requirement (`REQ-01`–`REQ-18`) maps directly to an implemented feature (`FEAT-01`–`FEAT-18`) verified by the test plan.

| Req ID | Feature ID | Feature Name | Target Module(s) | Testing Focus (Functional / Non-Functional) |
|---|---|---|---|---|
| `REQ-01` | `FEAT-01` | Coupled 60-Vehicle Erlangen Mobility & 802.11p Telemetry | `MOD-01`, `MOD-02`, `MOD-04`, `MOD-05` | Functional & Integrity: 60/60 loaded/inserted vehicles, `0` collisions/teleports (seeds 42, 203, 303), FCD/telemetry vehicle ID overlap, `UTM32 -> WGS84` lat/lon bounds (`49.50 < lat < 49.65`, `10.95 < lon < 11.10`) |
| `REQ-02` | `FEAT-02` | Multi-Factor Dynamic Clustering & CH Election | `MOD-01`, `MOD-06` | Functional & Boundary: `comm_range` (`400m` / `280m`), `max_cluster_size=12`, CH suitability formula (`0.30*N + 0.25*LQ + 0.25*MS + 0.20*T`), `clusterHysteresis=0.15`, `minClusterResidence=5.0s`, `chHysteresis=0.12`, `minLeadershipTime=6.0s` |
| `REQ-03` | `FEAT-03` | CH Failure Detection, Cluster Merge & Re-Election | `MOD-01`, `MOD-02`, `MOD-06` | Functional & Fault Tolerance: `isVehicleFailedCH()` silence window (`exp09_ch_failure`), neighbor timeout (`3.5s`), member re-election (`CH_UNAVAILABLE`, `CH_LOW_TRUST`, `CH_CLUSTER_MERGE`, `HYSTERESIS_HANDOFF`), singleton cluster dissolution |
| `REQ-04` | `FEAT-04` | Direct, Indirect & Temporal Trust Evaluation | `MOD-01`, `MOD-07` | Functional & Boundary: `DT = 0.4*MC + 0.3*CR + 0.3*BC`, `IT` filtering (`t_ik >= 0.60`) with zero-denominator fallback to `DT`, `T(t) = 0.8*T(t-1) + 0.2*(0.7*DT + 0.3*IT)` clamped to `[0.0, 1.0]`, trust categories (`>=0.80`, `>=0.60`, `>=0.40`, `<0.40`) |
| `REQ-05` | `FEAT-05` | Recommendation Integrity & Poisoning Resistance | `MOD-01`, `MOD-07` | Security & Functional: `RecommendationIntegrityEvaluator` (`mean_dev > 0.30` credibility decay, `inconsistentRecCount >= 2 & recCredibility < 0.70` penalty in `BC`, single extreme mismatch `> 0.35` exclusion in `IT`) |
| `REQ-06` | `FEAT-06` | Cluster-Restricted Trust Privacy & Pre-Retrieval Access Control | `MOD-01`, `MOD-07`, `MOD-13` | Security & Authorization: `ClusterTrustManager` (`TrustPrivacyError` on non-member update), `TrustDataAccessService` (`Cluster Head`, `Cluster Member`, `Outside Observer` absent rows), `VERIFIED_EVENT_ALERT` (`trustFeedbackScore = -1.0`), `TRUST_FEEDBACK` never broadcast to `ALL`/`ALL_CHS` |
| `REQ-07` | `FEAT-07` | 9-Category IEEE 802.11p Communication & RSU Relay | `MOD-01`, `MOD-03`, `MOD-04`, `MOD-09` | Functional & Performance: All 9 `SIOVMsgCategory` types transmitted/logged (`TX` & `RX`), `mean_delay_ms`, MAC scalar parsing (`SentPackets`, `TotalLostPackets`), RSU deduplicated `VERIFIED_EVENT_ALERT` forwarding |
| `REQ-08` | `FEAT-08` | Physical SUMO Pothole & Accident Interaction + Rerouting | `MOD-01`, `MOD-02`, `MOD-04` | Functional & Integration: Pothole (`4319352#1`) deceleration (`slowDown`/`setMaxSpeed(4.5)`) & `POTHOLE` reporting; Accident (`30350450#1`) stoppage (`setSpeed(0.0)`), halting effect in `summary.xml`, and `changeRoute()` on verified accident |
| `REQ-09` | `FEAT-09` | Evidence-Based Road Event Verification & Deduplication | `MOD-01`, `MOD-08` | Functional & Boundary: Spatial match (`<= 120.0m`), temporal match (`<= 30.0s` Python / `<= expiryTime` C++), same-reporter deduplication, `VERIFIED` (`unique_reporters >= 2` and `weighted_support >= 1.15`), `REJECTED` (`weighted_support < 0.45` at `>= 4s` or single report timeout `>= 10s`) |
| `REQ-10` | `FEAT-10` | 6-Type Cyberattack Injection & Duty-Cycle Modeling | `MOD-01`, `MOD-02`, `MOD-09` | Functional: `parseAttacks()` parsing `id:type:start:end`, active attack behavior for `FALSE_SPEED` (`+16.5 m/s`), `ON_OFF` (`30s` cycle, `0.5` duty ratio), `FALSE_ROAD_EVENT`, `FALSE_ACCIDENT`, `FALSE_POTHOLE`, `FALSE_TRAFFIC_REC` (`0.05` rec) |
| `REQ-11` | `FEAT-11` | Leakage-Free ML Feature Engineering & Group-Wise Splitting | `MOD-10`, `MOD-12` | Functional & ML Integrity: Strict disjoint check against `FORBIDDEN_LEAKAGE_COLUMNS`, `GroupShuffleSplit` (`vehicle_overlap == 0`), 2-way V1 split (12 features) and 3-way V2 split (14 features, all 6 attacks in test set) |
| `REQ-12` | `FEAT-12` | Calibrated Trust+ML Fusion, Validation Tuning & Multi-Seed Eval | `MOD-10`, `MOD-12` | Functional & Performance: 3-fold CV probability calibration (`isotonic` RF, `sigmoid` LR) inside Train only, validation-only threshold tuning (`Validation FPR <= 0.015`), 8-method comparison, bootstrap 95% F1 CI, multi-seed evaluation (`42`, `101`, `203`, `303`) |
| `REQ-13` | `FEAT-13` | Tamper-Evident SHA-256 Hash-Chained Audit Ledger | `MOD-11`, `MOD-12` | Security & Integrity: Genesis hash (`"0"*64`), deterministic canonical JSON SHA-256 chaining (`prev_hash -> current_hash`), chronological merge of trust/election/event/ML logs, `verify_records`/`verify_csv` tamper localization (`first_bad_index`) |
| `REQ-14` | `FEAT-14` | End-to-End Pipeline Export & Research Plot Generation | `MOD-05`, `MOD-12` | Integration: `run_pipeline.py` and `run_improved_pipeline.py` producing run-tagged CSVs, `run_metadata.json`, `experiment_summary.csv`, `v2_experiment_summary.csv`, `audit_verification.json`, `.joblib` models, and PNG plots |
| `REQ-15` | `FEAT-15` | Live Simulation CSV Tail Monitoring & Partial-Write Safety | `MOD-02`, `MOD-13` | Reliability & Error-Handling: `safe_read_live_csv()` trimming incomplete trailing lines lacking `\n`, `tail_bytes` seeking for large `messages.csv`, `get_live_run_status()` detecting `RUNNING` / `STALLED / STOPPED` / `STOPPED` |
| `REQ-16` | `FEAT-16` | 9-Page Dark SOC Streamlit Dashboard & Replay Compatibility | `MOD-13` | Functional & UI: Rendering all 9 sidebar pages (`0. Live Simulation` through `8. Audit & System Logs`) without runtime exceptions, Erlangen road geometry loading, role/cluster/vehicle scope selectors |
| `REQ-17` | `FEAT-17` | Live ML Inference & Privacy-Preserving Snapshot Enrichment | `MOD-13` | Integration & Security: `load_live_snapshot_bundle()` running `rf_calibrated_v2.joblib` (`0.95*p_rf + 0.05*(1-T) >= 0.31`) or heuristic fallback without leaking private trust columns to `Outside Observer` |
| `REQ-18` | `FEAT-18` | Non-Functional Performance, Latency & Memory Safety | `MOD-05`, `MOD-10`, `MOD-13` | Non-Functional: Streaming `ET.iterparse` (`elem.clear()`) for large `fcd.xml`, `250 KB` tail limit for live `messages.csv`, detection latency calculation (`_compute_detection_latency`), Streamlit `@st.cache_data` caching |

---

## 5. Features Not to Be Tested

The following items are explicitly excluded from testing in this plan based on repository scope and documented architectural boundaries (`KNOWN_LIMITATIONS.md`, `PRIVACY_VALIDATION_REPORT.md`):

1. **Third-Party Simulator & Library Internals**: Internal physics, wireless propagation, and solver correctness of `OMNeT++ 6.3.0`, `Veins 5.3.1` (`DemoBaseApplLayer`, `Mac1609_4`, `PhyLayer80211p`), `INET 4.6.0`, `SUMO 1.22.0`, `scikit-learn`, `pandas`, `pyproj`, and `streamlit` core rendering.
2. **Real-Time Network Socket / gRPC Streaming**: The dashboard (`dashboard/app.py`) monitors flushed CSVs (`results/runs/<run_id>/`) and replays processed datasets (`data/processed/<run_id>/`); socket-based streaming from `opp_run` is not implemented.
3. **Distributed Blockchain Consensus / Smart Contracts**: The audit module (`src/audit/hash_chain.py`) is explicitly a local tamper-evident SHA-256 hash chain, not a Byzantine fault-tolerant or distributed blockchain network.
4. **Physical Vehicle Mechanical Damage**: Potholes physically reduce SUMO vehicle speed (`slowDown`/`setMaxSpeed(4.5)`), but suspension, tire, or structural vehicle damage is not modeled.
5. **Cross-City Geographic Transfer**: All traffic routes and road geometries target Erlangen, Germany (`erlangen.net.xml`); transferability to other cities (e.g., Manhattan, Luxembourg) is unimplemented.
6. **Production Multi-Tenant Database & Auth Server**: No external SQL/NoSQL database or OAuth/JWT authentication server exists; persistence relies on CSV/JSON/XML/Joblib artifacts, and authorization uses `TrustAccessContext` in-process.
7. **Unused Placeholder Directories**: Empty directories `dashboard/assets/`, `dashboard/pages/`, and `simulation/configs/` (plus archived snapshots under `simulation/backup/`) are excluded from active testing.
8. **Deprecated Invalid Route Seed `202`**: `erlangen_60_s202.rou.xml` is documented in `SESSION_RESUME_STATUS.md` as invalid due to a SUMO collision at `t=31.0s` and is excluded from the benchmark suite.

---

## 6. Testing Approach

### 6.1 Unit Testing

- **Scope**: Individual Python functions, mathematical formulas, state machines, and data structures tested in isolation using `pytest` and synthetic/tmp fixtures (`tmp_path`).
- **Targets**:
  - `src/trust/engine.py`: `compute_direct_trust()`, `compute_indirect_trust()` (including zero-denominator fallback and `<0.60` filtering), `compute_dynamic_trust()` clamping, `categorize_trust()`, `RecommendationIntegrityEvaluator`, `ClusterTrustManager` (`TrustPrivacyError` and role queries), `apply_dashboard_trust_privacy()`.
  - `src/clustering/engine.py`: `angle_diff_deg()`, `compute_ch_score()`, `compute_suitability()` (`> comm_range` and `>= max_cluster_size` bounds), `DynamicClusterManager.step()` formation, hysteresis, and CH failure replacement.
  - `src/events/verifier.py`: `EventVerifier.submit_report()`, `advance_time()`, spatial/temporal matching, single-reporter deduplication, `VERIFIED`/`REJECTED` state transitions.
  - `src/audit/hash_chain.py`: `compute_record_hash()`, `TamperEvidentAuditLog.append()`, `verify_records()`, `verify_dataframe()` (handling `NaN` / integer floats), `verify_csv()`.
  - `src/data_collection/pipeline.py`: `sumo_xy_to_latlon()`, `parse_sumo_summary()`, `parse_sumo_fcd()`, `parse_omnet_scalars()`, `summarize_mac_scalars()`.
  - `src/communication/analytics.py` & `src/attacks/validator.py`: `summarize_messages()`, `summarize_attacks()`.
  - `dashboard/components/data_loader.py`: `safe_read_live_csv()` partial-line trimming and `tail_bytes` seek logic, `get_live_run_status()`.
- **C++ Static / Harness Review**: Since `SIOVVehicleApp.cc` and `SIOVCoordinator.cc` require the OMNeT++/Veins runtime (`cSimpleModule`, `DemoBaseApplLayer`), unit verification of C++ formulas (trust weights, CH score, `parseAttacks()`, `csvEscape()`, `omnetToSumoApprox()`) is performed via Python reference parity checks and controlled `omnetpp.ini` micro-scenarios.

### 6.2 Integration Testing

- **SUMO ↔ OMNeT++/Veins ↔ Coordinator Integration**: Verify TraCI coupling via `simulation/run_sim.sh` produces synchronized `fcd.xml`, `summary.xml`, `.sca`, `mobility_telemetry.csv`, `messages.csv`, `clusters.csv`, `elections.csv`, `trust_decisions.csv`, `events.csv`, `attacks.csv`, and `live_status.json` with matching vehicle IDs.
- **Simulation Output → Python Pipeline Integration**: Verify `export_run_datasets()` merges `fcd.xml` coordinates with `mobility_telemetry.csv`, transforms coordinates to WGS84, and passes run-tagged CSVs cleanly to `build_ml_feature_dataset()` / `build_v2_ml_dataset()`, `build_audit_log_from_run()`, and `generate_research_plots()`.
- **Trust Privacy Backend ↔ Dashboard Integration**: Verify `TrustDataAccessService` integrates with `dashboard/components/data_loader.py` (`load_authorized_trust_for_viewer`, `load_authorized_snapshot_trust`, `load_authorized_trust_summary`, `load_live_snapshot_bundle`) so unauthorized records never enter the UI DataFrame.
- **Trained ML Model ↔ Live Dashboard Integration**: Verify `rf_calibrated_v2.joblib` saved by `run_improved_pipeline.py` loads cleanly in `_load_live_rf_model()` and accepts the exact 14-column `X_live` DataFrame schema.

### 6.3 System Testing

- **End-to-End Scenario Validation**: Verify all 25 experiment configurations (`exp01`–`exp25`) execute for `200s` simulated time, maintain `60` loaded/inserted vehicles, log all `9` message categories (`MEMBER_REPORT` through `CLUSTER_STATUS_UPDATE`), validate physical pothole deceleration (`exp03`) and accident halting/rerouting (`exp04`), verify CH failure recovery (`exp09`), verify 6-attack trust degradation and ML detection (`exp05`–`exp08`, `exp10`, `exp12`–`exp16`, `exp18`–`exp25`), and maintain 100% valid SHA-256 audit chains across every run.
- **Full 9-Page Dashboard System Test**: Use `streamlit.testing.v1.AppTest` (`test_dashboard_all_9_pages_compatibility`) to load `dashboard/app.py`, iterate across all 9 pages (`0. Live Simulation` to `8. Audit & System Logs`), and verify zero uncaught exceptions across role and run selections.

### 6.4 Acceptance Testing

- **Academic & Research Acceptance Criteria**:
  1. Zero vehicle overlap (`vehicle_overlap == 0`) across ML Train/Val/Test splits and zero leakage columns (`FORBIDDEN_LEAKAGE_COLUMNS`) in `ML_FEATURE_COLUMNS` / `ML_V2_FEATURE_COLUMNS`.
  2. V2 Calibrated Trust+ML fusion (`D_Calibrated_RF_Trust_Fusion`) outperforms `Original_OR_Fusion` on held-out F1 and false positive rate (`IMPROVED_ML_COMPARISON.csv`).
  3. `FALSE_TRAFFIC_REC` recall on held-out unseen vehicles exceeds baseline (`> 0.40` in `ATTACK_WISE_DETECTION.csv`).
  4. Multi-seed evaluation covers at least 3 independent route seeds (`MULTI_SEED_RESULTS.csv`).
  5. Pre-retrieval trust privacy passes all 3 roles (`Cluster Head`, `Cluster Member`, `Outside Observer`) with `privacy_leaks_detected == 0`.
  6. All 9 SOC dashboard pages render cleanly with interactive Erlangen map, KPIs, and audit verification.

### 6.5 Regression Testing

- Triggered whenever `SIOVVehicleApp.cc`, `SIOVCoordinator.cc`, `src/trust/engine.py`, `src/ml/*.py`, `src/data_collection/pipeline.py`, or `dashboard/` is modified:
  - Execute full `pytest tests/test_siov_framework.py tests/test_live_monitoring.py -v`.
  - Verify backward compatibility of 13-column V1 (`exp01`–`exp10`) and 15-column V2 (`exp11`–`exp25`) `trust_decisions.csv` schemas in `build_ml_feature_dataset()`, `build_v2_ml_dataset()`, and `TrustDataAccessService`.
  - Verify `exp01`–`exp10` outputs remain untouched when running `src/run_improved_pipeline.py`.
  - Re-run `AppTest` across all 9 Streamlit pages to prevent stale key errors (e.g., `"trust"` absent from `load_run_bundle()`).

### 6.6 Testing Techniques Applied

| Technique | Application in `siov-research` |
|---|---|
| **Equivalence Partitioning** | Partitioning viewer roles (`Cluster Head`, `Cluster Member`, `Outside Observer`), trust categories (`Highly Trusted`, `Trusted`, `Suspicious`, `Untrusted`), event states (`PROVISIONAL`, `VERIFIED`, `REJECTED`), and 6 attack types. |
| **Boundary Value Analysis (BVA)** | Testing `comm_range` (`300.0m` / `400.0m`), `max_cluster_size` (`12`), trust clamping (`< 0.0`, `0.0`, `0.40`, `0.60`, `0.80`, `1.0`, `> 1.0`), `rec_trust_min` (`0.60`), `rec_credibility_min` (`0.55`), event support (`1.15` at `2` reporters), and `onOffDutyRatio` (`0.5` of `30s`). |
| **State Transition Testing** | Vehicle cluster roles (`UNCLUSTERED ↔ MEMBER ↔ CH ↔ CH_FAILED`), road event lifecycle (`PROVISIONAL → VERIFIED` / `PROVISIONAL → REJECTED`), and live run status (`RUNNING ↔ STALLED / STOPPED ↔ STOPPED`). |
| **Negative & Fault-Injection Testing** | Tampering audit log fields/links, querying trust as foreign CH/Outside Observer, repeating reports from the same vehicle, injecting partial/truncated CSV lines lacking `\n`, and simulating CH failure (`exp09`) and 6 cyberattacks. |
| **Security & Anti-Leakage Verification** | Set-disjointness assertions (`ML_FEATURE_COLUMNS ∩ FORBIDDEN_LEAKAGE_COLUMNS == ∅`), `vehicle_id` split overlap assertions, and pre-retrieval DataFrame row absence checks. |

### 6.7 Test Data and Tools

- **Testing & Quality Tools**:
  - `pytest>=8.0.0` (unit, integration, and regression runner)
  - `streamlit.testing.v1.AppTest` (headless UI integration testing of `dashboard/app.py`)
  - `unittest.mock` / `pytest` `tmp_path` fixture (isolated file I/O and partial-write testing)
  - `opp_run` (Cmdenv / Qtenv) + `veins_launchd` + `sumo` / `sumo-gui` (simulation execution in WSL2 `opp_env`)
  - `make` / `clang` (release build verification of `libsiov.so`)
- **Repository Test Data Assets**:
  - **Erlangen Road Network & Routes**: `simulation/scenarios/erlangen/erlangen.net.xml`, `erlangen_60.rou.xml` (seed `42`), `erlangen_60_s101.rou.xml` (seed `101`), `erlangen_60_s203.rou.xml` (seed `203`), `erlangen_60_s303.rou.xml` (seed `303`).
  - **Raw Simulation Artifacts**: `results/runs/exp01_*` through `results/runs/exp25_*` (`summary.xml`, `fcd.xml`, `tripinfo.xml`, `*.sca`, and 7 coordinator CSVs + `live_status.json`).
  - **Processed Datasets**: `data/processed/exp01_*`–`exp25_*`, `data/processed/ml_dataset.csv` (`97,732` total rows across V1 split: `67,923` train + `29,809` test), and `data/processed/ml_v2_dataset.csv` (`145,700` total rows across V2 split: `87,119` train + `30,420` val + `28,161` test).
  - **Trained Models & Metrics**: `models/*.joblib` (`random_forest.joblib`, `logistic_regression.joblib`, `isolation_forest.joblib`, `random_forest_ml_only.joblib`, `rf_calibrated_v2.joblib`, `lr_calibrated_v2.joblib`) and `results/*.json` / `*.csv`.

---

## 7. Item Pass/Fail Criteria

| Scope | Pass Criteria | Fail Criteria |
|---|---|---|
| **Unit Tests (`pytest`)** | 100% of unit test assertions pass with zero unhandled exceptions; numeric tolerances (`< 1e-9`) satisfied; privacy/tamper assertions trigger expected rejections. | Any assertion failure, missing `TrustPrivacyError`, uncaught exception, or hash-chain tamper miss. |
| **Simulation Runs (`exp01`–`exp25`)** | `loaded == 60`, `inserted == 60`, `collisions == 0` and `teleports == 0` (for validated seeds `42`, `203`, `303`; seed `101` documented exception `<= 1`), all 7 CSVs + `summary.xml` + `fcd.xml` + `.sca` generated and non-empty, `omnet_ids ⊆ fcd_ids`. | Simulation crash (`opp_run` non-zero exit), TraCI disconnect, missing output files, vehicle ID mismatch, or zero messages logged. |
| **Data & ML Pipelines (`run_pipeline.py`, `run_improved_pipeline.py`)** | Zero leakage columns in `X`; `vehicle_overlap == 0`; all 6 attack types present in V2 test split; `rf_calibrated_v2` beats `Original_OR_Fusion` on F1 and FPR; `FALSE_TRAFFIC_REC` recall `> 0.40`; all 3+ route seeds evaluated. | Any train/val/test vehicle overlap (`> 0`), presence of any `FORBIDDEN_LEAKAGE_COLUMNS`, `NaN` metrics, or missing `.joblib`/`.json`/`.csv` deliverables. |
| **SHA-256 Audit Ledger** | `TamperEvidentAuditLog.verify_csv()` returns `(True, None, ...)` for every processed run; artificial 1-bit/field modification returns `(False, idx, ...)` at exact tampered index. | Broken `prev_hash` or hash mismatch on unmodified logs, or failure to detect injected tampering. |
| **Trust Privacy Enforcement** | `Outside Observer` receives `0` rows from `TrustDataAccessService.query_authorized_trust()`; `Cluster Member` receives only own `vehicle_id`; `Cluster Head` receives only own `cluster_id`; `privacy_leaks_detected == 0`. | Any cross-cluster or unauthorized `vehicle_id` trust score returned in DataFrame or transmitted in `VERIFIED_EVENT_ALERT` / broadcast `TRUST_FEEDBACK`. |
| **Streamlit SOC Dashboard** | `AppTest` executes all 9 pages (`0` through `8`) with `not at.exception`; live CSV partial-line reader drops incomplete trailing lines cleanly without `ParserError`. | Any Streamlit exception, widget key error, `ParserError` on truncated CSV, or unredacted trust display for unauthorized viewer role. |

---

## 8. Suspension and Resumption Criteria

### 8.1 Suspension Criteria

Testing shall be suspended immediately if any of the following blocking conditions occur:

1. **C++ Build Failure**: `make -j4 MODE=release` fails to compile `simulation/src/libsiov.so`, blocking simulation execution or C++ regression testing.
2. **TraCI / WSL2 Environment Failure**: `veins_launchd` fails to bind the configured port (`9991`–`9999`) or SUMO/OMNeT++ terminates prematurely due to missing `opp_env` workspace or corrupted `.net.xml`/`.rou.xml` files.
3. **Data Leakage Violation**: Automated leakage check detects `vehicle_overlap > 0` or any forbidden ground-truth column inside `ML_FEATURE_COLUMNS` or `ML_V2_FEATURE_COLUMNS` (invalidating all downstream ML benchmark results).
4. **Trust Privacy Breach**: `TrustDataAccessService` or `load_live_snapshot_bundle()` exposes individual trust records to `Outside Observer` or cross-cluster viewers.
5. **Corrupted Schema / Missing Prerequisite Data**: Required raw artifacts (`results/runs/<exp>/mobility_telemetry.csv`, `summary.xml`, `fcd.xml`) or processed datasets (`data/processed/`) are missing or structurally malformed, preventing integration and dashboard tests.

### 8.2 Resumption Criteria

Testing shall resume only after:

1. The root-cause defect is fixed (and `libsiov.so` rebuilt cleanly if C++ changed).
2. Affected simulation runs or Python pipeline stages (`run_pipeline.py` / `run_improved_pipeline.py`) are re-executed cleanly to regenerate valid artifacts.
3. A targeted smoke test confirms the blocking condition is resolved (e.g., `vehicle_overlap == 0`, `opp_run` exits with code `0`, or `TrustDataAccessService` returns `0` rows for `Outside Observer`).
4. Regression checks pass for all previously passing components.

---

## 9. Test Deliverables

| Deliverable ID | Deliverable Name | Format / File Path | Description |
|---|---|---|---|
| `DEL-01` | Master Software Test Documentation | `Software_Testing_Documentation/Software_Testing_Documentation.md` | Consolidated adapted IEEE 829 test plan, test cases, defect taxonomy, and RTM (this document). |
| `DEL-02` | Automated Framework Test Suite | [tests/test_siov_framework.py](file:///c:/Users/dalav/siov-research/tests/test_siov_framework.py) | 12 automated `pytest` tests covering trust, privacy, clustering, event verification, SHA-256 audit, ML leakage, simulation consistency, SUMO physical hazard effects, dashboard loading, recommendation integrity, and V2 ML outputs. |
| `DEL-03` | Live Monitoring & Dashboard Test Suite | [tests/test_live_monitoring.py](file:///c:/Users/dalav/siov-research/tests/test_live_monitoring.py) | 4 automated `pytest` + `AppTest` tests covering partial CSV reads, live status JSON, live pre-retrieval privacy, and all 9 Streamlit dashboard pages. |
| `DEL-04` | Test Execution Report / Pytest Output | `[Test Execution Log — e.g., pytest_report.txt / junit.xml]` | Timestamped console/JUnit report generated upon executing `pytest` (not generated in current static analysis pass). |
| `DEL-05` | Audit & Pipeline Verification Reports | `results/audit_verification.json`, `results/ml_metrics.json`, `results/improved_ml_comparison.json`, `results/experiment_summary.csv`, `results/v2_experiment_summary.csv` | Persisted verification metrics and integrity proofs produced by `run_pipeline.py` and `run_improved_pipeline.py`. |
| `DEL-06` | Defect / Incident Log | `[Defect Tracking Sheet / Issue Log]` | Structured log recording failures using Section 17 severity classifications (S1–S4). |

---

## 10. Testing Tasks

| Task ID | Task Description | Dependencies | Target Artifact / Verification |
|---|---|---|---|
| `TSK-01` | Static Repository & Architecture Audit | None | Verify module boundaries, parameters, schemas, and known gaps across `simulation/`, `src/`, `dashboard/`, and `tests/`. |
| `TSK-02` | C++ Build & Simulation Config Verification | `TSK-01` | Verify `SIOVCoordinator.ned`, `SIOVVehicleApp.ned`, `omnetpp.ini` (`exp01`–`exp25`), route files, and `libsiov.so` build prerequisites. |
| `TSK-03` | Python Unit Test Execution (`src/` core modules) | `TSK-01` | Execute unit tests for `trust`, `clustering`, `events`, `audit`, `communication`, `attacks`, and `data_collection`. |
| `TSK-04` | Data Pipeline & Coordinate Projection Verification | `TSK-02`, `TSK-03` | Verify `export_run_datasets()` parses `summary.xml`, `fcd.xml`, `.sca`, and CSVs; verify UTM32→WGS84 bounds and ID consistency. |
| `TSK-05` | ML Anti-Leakage, Calibration & Multi-Seed Verification | `TSK-04` | Verify `GroupShuffleSplit` (`vehicle_overlap == 0`), `FORBIDDEN_LEAKAGE_COLUMNS`, V1/V2 pipelines, and bootstrap CIs. |
| `TSK-06` | Trust Privacy & Recommendation Integrity Verification | `TSK-03`, `TSK-04` | Verify `ClusterTrustManager`, `TrustDataAccessService`, and `load_live_snapshot_bundle()` across all 3 viewer roles. |
| `TSK-07` | SHA-256 Audit Chain & Tamper Detection Verification | `TSK-04` | Verify hash chain validation across all 25 runs and confirm exact-index detection on tampered rows. |
| `TSK-08` | Live Monitoring & 9-Page Dashboard UI Verification | `TSK-04`, `TSK-06` | Execute `safe_read_live_csv()` fault tests and `AppTest` across Pages `0`–`8`. |
| `TSK-09` | Additional Edge/Boundary/Negative Test Implementation | `TSK-03`–`TSK-08` | Implement and execute extended test cases from Section 16 not yet covered in `tests/`. |
| `TSK-10` | Final Test Summary & Defect Sign-Off | `TSK-09` | Populate `Actual Result`, `Status`, defect log, and academic sign-off. |

---

## 11. Environmental Needs

### 11.1 Hardware Requirements

| Resource | Minimum / Observed Specification | Purpose |
|---|---|---|
| **Host OS Platform** | Windows 10/11 (x64) with WSL2 enabled | Hosts Python analytics/dashboard and WSL2 simulation container |
| **Processor** | `[Host CPU Specification — e.g., Multi-core x86_64 >= 4 cores]` | Concurrent OMNeT++/SUMO simulation (`make -j4`) and Random Forest 3-fold CV |
| **Memory (RAM)** | `[Host RAM Specification — e.g., >= 16 GB RAM]` | In-memory Pandas DataFrames (`ml_v2_dataset.csv`: `145,700` rows) and Streamlit dashboard |
| **Storage** | `[Available Disk Space — e.g., >= 5 GB free]` | Simulation XML/CSV outputs (`results/runs/`), processed datasets (`data/processed/`), and `.joblib` models |

### 11.2 Software & Runtime Environment

| Component | Exact Version / Requirement (from Repository) | Environment Location |
|---|---|---|
| **OMNeT++** | `6.3.0` (`opp_run`, `opp_makemake`, `Cmdenv`/`Qtenv`) | WSL2 distro `opp_env` (`~/vanet-workspace`) |
| **Veins** | `5.3.1` (`veins_launchd`, `DemoBaseApplLayer`, `BaseFrame1609_4`) | WSL2 `~/vanet-workspace/veins-5.3.1` (unmodified) |
| **INET** | `4.6.0` | WSL2 `opp_env` workspace |
| **SUMO** | `1.22.0` (`sumo`, `sumo-gui`, `sumolib>=1.22.0`) | WSL2 `opp_env` + Windows Python `requirements.txt` |
| **Python Runtime** | Python 3.x (with `type annotations` via `from __future__ import annotations`) | Windows host |
| **Python Libraries** | `streamlit>=1.40.0`, `streamlit-autorefresh>=1.0.1`, `plotly>=5.24.0`, `pandas>=2.2.0`, `numpy>=1.26.0`, `scikit-learn>=1.5.0`, `scipy>=1.13.0`, `joblib>=1.4.0`, `pyproj>=3.6.0`, `matplotlib>=3.9.0`, `sumolib>=1.22.0`, `pytest>=8.0.0` | Windows Python environment (`requirements.txt`) |
| **Network Ports** | Local TCP ports `9991`–`9999` | `veins_launchd` ↔ OMNeT++ `TraCIScenarioManagerLaunchd` |

---

## 12. Responsibilities

| Role | Assigned Person / Placeholder | Key Testing Responsibilities |
|---|---|---|
| **Test Lead / Coordinator** | `[Test Lead Name]` | Maintain `STP-SIOV-2026-001`, enforce suspension/resumption criteria, verify RTM completeness, and sign off final test report. |
| **Simulation Test Engineer** | `[Simulation Tester Name]` | Verify `libsiov.so` build, run `exp01`–`exp25` via `run_sim.sh`, validate SUMO `summary.xml` (`0` collisions/teleports) and `omnetpp.log` integrity. |
| **Trust, Security & Audit Tester** | `[Security Tester Name]` | Execute trust math, `RecommendationIntegrityEvaluator`, `TrustDataAccessService` role-isolation checks, and SHA-256 tamper-detection tests. |
| **ML & Data Pipeline Tester** | `[ML Tester Name]` | Verify `data_collection/pipeline.py`, zero vehicle overlap (`GroupShuffleSplit`), zero forbidden leakage features, calibration/fusion metrics, and multi-seed stability. |
| **Dashboard & UI/UX Tester** | `[UI Tester Name]` | Execute `pytest tests/test_live_monitoring.py`, verify `AppTest` across all 9 pages, validate MapLibre/Plotly charts, and test live CSV partial-write safety. |
| **Faculty Evaluator / Reviewer** | `[Instructor / Evaluator Name]` | Review academic submission, verify reproducibility and honest reporting of limitations. |

---

## 13. Staffing and Training Needs

| Role / Skill Area | Required Knowledge & Tools | Training / Onboarding Need |
|---|---|---|
| **Simulation & V2X Testing** | OMNeT++ `.ini`/`.ned` configuration, Veins IEEE 802.11p (`Mac1609_4`), SUMO TraCI (`fcd.xml`, `summary.xml`), WSL2 `opp_env` CLI | Review `README.md` exact run commands and `simulation/run_sim.sh` port isolation (`9991`–`9999`). |
| **Python & Pytest Automation** | `pytest`, `pandas`, `pyproj`, `hashlib`, `joblib`, `streamlit.testing.v1.AppTest` | Review `tests/test_siov_framework.py` and `tests/test_live_monitoring.py` fixture conventions (`tmp_path`, `ROOT` path setup). |
| **ML Evaluation & Anti-Leakage** | `GroupShuffleSplit`, `CalibratedClassifierCV`, ROC-AUC, PR-AUC, bootstrap CIs | Review `ARCHITECTURE.md` and `FINAL_IMPROVEMENT_REPORT.md` to understand validation-only tuning (`FPR <= 0.015`) and `FORBIDDEN_LEAKAGE_COLUMNS`. |
| **Trust Privacy & SOC Dashboard** | Role-based access control (`Cluster Head`, `Cluster Member`, `Outside Observer`), Streamlit sidebar controls | Review `PRIVACY_VALIDATION_REPORT.md` to distinguish pre-retrieval filtering from UI-level redaction. |

---

## 14. Testing Schedule

*Note: Because this documentation was generated from a single-pass static codebase inspection without executing live tests, schedule dates are represented using academic project milestones and placeholders.*

| Phase ID | Testing Phase | Planned Duration | Target Milestones | Entry / Exit Gate |
|---|---|---|---|---|
| `PH-01` | Test Planning & Static Analysis | `[Day 1–2 / Start Date]` | Complete IEEE 829 Test Plan (`STP-SIOV-2026-001`) & RTM | Repo inspected; test cases designed. |
| `PH-02` | Simulation Build & Scenario Smoke Test | `[Day 3 / Date]` | Verify `libsiov.so` & `exp01`, `exp08`, `exp16` configs | C++ compiles cleanly; `60/60` vehicles loaded. |
| `PH-03` | Unit Testing (Python Modules) | `[Day 4–5 / Date]` | Execute `trust`, `clustering`, `events`, `audit`, `data_collection` tests | All unit assertions pass (`0` failures). |
| `PH-04` | Integration Testing (Pipeline, ML & Privacy) | `[Day 6–7 / Date]` | Execute ML anti-leakage, V1/V2 fusion, audit verification, & privacy access service tests | `vehicle_overlap == 0`; `privacy_leaks_detected == 0`. |
| `PH-05` | System & UI Testing (25 Runs + 9-Page Dashboard) | `[Day 8–9 / Date]` | Execute full `pytest` + `AppTest` across Pages `0`–`8` & live CSV monitor | Zero `AppTest` exceptions; valid SHA-256 chains. |
| `PH-06` | Regression & Final Defect Closure | `[Day 10 / End Date]` | Re-run full suite after any fixes; finalize academic report | All S1/S2 defects resolved; final sign-off. |

---

## 15. Risks and Contingencies

| Risk ID | Risk Description | Likelihood | Impact | Mitigation / Contingency Plan |
|---|---|---|---|---|
| `RSK-01` | **WSL2 / `veins_launchd` Port Conflict**: Stale `veins_launchd` process blocks simulation port (`9991`–`9999`), causing TraCI timeout. | Medium | High | `run_sim.sh` runs `pkill -f "veins_launchd.*-p ${PORT}"` before launch and assigns distinct ports per experiment (`9991`–`9999`). |
| `RSK-02` | **ML Data Leakage Across Splits**: Vehicle observations from the same vehicle leak between train/val/test, inflating F1 artificially. | Medium | Critical | Enforce `GroupShuffleSplit(groups=vehicle_id)`, assert `len(overlap) == 0`, and assert `FORBIDDEN_LEAKAGE_COLUMNS` disjointness before fitting. |
| `RSK-03` | **`FALSE_POTHOLE` Zero Recall in Held-Out Test**: Fake pothole reports without rejected CH logs resemble benign kinematics in the 14-feature vector (`FINAL_IMPROVEMENT_REPORT.md`). | High (Observed) | Medium | Document transparently as a known limitation; enrich future feature extraction with spatial hazard-edge mismatch features (`eventPos` vs `road_edge`). |
| `RSK-04` | **SUMO Route Micro-Collision on Specific Seeds**: Seed `101` (`exp17`–`exp19`) exhibits `1` collision/teleport, while seed `202` was disqualified. | Medium | Medium | Validate new route files with `summary.xml` before running OMNeT++; discard seeds with collisions (as done for `s202`) or document `s101` transparently. |
| `RSK-05` | **Live CSV Partial-Write `ParserError`**: Dashboard Page 0 reads a CSV mid-flush by `SIOVCoordinator`, crashing `pd.read_csv`. | High | Medium | `safe_read_live_csv()` trims bytes after the final `\n` and reads with `on_bad_lines="skip"`; test explicitly with truncated byte fixtures. |
| `RSK-06` | **Trust Privacy Bypass via Global Bundle**: Future dashboard edits accidentally reload raw `trust.csv` in `load_run_bundle()`. | Low | Critical | Keep `"trust" not in bundle` assertion in `test_dashboard_data_loading()` and enforce all queries through `TrustDataAccessService`. |
| `RSK-07` | **CH Self-Trust Missing Values**: CHs do not score themselves in `memberTrustTable`, causing `NaN`s in ML or dashboard snapshots. | High (Observed) | Low | Pipeline and dashboard apply documented prior (`0.78` / `"Trusted"`); monitor prior sensitivity in ML feature importance. |
| `RSK-08` | **V1 vs V2 Trust CSV Schema Mismatch**: V1 (`exp01`–`exp10`) emits 13 columns in `trust_decisions.csv` whereas V2 (`exp11`–`exp25`) emits 15 columns (`rec_credibility`, `rec_deviation`). | Medium | Medium | `improved_detector.py` and `data_loader.py` check column existence (`if "rec_credibility" in ...`) and default to `1.0` / `0.0`; include regression test for both schemas. |

---

## 16. Detailed Sample Test Cases

> **Execution Notice:** Per evaluation constraints, the test suite and application were **not executed** during this static repository analysis pass. Therefore, all test cases below record `Actual Result` as `Not Executed (Static Analysis Only)` and `Status` as `Not Executed`. Where automated test stubs already exist in `tests/test_siov_framework.py` or `tests/test_live_monitoring.py`, their function names are cross-referenced in the preconditions/notes for traceability.

---

### 16.1 Clustering & Mobility Simulation Test Cases (`MOD-01`, `MOD-02`, `MOD-04`, `MOD-06`)

#### `TC-001`: Multi-Factor Dynamic Clustering & Reachability Grouping (Positive)
- **Module**: `MOD-06` (`src/clustering/engine.py` — `DynamicClusterManager`, `compute_suitability`, `compute_ch_score`)
- **Category**: Positive / Functional (Unit)
- **Scenario**: Verify that nearby vehicles with compatible speeds and headings within `comm_range` form one cluster while a distant vehicle forms a separate cluster.
- **Preconditions**: `ClusteringConfig(comm_range=300.0, max_cluster_size=12, ch_trust_threshold=0.50)`; `DynamicClusterManager` initialized empty. (Automated parity: `test_dynamic_clustering_and_ch_failure_replacement`).
- **Input**:
  - `v1`: `(100.0, 100.0)`, `speed=13.0`, `heading=90.0`, `lq=0.95`, `ms=0.95`, `trust=0.90`
  - `v2`: `(160.0, 110.0)`, `speed=13.2`, `heading=92.0`, `lq=0.90`, `ms=0.90`, `trust=0.82`
  - `v3`: `(210.0, 105.0)`, `speed=12.8`, `heading=88.0`, `lq=0.88`, `ms=0.88`, `trust=0.80`
  - `v9`: `(950.0, 950.0)`, `speed=14.0`, `heading=180.0`, `lq=0.90`, `ms=0.90`, `trust=0.85`
- **Execution Steps**:
  1. Instantiate `mgr = DynamicClusterManager(cfg)` and vehicle dictionary `vehs`.
  2. Call `clusters = mgr.step(vehs, now=1.0)`.
  3. Inspect `len(clusters)` and `cluster_id` assignments for `v1`, `v2`, `v3`, and `v9`.
- **Expected Result**: Exactly `2` clusters are formed; `v1`, `v2`, and `v3` share the same `cluster_id`; `v9` is assigned to a distinct `cluster_id`; `mgr.elections` logs `INITIAL_FORMATION` events.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-002`: Cluster Capacity & Range Boundary Enforcement (Boundary-Value)
- **Module**: `MOD-06` (`src/clustering/engine.py` — `compute_suitability`)
- **Category**: Boundary-Value / Functional (Unit)
- **Scenario**: Verify `compute_suitability()` rejects candidate CHs strictly beyond `comm_range` or at `max_cluster_size` (`12`) when switching from another cluster.
- **Preconditions**: `cfg = ClusteringConfig(comm_range=400.0, max_cluster_size=12)`.
- **Input**:
  - Case A (Exact boundary): `dist = 400.0`, `ch_member_count = 11`, `v.cluster_id = None`
  - Case B (Out of range): `dist = 400.01`, `ch_member_count = 5`, `v.cluster_id = None`
  - Case C (At capacity): `dist = 50.0`, `ch_member_count = 12`, `v.cluster_id = "CL_OTHER"`
- **Execution Steps**:
  1. Construct `VehicleState` objects matching Cases A, B, and C.
  2. Invoke `compute_suitability(v, ch, ch_member_count, link_duration=5.0, cfg=cfg)` for each case.
- **Expected Result**: Case A returns a valid non-negative score in `[0.0, 1.0]`; Case B returns `-1.0`; Case C returns `-1.0`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-003`: Cluster Head Failure & Automatic Member Re-Election (Integration / Fault Recovery)
- **Module**: `MOD-06` & `MOD-01`/`MOD-02` (`DynamicClusterManager`, `SIOVCoordinator::isVehicleFailedCH`, `exp09_ch_failure`)
- **Category**: Integration / Fault-Tolerance
- **Scenario**: Verify that when an active Cluster Head becomes unavailable (`alive = False` in Python or `CH_FAILED` silence in C++), cluster members detect the timeout and elect the highest-scoring eligible member (`trust >= 0.50`).
- **Preconditions**: Active cluster `CL_v1` with CH `v1` and trusted members `v2` (`trust=0.82`), `v3` (`trust=0.80`) at `t=1.0s`.
- **Input**: Set `vehs[old_ch].alive = False` and step simulation at `now=5.0`.
- **Execution Steps**:
  1. Capture `old_ch = clusters[cl1_id].ch_id`.
  2. Set `vehs[old_ch].alive = False`.
  3. Call `clusters2 = mgr.step(vehs, now=5.0)`.
  4. Inspect `clusters2[cl1_id].ch_id` and `mgr.elections`.
- **Expected Result**: Cluster `cl1_id` remains active (`cl1_id in clusters2`); new CH is in `("v2", "v3")` and `!= old_ch`; `mgr.elections` contains a record with `reason == "CH_UNAVAILABLE"`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-004`: Low-Trust CH Demotion & Untrusted Node CH Prevention (Negative)
- **Module**: `MOD-06` (`src/clustering/engine.py`)
- **Category**: Negative / Security
- **Scenario**: Verify a CH whose `trust_score` drops below `ch_trust_threshold` (`0.50`) is demoted (`CH_LOW_TRUST`) and an unclustered vehicle with `trust_score < 0.50` cannot form a new cluster as CH.
- **Preconditions**: `cfg = ClusteringConfig(ch_trust_threshold=0.50)`.
- **Input**: `v1` (`trust_score=0.45`, current CH), `v2` (`trust_score=0.85`, member in same cluster), isolated `v_bad` (`trust_score=0.35`, unclustered).
- **Execution Steps**:
  1. Step `mgr` at `t=1.0` with `v1.trust_score=0.90` so `v1` is CH and `v2` is member.
  2. Lower `v1.trust_score = 0.45`, add isolated `v_bad` (`trust_score=0.35`) at `(1500, 1500)`.
  3. Call `mgr.step(vehs, now=6.0)`.
- **Expected Result**: `v1` loses CH role (`CH_LOW_TRUST` recorded in `mgr.elections`), `v2` becomes CH of `CL_v1`, and `v_bad` remains `UNCLUSTERED` (no `CL_v_bad` cluster created).
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

---

### 16.2 Dynamic Trust, Recommendation Integrity & Privacy Test Cases (`MOD-01`, `MOD-07`, `MOD-13`)

#### `TC-005`: Direct, Indirect & Temporal Trust Mathematical Accuracy & Clamping (Boundary-Value)
- **Module**: `MOD-07` (`src/trust/engine.py`)
- **Category**: Positive & Boundary-Value (Unit)
- **Scenario**: Verify exact weighted formulas for `DT`, `IT` (including zero-denominator fallback and `< 0.60` recommender filtering), temporal EMA update, and `[0.0, 1.0]` output bounds.
- **Preconditions**: Default `TrustConfig` (`w_mc=0.40`, `w_cr=0.30`, `w_bc=0.30`, `w_dt=0.70`, `w_it=0.30`, `alpha_temporal=0.20`, `rec_trust_min=0.60`). (Automated parity: `test_trust_calculations_and_bounds`).
- **Input**:
  - `DT` input: `mc=0.9, cr=0.8, bc=0.7`
  - `IT` empty: `recommendations=[]`, `fallback_dt=0.81`
  - `IT` mixed: `recommendations=[(0.1, 0.3), (0.9, 0.8)]`
  - Out-of-bounds temporal input: `prev_temporal=0.75, dt=1.5, it=-0.5`
  - Category boundaries: `0.85`, `0.65`, `0.45`, `0.25`
- **Execution Steps**:
  1. Call `compute_direct_trust(0.9, 0.8, 0.7)` and verify `abs(dt - 0.81) < 1e-9`.
  2. Call `compute_indirect_trust([], fallback_dt=dt)` and verify result equals `dt`.
  3. Call `compute_indirect_trust([(0.1, 0.3), (0.9, 0.8)], fallback_dt=dt)` and verify low-trust recommender `(0.1, 0.3)` is excluded so result equals `0.9`.
  4. Call `compute_dynamic_trust(0.75, 1.5, -0.5)` and assert `0.0 <= combined <= 1.0` and `0.0 <= temporal <= 1.0`.
  5. Verify `categorize_trust()` returns `"Highly Trusted"`, `"Trusted"`, `"Suspicious"`, and `"Untrusted"`.
- **Expected Result**: All formulas match exact specification within `1e-9`, out-of-range inputs are safely clamped to `[0.0, 1.0]`, and zero-denominator returns `fallback_dt` without `ZeroDivisionError`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-006`: Recommendation Poisoning Resistance & Credibility Decay (Negative / Security)
- **Module**: `MOD-07` (`src/trust/engine.py` — `RecommendationIntegrityEvaluator`)
- **Category**: Negative / Security (Unit)
- **Scenario**: Verify a single malicious `FALSE_TRAFFIC_REC` recommender (`rec_dt=0.05`) cannot poison an honest target's indirect trust (`direct_trust=0.92`) and suffers credibility decay over repeated rounds, while honest recommenders suffer zero penalty.
- **Preconditions**: Fresh `RecommendationIntegrityEvaluator()` instance; `direct_dt = {"v_honest": 0.92, "v_peer": 0.90}`. (Automated parity: `test_recommendation_integrity_and_poisoning_resistance`).
- **Input**:
  - 4 honest rounds: `[("r_good", "v_honest", 0.90), ("r_good2", "v_honest", 0.88)]`
  - Poisoning query: `robust_indirect_trust("v_honest", 0.92, [("r_bad", 0.05, 0.85), ("r_good", 0.90, 0.90), ("r_good2", 0.88, 0.88)])`
  - 5 attack rounds: `[("r_bad", "v_honest", 0.05), ("r_good", "v_honest", 0.90)]`
- **Execution Steps**:
  1. Run 4 honest rounds via `evaluate_round()` and check `credibility["r_good"]`.
  2. Call `robust_indirect_trust(...)` with `r_bad` injecting `0.05`.
  3. Run 5 rounds with `r_bad` sending `0.05` and inspect `credibility["r_bad"]` and `last_deviation["r_bad"]`.
- **Expected Result**: `credibility["r_good"] >= 0.95`; `it_protected >= 0.85` (uncorroborated extreme mismatch `> 0.35` excluded); after 5 attack rounds, `credibility["r_bad"] < 0.55` (below `rec_credibility_min`) and `last_deviation["r_bad"] > 0.70`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-007`: Intra-Cluster Trust Privacy Enforcement & Cross-Cluster Denial (Security / Negative)
- **Module**: `MOD-07` (`src/trust/engine.py` — `ClusterTrustManager`)
- **Category**: Negative / Security (Unit)
- **Scenario**: Verify CH can view its own cluster members, members can view only themselves, foreign CHs receive `None`/`{}`, and updating a non-member raises `TrustPrivacyError`.
- **Preconditions**: `mgr = ClusterTrustManager("CL_1", "1")` with members `["1", "2", "3"]` and trust updates for `"2"` and `"3"`. (Automated parity: `test_trust_privacy_and_dashboard_redaction`).
- **Input**:
  - CH query: `("1", "CH", "CL_1", "2")`
  - Member self-query: `("2", "MEMBER", "CL_1", "2")`
  - Member peer-query: `("2", "MEMBER", "CL_1", "3")`
  - Foreign CH query: `("99", "CH", "CL_99", "2")`
  - Non-member update: `mgr.update_member_trust("99", 0.8, 0.8, 0.8)`
- **Execution Steps**:
  1. Execute authorized CH and member self-queries.
  2. Execute unauthorized peer, foreign CH, and `query_cluster_table("99", "CH", "CL_99")` calls.
  3. Attempt `mgr.update_member_trust("99", 0.8, 0.8, 0.8)` inside `pytest.raises(TrustPrivacyError)`.
- **Expected Result**: CH query and member self-query return valid dicts; member peer-query and foreign CH query return `None`; foreign `query_cluster_table()` returns `{}`; non-member update raises `TrustPrivacyError`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-008`: Pre-Retrieval Trust Authorization on Processed Run Datasets (Integration / Security)
- **Module**: `MOD-07` & `MOD-13` (`TrustDataAccessService`, `dashboard/components/data_loader.py`)
- **Category**: Integration / Security
- **Scenario**: Verify `TrustDataAccessService` physically filters out unauthorized trust records before returning DataFrames to the dashboard, while providing non-identifying aggregates to `Outside Observer`.
- **Preconditions**: Processed dataset `data/processed/exp14_v2_false_traffic_rec/trust.csv` exists. (Automated parity: `test_pre_retrieval_trust_privacy_enforcement`).
- **Input**:
  - `TrustAccessContext("Outside Observer", "CL_1")`
  - `TrustAccessContext("Cluster Head", cid)` (valid `cid` from dataset)
  - `TrustAccessContext("Cluster Member", cid, vid)` (valid `cid, vid`)
- **Execution Steps**:
  1. Instantiate `svc = TrustDataAccessService(ROOT / "data" / "processed")`.
  2. Call `svc.query_authorized_trust("exp14_v2_false_traffic_rec", ...)` for all 3 roles.
  3. Call `svc.query_authorized_aggregate_metrics(...)` for `Outside Observer`.
  4. Call `load_authorized_trust_for_viewer("exp14_v2_false_traffic_rec", "Outside Observer", cid)`.
- **Expected Result**: `Outside Observer` receives `0` rows (`len == 0`) from both `query_authorized_trust` and `load_authorized_trust_for_viewer`; aggregate metrics return `record_count > 0` with `"vehicle_id"` absent; `Cluster Head` receives only `cluster_id == cid`; `Cluster Member` receives only `vehicle_id == vid`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

---

### 16.3 Road Event Verification & Physical SUMO Hazard Test Cases (`MOD-01`, `MOD-02`, `MOD-08`)

#### `TC-009`: Same-Reporter Event Deduplication & Multi-Reporter Corroboration (Positive & Negative)
- **Module**: `MOD-08` (`src/events/verifier.py` — `EventVerifier`)
- **Category**: Positive & Negative (Unit)
- **Scenario**: Verify repeated `POTHOLE` reports from the same vehicle `v1` do NOT promote an event to `VERIFIED`, while an independent report from `v2` within `120.0m` and `30.0s` verifies it (`unique_reporters >= 2` and `weighted_support >= 1.15`).
- **Preconditions**: Default `VerificationConfig(spatial_radius_m=120.0, temporal_window_s=30.0, min_unique_reporters=2, min_weighted_support=1.15)`. (Automated parity: `test_event_verification_deduplication_and_false_rejection`).
- **Input**:
  - Report 1: `("P1", "POTHOLE", "e1", 100, 100, 2, 10.0, 60.0, "v1", 0.85, "CL_1")`
  - Report 2 (duplicate reporter): `("P1", "POTHOLE", "e1", 102, 101, 2, 12.0, 60.0, "v1", 0.85, "CL_1")`
  - Report 3 (independent reporter): `("P1_b", "POTHOLE", "e1", 105, 98, 2, 14.0, 60.0, "v2", 0.80, "CL_1")`
- **Execution Steps**:
  1. Submit Report 1 and inspect `ev.state`.
  2. Submit Report 2 and inspect `len(ev.unique_reporters)` and `ev.state`.
  3. Submit Report 3 and inspect `len(ev.unique_reporters)`, `ev.weighted_support`, and `ev.state`.
- **Expected Result**: After Report 1 and Report 2, `len(ev.unique_reporters) == 1` and `ev.state == "PROVISIONAL"`; after Report 3, `len(ev.unique_reporters) == 2`, `ev.weighted_support == 1.65`, and `ev.state == "VERIFIED"`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-010`: Untrusted Single-Report Rejection & Timeout Boundary (Boundary-Value / Negative)
- **Module**: `MOD-08` (`src/events/verifier.py` — `EventVerifier`)
- **Category**: Boundary-Value / Negative (Unit)
- **Scenario**: Verify an uncorroborated single report from an untrusted vehicle (`trust=0.30 < 0.45`) transitions to `REJECTED` after `>= 4.0s`, and a trusted single report (`trust=0.85`) without corroboration transitions to `REJECTED` at `single_report_timeout_s` (`10.0s`).
- **Preconditions**: `EventVerifier()` initialized with default `VerificationConfig`.
- **Input**:
  - Untrusted report `FAKE1`: `reporter_trust=0.30` at `t=20.0s`; advance to `23.9s` then `24.0s`.
  - Uncorroborated trusted report `SINGLE1`: `reporter_trust=0.85` at `t=50.0s`; advance to `59.9s` then `60.0s`.
- **Execution Steps**:
  1. Submit `FAKE1` at `t=20.0`, call `advance_time(23.9)`, check state; call `advance_time(24.0)`, check state.
  2. Submit `SINGLE1` at `t=50.0`, call `advance_time(59.9)`, check state; call `advance_time(60.0)`, check state.
- **Expected Result**: `FAKE1` remains `PROVISIONAL` at `23.9s` and becomes `REJECTED` at `24.0s`; `SINGLE1` remains `PROVISIONAL` at `59.9s` and becomes `REJECTED` at `60.0s`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-011`: Physical SUMO Pothole & Accident Effects Verification (Integration / System)
- **Module**: `MOD-01`, `MOD-02`, `MOD-04`, `MOD-05`
- **Category**: Integration / System
- **Scenario**: Verify physical pothole (`exp03_pothole_event`, edge `4319352#1`) and accident (`exp04_accident_event`, edge `30350450#1`) configurations physically alter SUMO vehicle kinematics relative to normal baseline (`exp01_normal_traffic`).
- **Preconditions**: Completed simulation `summary.xml` files exist for `exp01_normal_traffic`, `exp03_pothole_event`, and `exp04_accident_event`. (Automated parity: `test_pothole_and_accident_physical_sumo_effects`).
- **Input**: Paths to `results/runs/exp01_normal_traffic/summary.xml`, `exp03_pothole_event/summary.xml`, and `exp04_accident_event/summary.xml`.
- **Execution Steps**:
  1. Parse all three files via `parse_sumo_summary()`.
  2. Compare `df3["mean_speed"].mean()` against `df1["mean_speed"].mean() + 0.5`.
  3. Check `df4["halting"].max()`.
- **Expected Result**: `exp03` mean speed does not exceed normal baseline threshold (`<= df1.mean() + 0.5`) reflecting `4.5 m/s` pothole restriction; `exp04` records `halting >= 1` reflecting stopped accident vehicle (`setSpeed(0.0)`).
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

---

### 16.4 Communication, Data Projection & Attack Validation Test Cases (`MOD-03`, `MOD-05`, `MOD-09`)

#### `TC-012`: 9-Category V2X Messaging & Inter-Cluster Privacy Verification (Integration)
- **Module**: `MOD-05`, `MOD-09` (`src/communication/analytics.py`, `src/data_collection/pipeline.py`)
- **Category**: Integration / Security
- **Scenario**: Verify `exp08_combined_scenario` exercises all 9 `REQUIRED_MESSAGE_CATEGORIES`, maps OMNeT++ vehicles cleanly to SUMO FCD IDs, projects Erlangen coordinates into valid WGS84 bounds, and exhibits zero `TRUST_FEEDBACK` privacy leaks.
- **Preconditions**: Raw and processed outputs exist for `exp08_combined_scenario`. (Automated parity: `test_real_simulation_outputs_and_consistency`).
- **Input**: `results/runs/exp08_combined_scenario/{summary.xml, fcd.xml}` and `data/processed/exp08_combined_scenario/{vehicles.csv, messages.csv, events.csv, attacks.csv}`.
- **Execution Steps**:
  1. Parse `summary.xml` and `fcd.xml`, checking `loaded == 60`, `inserted == 60`, and `49.50 < lat < 49.65`, `10.95 < lon < 11.10`.
  2. Assert `set(veh["vehicle_id"]).issubset(set(fcd["vehicle_id"]))`.
  3. Run `summarize_messages(msgs)` and verify `privacy_leaks_detected == 0`, `tx > 0` for all 9 categories, and `member_to_ch_tx`, `ch_to_member_tx`, `ch_to_ch_tx > 0`.
  4. Verify `VERIFIED`, `REJECTED`, `POTHOLE`, `ACCIDENT` in `events.csv` and `unique_attackers >= 4` in `attacks.csv`.
- **Expected Result**: All 9 message categories active (`tx > 0`), `0` privacy leaks, exact ID consistency, valid Erlangen WGS84 coordinates, and verified/rejected events + multi-attacker logs present.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-013`: Empty / Malformed Input Handling in Analytics & Scalar Parsers (Error-Handling)
- **Module**: `MOD-05`, `MOD-09` (`src/communication/analytics.py`, `src/attacks/validator.py`, `src/data_collection/pipeline.py`)
- **Category**: Error-Handling / Negative (Unit)
- **Scenario**: Verify summary and parser functions handle empty DataFrames, `None` inputs, and non-numeric `.sca` lines without crashing (`ZeroDivisionError` / `AttributeError` / `ValueError`).
- **Preconditions**: Synthetic empty DataFrames and temporary `.sca` file with malformed scalar lines (`scalar node[0].nic bad_metric NOT_A_NUMBER`).
- **Input**:
  - `summarize_messages(None)` and `summarize_messages(pd.DataFrame())`
  - `summarize_attacks(None)` and `summarize_attacks(pd.DataFrame())`
  - `summarize_mac_scalars(pd.DataFrame())`
  - `parse_omnet_scalars(bad_sca_path, "test_run")`
- **Execution Steps**:
  1. Invoke `summarize_messages(None)` and `summarize_attacks(None)`.
  2. Invoke `summarize_mac_scalars(pd.DataFrame())`.
  3. Write a temporary `.sca` file containing valid, `nan`, and non-numeric lines; invoke `parse_omnet_scalars()`.
- **Expected Result**: Empty/None inputs return zero-initialized summary dicts (`total_tx: 0`, `mac_loss_rate: 0.0`, `total_attack_events: 0`); malformed `.sca` lines are gracefully skipped without raising `ValueError`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-014`: RSU Relay Forwarding & Logging Gap Audit Check (Negative / Known Gap)
- **Module**: `MOD-03` (`simulation/src/SIOVRsuApp.cc`)
- **Category**: Integration / Regression Audit
- **Scenario**: Verify `SIOVRsuApp::onWSM()` deduplicates `VERIFIED_EVENT_ALERT` frames by `eventId` via `seenAlertIds` and document/check the known gap that forwarded RSU frames (`senderSumoId = "RSU_0"`) are not logged via `coordinator->logMessage(..., "TX")`.
- **Preconditions**: `SIOVErlangenScenario` with `rsu[0]` active (`exp03`, `exp04`, `exp08`, `exp10`).
- **Input**: Processed `messages.csv` for `exp08_combined_scenario`.
- **Execution Steps**:
  1. Filter `messages.csv` for `sender_id == "RSU_0"` and `direction == "TX"` vs `direction == "RX"`.
  2. Inspect `omnet_scalars.csv` for `rsu[0]` `generatedWSMs` / `SentPackets` vs `messages.csv` TX count.
- **Expected Result**: `RSU_0` relays unique `VERIFIED_EVENT_ALERT` frames once per `eventId` (`direction == "RX"` logged on receiving vehicles), while `messages.csv` contains `0` `TX` rows from `RSU_0` confirming Known Limitation #7 (`KNOWN_LIMITATIONS.md`).
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

---

### 16.5 Leakage-Free ML Intrusion Detection & Calibration Test Cases (`MOD-10`, `MOD-12`)

#### `TC-015`: ML Feature Anti-Leakage & Zero Vehicle-Overlap Split Verification (Security / Integrity)
- **Module**: `MOD-10` (`src/ml/detector.py`, `src/ml/improved_detector.py`)
- **Category**: Security / Integrity (Unit & Integration)
- **Scenario**: Verify neither V1 (`ML_FEATURE_COLUMNS`, 12 features) nor V2 (`ML_V2_FEATURE_COLUMNS`, 14 features) contains any `FORBIDDEN_LEAKAGE_COLUMNS`, and both 2-way and 3-way `GroupShuffleSplit` produce zero vehicle overlap across splits.
- **Preconditions**: `data/processed/ml_v2_dataset.csv` and `results/ml_metrics.json` / `results/improved_ml_comparison.json` exist. (Automated parity: `test_no_data_leakage_in_ml_features`).
- **Input**: `ML_FEATURE_COLUMNS`, `ML_V2_FEATURE_COLUMNS`, `FORBIDDEN_LEAKAGE_COLUMNS`, `ml_v2_dataset.csv`.
- **Execution Steps**:
  1. Assert `set(ML_FEATURE_COLUMNS).isdisjoint(FORBIDDEN_LEAKAGE_COLUMNS)`.
  2. Assert `set(ML_V2_FEATURE_COLUMNS).isdisjoint(FORBIDDEN_LEAKAGE_COLUMNS)`.
  3. Call `_split_train_val_test_by_vehicle(ml_v2_df, seed=42)`.
  4. Verify `train_vehicles ∩ val_vehicles == ∅`, `train_vehicles ∩ test_vehicles == ∅`, `val_vehicles ∩ test_vehicles == ∅`, and all 6 `SUPPORTED_ATTACK_TYPES` are present in `test_df`.
- **Expected Result**: Zero leakage columns in feature matrices; `vehicle_overlap == 0` across Train (`36` vehicles), Validation (`12`), and Test (`12`); all 6 attack categories present in held-out Test.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-016`: Validation-Only Threshold Tuning & Calibrated Fusion Outperformance (Positive / Functional)
- **Module**: `MOD-10` (`src/ml/improved_detector.py`)
- **Category**: Positive / Performance (Integration)
- **Scenario**: Verify `_tune_threshold_on_val()` enforces `Validation FPR <= 0.015`, calibrated RF+Trust (`D_Calibrated_RF_Trust_Fusion`) outperforms `Original_OR_Fusion` on held-out Test F1 and FPR, and `E_Calibrated_LR_Trust_Fusion` achieves `> 0.40` recall on `FALSE_TRAFFIC_REC`.
- **Preconditions**: `results/IMPROVED_ML_COMPARISON.csv`, `results/ATTACK_WISE_DETECTION.csv`, `results/MULTI_SEED_RESULTS.csv` generated by `src/run_improved_pipeline.py`. (Automated parity: `test_improved_ml_false_rec_and_multi_seed_outputs`).
- **Input**: Persisted CSVs in `results/` plus synthetic validation arrays for `_tune_threshold_on_val()`.
- **Execution Steps**:
  1. Read `IMPROVED_ML_COMPARISON.csv` and compare `D_Calibrated_RF_Trust_Fusion` vs `Original_OR_Fusion` (`f1_score` and `false_positive_rate`).
  2. Read `ATTACK_WISE_DETECTION.csv` for `attack_type == "FALSE_TRAFFIC_REC"` and `method == "E_Calibrated_LR_Trust_Fusion"`.
  3. Read `MULTI_SEED_RESULTS.csv` and verify `route_seed.nunique() >= 3`.
- **Expected Result**: `D_Calibrated_RF_Trust_Fusion` `f1_score > Original_OR_Fusion.f1_score` and `false_positive_rate < Original_OR_Fusion.false_positive_rate`; `FALSE_TRAFFIC_REC` recall `> 0.40`; at least 3 distinct route seeds evaluated.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-017`: Split Failure Exception Handling When Attack Coverage Unsatisfiable (Error-Handling / Negative)
- **Module**: `MOD-10` (`src/ml/improved_detector.py` — `_split_train_val_test_by_vehicle`)
- **Category**: Error-Handling / Boundary-Value (Unit)
- **Scenario**: Verify `_split_train_val_test_by_vehicle()` raises `RuntimeError` cleanly rather than entering an infinite loop or returning a leaky split when all 6 attack types reside in only 1 vehicle (impossible to cover in both Val and Test).
- **Preconditions**: Synthetic DataFrame with 10 vehicles where 1 single vehicle holds all 6 distinct `attack_type` labels.
- **Input**: Synthetic 10-vehicle DataFrame with `vehicle_id` `0..9`, `is_malicious=1` and 6 attack types assigned solely to `vehicle_id="0"`.
- **Execution Steps**:
  1. Call `_split_train_val_test_by_vehicle(synthetic_df, seed=42)` inside `pytest.raises(RuntimeError)`.
- **Expected Result**: After 50 attempts, function raises `RuntimeError("Could not find a 3-way vehicle split covering all attack categories in test.")`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

---

### 16.6 Tamper-Evident SHA-256 Audit Ledger Test Cases (`MOD-11`, `MOD-12`)

#### `TC-018`: SHA-256 Hash-Chain Creation & Single-Field Tamper Localization (Security / Negative)
- **Module**: `MOD-11` (`src/audit/hash_chain.py` — `TamperEvidentAuditLog`)
- **Category**: Positive & Negative / Security (Unit)
- **Scenario**: Verify append-only SHA-256 hash chaining from `GENESIS_HASH` (`"0"*64`) validates cleanly when unmodified and detects exact record index `0` when `trust_decision` is altered.
- **Preconditions**: Fresh `TamperEvidentAuditLog()` instance. (Automated parity: `test_sha256_audit_hash_chain_and_tamper_detection`).
- **Input**:
  - Record 0: `(10.0, "v1", "CL_1", "v1", "Highly Trusted (0.90)", "", "TRUST_OK")`
  - Record 1: `(12.0, "v2", "CL_1", "v1", "Untrusted (0.31)", "FAKE1", "INTRUSION_DETECTED")`
  - Tampered copy: Record 0 `trust_decision` modified to `"Highly Trusted (0.99)"`
- **Execution Steps**:
  1. Append Records 0 and 1 to `log`.
  2. Call `ok, bad_idx, msg = TamperEvidentAuditLog.verify_records(log.records)`.
  3. Mutate `tampered[0]["trust_decision"]` and call `TamperEvidentAuditLog.verify_records(tampered)`.
- **Expected Result**: Unmodified chain returns `(True, None, "Verified 2 SHA-256 hash-chained audit records")`; tampered chain returns `(False, 0, "Hash mismatch (tampering detected) at record 0")`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-019`: Audit Log CSV Serialization & `prev_hash` Broken-Link Detection (Error-Handling / Boundary)
- **Module**: `MOD-11` (`src/audit/hash_chain.py`)
- **Category**: Error-Handling & Boundary-Value (Unit)
- **Scenario**: Verify `verify_dataframe()` handles empty logs (`0` records) and integer-float ID normalization cleanly, while `verify_csv()` detects a broken `prev_hash` chain link when a middle row is deleted.
- **Preconditions**: Temporary CSV file in `tmp_path`.
- **Input**: Empty DataFrame (`pd.DataFrame()`) and a 3-record `audit_log.csv` with row index `1` deleted.
- **Execution Steps**:
  1. Call `TamperEvidentAuditLog.verify_dataframe(pd.DataFrame())`.
  2. Build 3-record log, save via `save_csv(tmp_path / "audit.csv")`, load CSV, drop row `1`, re-save, and call `TamperEvidentAuditLog.verify_csv()`.
- **Expected Result**: Empty DataFrame returns `(True, None, "Empty audit log (0 records)")`; CSV with deleted row `1` returns `(False, 1, "Broken prev_hash link at record 1")`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

---

### 16.7 Live Simulation Monitoring & 9-Page SOC Dashboard Test Cases (`MOD-13`)

#### `TC-020`: Partial-Write CSV Trimming & Tail-Byte Streaming Reader (Error-Handling / Reliability)
- **Module**: `MOD-13` (`dashboard/components/data_loader.py` — `safe_read_live_csv`)
- **Category**: Error-Handling / Reliability (Unit)
- **Scenario**: Verify `safe_read_live_csv()` safely ignores an incomplete trailing CSV line lacking `\n` (simulating concurrent `opp_run` flush), reads completed appended rows on next poll, and accurately parses the tail window when `tail_bytes` is set.
- **Preconditions**: `tmp_path` directory available. (Automated parity: `test_safe_read_live_csv_partial_write_and_tail`).
- **Input**:
  - Write 1: header + complete row 1 + incomplete `"live_test,2.000,1"` (no `\n`)
  - Write 2: header + 3 complete rows (`vehicle_id` `"0"`, `"1"`, `"2"`)
  - Tail read: `tail_bytes=25`
- **Execution Steps**:
  1. Write partial file and call `safe_read_live_csv(p, dtype={"vehicle_id": str})`.
  2. Overwrite with 3 complete rows and call `safe_read_live_csv(p, dtype={"vehicle_id": str})`.
  3. Call `safe_read_live_csv(p, dtype={"vehicle_id": str}, tail_bytes=25)`.
- **Expected Result**: Read 1 returns exactly `1` row (`vehicle_id == "0"`) with zero `ParserError`; Read 2 returns `3` rows (`{"0", "1", "2"}`); Read 3 returns non-empty DataFrame containing `"2"`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-021`: Live Run Status State Transitions (`RUNNING`, `STALLED / STOPPED`, `STOPPED`) (Boundary-Value / State Transition)
- **Module**: `MOD-13` (`dashboard/components/data_loader.py` — `get_live_run_status`)
- **Category**: State Transition / Boundary-Value (Unit)
- **Scenario**: Verify `get_live_run_status()` accurately classifies `RUNNING` (`telem_age <= 15.0s`), `STALLED / STOPPED` (`status == "RUNNING"` but `telem_age > 15.0s`), and `STOPPED`.
- **Preconditions**: `tmp_path` containing `mobility_telemetry.csv` and `live_status.json`. (Automated parity: `test_live_status_json_running_detection`).
- **Input**:
  - `live_status.json` `{"status": "RUNNING", "sim_time": 5.0}` with fresh `mtime` (`<= 15s`)
  - Same file with `os.utime()` backdated by `20s` (`> 15s`)
  - `live_status.json` `{"status": "STOPPED", "sim_time": 200.0}`
- **Execution Steps**:
  1. Call `get_live_run_status(tmp_path, 5.0)` for fresh file.
  2. Backdate `mobility_telemetry.csv` `mtime` by 20 seconds and re-call `get_live_run_status()`.
  3. Update `live_status.json` to `"STOPPED"` and call `get_live_run_status(tmp_path, 200.0)`.
- **Expected Result**: Returns `"RUNNING"`, then `"STALLED / STOPPED"`, then `"STOPPED"` with `sim_time == 200.0`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-022`: Live Snapshot Bundle Pre-Retrieval Privacy & ML Alert Inference (Integration / Security)
- **Module**: `MOD-13` (`dashboard/components/data_loader.py` — `load_live_snapshot_bundle`)
- **Category**: Integration / Security
- **Scenario**: Verify `load_live_snapshot_bundle()` executes live `rf_calibrated_v2.joblib` alert inference while keeping `trust_authorized` empty and `latest_vehicles["temporal_trust"]` all `NaN` for `Outside Observer`, and cluster-scoped for `Cluster Head`.
- **Preconditions**: Raw run `results/runs/exp16_v2_combined/` and `models/rf_calibrated_v2.joblib` exist. (Automated parity: `test_live_status_and_pre_retrieval_privacy`).
- **Input**: `run_id="exp16_v2_combined"` queried as `"Outside Observer"` and `"Cluster Head"` (for an active cluster ID).
- **Execution Steps**:
  1. Call `b_out = load_live_snapshot_bundle("exp16_v2_combined", viewer_role="Outside Observer")`.
  2. Verify `len(b_out["trust_authorized"]) == 0`, `b_out["latest_vehicles"]["temporal_trust"].isna().all()`, and `b_out["trust_aggregate"]["record_count"] > 0`.
  3. Call `b_ch = load_live_snapshot_bundle("exp16_v2_combined", viewer_role="Cluster Head", viewer_cluster=sample_cl)` and verify `set(b_ch["trust_authorized"]["cluster_id"].unique()) == {sample_cl}`.
- **Expected Result**: Unauthorized individual trust scores are completely withheld from `Outside Observer` while live inference alerts and aggregate stats remain functional; `Cluster Head` sees strictly its own cluster's trust rows.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-023`: End-to-End 9-Page Streamlit SOC Dashboard Rendering Compatibility (System / UI)
- **Module**: `MOD-13` (`dashboard/app.py`, `dashboard/pages_impl.py`, `dashboard/components/theme.py`)
- **Category**: System / UI Compatibility
- **Scenario**: Verify all 9 sidebar pages (`0. Live Simulation` through `8. Audit & System Logs`) render without runtime exceptions, missing DataFrame columns, or broken Plotly/MapLibre bindings.
- **Preconditions**: Processed runs in `data/processed/` and raw runs in `results/runs/` exist. (Automated parity: `test_dashboard_all_9_pages_compatibility`).
- **Input**: `AppTest.from_file("dashboard/app.py", default_timeout=30)` iterating all 9 radio options.
- **Execution Steps**:
  1. Initialize `at = AppTest.from_file(str(ROOT / "dashboard" / "app.py"), default_timeout=30)` and call `at.run()`.
  2. Assert `len(at.sidebar.radio[0].options) == 9` and `"0. Live Simulation"` is present.
  3. Loop through each page `p` in `at.sidebar.radio[0].options`, calling `at.sidebar.radio[0].set_value(p).run()`, and assert `not at.exception`.
- **Expected Result**: All 9 pages render with `not at.exception` and `"trust" not in load_run_bundle(runs[0])` holds across replay pages.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

#### `TC-024`: Non-Functional Performance & Scalability Check (Pipeline & Dashboard Caching) (Non-Functional)
- **Module**: `MOD-05`, `MOD-12`, `MOD-13`
- **Category**: Non-Functional (Performance / Memory Efficiency)
- **Scenario**: Verify `parse_sumo_fcd()` uses streaming `ET.iterparse` with `elem.clear()` to keep memory bounded, `load_live_snapshot_bundle()` caps `messages.csv` reads to `262,144` bytes (`tail_bytes=262144`), and `@st.cache_data` caches static run bundles across time-slider steps.
- **Preconditions**: Processed `exp08_combined_scenario` (`fcd.xml`, `messages.csv`).
- **Input**: Full `fcd.xml` (`sample_step=1.0`) and `messages.csv` (`> 10 MB`).
- **Execution Steps**:
  1. Run `parse_sumo_fcd()` with `sample_step=1.0` and verify only integer-second timesteps are retained (`fcd_records` matches `9,964` for `exp08`).
  2. Run `safe_read_live_csv(messages_path, tail_bytes=262144)` and verify returned row count represents only the trailing ~250 KB window rather than the full multi-megabyte log.
  3. Switch `Simulation Time (s)` slider on Page 1/Page 2 and confirm `load_run_bundle()` is served from Streamlit cache without re-reading disk CSVs.
- **Expected Result**: Bounded memory footprint during XML parsing and live message tailing; instant cached slider replay across `t = 0..200s`.
- **Actual Result**: `Not Executed (Static Analysis Only)`
- **Status**: `Not Executed`

---

## 17. Defect Severity Levels

Defects discovered during test execution shall be classified using the following four-tier academic/industry severity scale aligned with the risk profile of S-IoV safety, privacy, and ML integrity.

| Severity Level | Label | Definition | S-IoV Project-Specific Examples | Target SLA / Action |
|---|---|---|---|---|
| **S1** | **Critical (Blocker)** | System crash, data corruption, security/privacy leak, or scientific invalidation (e.g., ML leakage) making testing or core research claims unusable. | - Cross-cluster trust data returned to `Outside Observer` or foreign CH<br>- `vehicle_overlap > 0` or forbidden ground-truth column in ML `X`<br>- SHA-256 hash chain fails to detect tampered row<br>- `libsiov.so` segfault / `opp_run` crash | Immediate suspension (Section 8); fix before any further testing or sign-off. |
| **S2** | **Major (High)** | Core functional failure, wrong mathematical computation, or major pipeline failure without complete system crash. | - `EventVerifier` verifies single-reporter fake event<br>- CH failure (`exp09`) fails to trigger re-election<br>- `RecommendationIntegrityEvaluator` lets single attacker poison honest IT<br>- Dashboard page raises unhandled Streamlit exception in `AppTest` | Must be resolved before Phase `PH-06` exit; no open S2 defects allowed for final submission. |
| **S3** | **Minor (Medium)** | Localized defect, partial feature gap, or non-critical discrepancy with an available workaround or documented limitation. | - RSU `VERIFIED_EVENT_ALERT` forwarding omitted from `messages.csv` TX logs<br>- Static prior `0.78` assigned to un-evaluated CHs<br>- Live ML inference using static `message_frequency=2.0` and `behaviour_change=0.0`<br>- Single SUMO micro-collision in seed `101` | Document in Defect Log / `KNOWN_LIMITATIONS.md` or fix if schedule permits. |
| **S4** | **Trivial (Cosmetic / Low)** | Visual, formatting, typo, or documentation inconsistency that does not affect functionality, metrics, or security. | - Minor CSS alignment or Plotly legend overlap in dark SOC theme<br>- Empty placeholder folders (`dashboard/assets/`, `dashboard/pages/`)<br>- Docstring wording mismatch (e.g., `"8 pages"` comment vs `9` pages in `app.py`) | Fix as low-priority cleanup or defer. |

---

## 18. Requirements Traceability Matrix (RTM)

The following RTM establishes complete bidirectional traceability from system requirements (`REQ-01`–`REQ-18`) to implemented features (`FEAT-01`–`FEAT-18`), source modules (`MOD-01`–`MOD-13`), detailed test cases (`TC-001`–`TC-024`), existing automated tests in `tests/`, and verification status.

| Req ID | Feature ID | Requirement Summary | Module(s) | Detailed Test Case(s) | Automated Test in `tests/` (if present) | Current Execution Status |
|---|---|---|---|---|---|---|
| `REQ-01` | `FEAT-01` | 60-vehicle Erlangen coupled SUMO/Veins simulation, `UTM32->WGS84` projection & ID consistency | `MOD-01`, `MOD-02`, `MOD-04`, `MOD-05` | `TC-011`, `TC-012` | `test_real_simulation_outputs_and_consistency` | `Not Executed` |
| `REQ-02` | `FEAT-02` | Multi-factor mobility-aware clustering (`comm_range`, `max_cluster_size=12`, CH score, hysteresis) | `MOD-01`, `MOD-06` | `TC-001`, `TC-002` | `test_dynamic_clustering_and_ch_failure_replacement` | `Not Executed` |
| `REQ-03` | `FEAT-03` | CH failure detection (`isVehicleFailedCH`), timeout pruning & member re-election | `MOD-01`, `MOD-02`, `MOD-06` | `TC-003`, `TC-004` | `test_dynamic_clustering_and_ch_failure_replacement` | `Not Executed` |
| `REQ-04` | `FEAT-04` | Direct (`DT`), Indirect (`IT`), and Temporal (`T(t)`) trust calculation & `[0,1]` clamping | `MOD-01`, `MOD-07` | `TC-005` | `test_trust_calculations_and_bounds` | `Not Executed` |
| `REQ-05` | `FEAT-05` | Recommendation integrity evaluation & `FALSE_TRAFFIC_REC` poisoning resistance | `MOD-01`, `MOD-07` | `TC-006` | `test_recommendation_integrity_and_poisoning_resistance` | `Not Executed` |
| `REQ-06` | `FEAT-06` | Cluster-restricted Trust Privacy Rule & pre-retrieval `TrustDataAccessService` | `MOD-01`, `MOD-07`, `MOD-13` | `TC-007`, `TC-008`, `TC-022` | `test_trust_privacy_and_dashboard_redaction`, `test_pre_retrieval_trust_privacy_enforcement` | `Not Executed` |
| `REQ-07` | `FEAT-07` | 9-category IEEE 802.11p cluster communication, MAC scalar metrics & RSU relay | `MOD-01`, `MOD-03`, `MOD-04`, `MOD-09` | `TC-012`, `TC-013`, `TC-014` | `test_real_simulation_outputs_and_consistency`, `test_omnet_scalars_and_ml_metrics_artifacts` | `Not Executed` |
| `REQ-08` | `FEAT-08` | Physical SUMO pothole deceleration (`4319352#1`) & accident stoppage/rerouting (`30350450#1`) | `MOD-01`, `MOD-02`, `MOD-04` | `TC-011` | `test_pothole_and_accident_physical_sumo_effects` | `Not Executed` |
| `REQ-09` | `FEAT-09` | Evidence-based event verification, spatial/temporal matching & single-reporter deduplication | `MOD-01`, `MOD-08` | `TC-009`, `TC-010` | `test_event_verification_deduplication_and_false_rejection` | `Not Executed` |
| `REQ-10` | `FEAT-10` | 6-type attack injection (`FALSE_SPEED`, `ON_OFF`, `FALSE_*_EVENT`, `FALSE_TRAFFIC_REC`) | `MOD-01`, `MOD-02`, `MOD-09` | `TC-006`, `TC-012`, `TC-013` | `test_real_simulation_outputs_and_consistency` | `Not Executed` |
| `REQ-11` | `FEAT-11` | Leakage-free ML feature datasets (`12`/`14` features) & vehicle-wise `GroupShuffleSplit` | `MOD-10`, `MOD-12` | `TC-015`, `TC-017` | `test_no_data_leakage_in_ml_features` | `Not Executed` |
| `REQ-12` | `FEAT-12` | Calibrated Trust+ML fusion (V2), validation-only tuning & multi-seed generalization (`42,101,203,303`) | `MOD-10`, `MOD-12` | `TC-016` | `test_omnet_scalars_and_ml_metrics_artifacts`, `test_improved_ml_false_rec_and_multi_seed_outputs` | `Not Executed` |
| `REQ-13` | `FEAT-13` | Tamper-evident SHA-256 hash-chained audit log & exact-index tamper detection | `MOD-11`, `MOD-12` | `TC-018`, `TC-019` | `test_sha256_audit_hash_chain_and_tamper_detection`, `test_real_simulation_outputs_and_consistency` | `Not Executed` |
| `REQ-14` | `FEAT-14` | End-to-end V1 (`run_pipeline.py`) & V2 (`run_improved_pipeline.py`) export & plotting | `MOD-05`, `MOD-12` | `TC-012`, `TC-016`, `TC-024` | `test_dashboard_data_loading`, `test_improved_ml_false_rec_and_multi_seed_outputs` | `Not Executed` |
| `REQ-15` | `FEAT-15` | Live CSV partial-write safety, `tail_bytes` reading & `live_status.json` monitoring | `MOD-02`, `MOD-13` | `TC-020`, `TC-021` | `test_safe_read_live_csv_partial_write_and_tail`, `test_live_status_json_running_detection` | `Not Executed` |
| `REQ-16` | `FEAT-16` | 9-page Dark SOC Streamlit dashboard rendering (`0. Live Simulation` – `8. Audit & System Logs`) | `MOD-13` | `TC-023` | `test_dashboard_data_loading`, `test_dashboard_all_9_pages_compatibility` | `Not Executed` |
| `REQ-17` | `FEAT-17` | Live ML risk scoring (`rf_calibrated_v2.joblib`) & privacy-scoped snapshot enrichment | `MOD-13` | `TC-022` | `test_live_status_and_pre_retrieval_privacy` | `Not Executed` |
| `REQ-18` | `FEAT-18` | Non-functional performance: streaming XML `iterparse`, bounded CSV tailing & Streamlit caching | `MOD-05`, `MOD-10`, `MOD-13` | `TC-020`, `TC-024` | `test_safe_read_live_csv_partial_write_and_tail` | `Not Executed` |

---

### Document Sign-Off (Academic Submission Block)

| Role | Name | Signature | Date |
|---|---|---|---|
| **Prepared By (Student / Team)** | `[Student / Team Member Name(s)]` | `______________________` | `[Date]` |
| **Reviewed By (Test Lead)** | `[Test Lead Name]` | `______________________` | `[Date]` |
| **Approved By (Faculty / Instructor)** | `[Instructor / Advisor Name]` | `______________________` | `[Date]` |
