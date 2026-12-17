# Enhancing Vehicular Network Reliability Through Dynamic Trust Evaluation

**A Trust-Aware Machine Learning Approach for Intrusion Detection in the Internet of Vehicles (IoV)**

**Complete Technical Documentation of the Implemented S-IoV Research Prototype**

---

**Project Title:** Enhancing Vehicular Network Reliability Through Dynamic Trust Evaluation  
**Research Focus:** A Trust-Aware Machine Learning Approach for Intrusion Detection in the Internet of Vehicles (IoV)  
**System Type:** Simulation-Based Research Prototype (Coupled SUMO + OMNeT++/Veins + Python ML + Audit + Streamlit SOC Dashboard)  
**Road Network:** Erlangen, Germany (`erlangen.net.xml`, `60` vehicles)  
**Date:** December 2026  

---

## Table of Contents

- [List of Figures](#list-of-figures)
- [List of Tables](#list-of-tables)
- [Chapter 1: Introduction](#chapter-1-introduction)
  - [1.1 Project Overview and Motivation](#11-project-overview-and-motivation)
  - [1.2 Implemented Contributions and System Scope](#12-implemented-contributions-and-system-scope)
  - [1.3 Organisation of the Report](#13-organisation-of-the-report)
- [Chapter 2: Problem Statement and System Objectives](#chapter-2-problem-statement-and-system-objectives)
  - [2.1 Problem Statement](#21-problem-statement)
  - [2.2 Implemented Objectives and Verification Status](#22-implemented-objectives-and-verification-status)
- [Chapter 3: Requirements Specification and Project Structure](#chapter-3-requirements-specification-and-project-structure)
  - [3.1 Functional and Non-Functional Requirements](#31-functional-and-non-functional-requirements)
  - [3.2 Hardware and Software Requirements](#32-hardware-and-software-requirements)
  - [3.3 Actual Project Directory Structure and Key Source Files](#33-actual-project-directory-structure-and-key-source-files)
- [Chapter 4: System Design and Methodology](#chapter-4-system-design-and-methodology)
  - [4.1 System Architecture](#41-system-architecture)
  - [4.2 SUMO–OMNeT++–Veins Integration](#42-sumoomnetveins-integration)
  - [4.3 Vehicle Communication Protocol](#43-vehicle-communication-protocol)
  - [4.4 Dynamic Clustering and Cluster-Head Selection](#44-dynamic-clustering-and-cluster-head-selection)
  - [4.5 Dynamic Trust Evaluation and Recommendation Integrity](#45-dynamic-trust-evaluation-and-recommendation-integrity)
  - [4.6 Trust Privacy Architecture](#46-trust-privacy-architecture)
  - [4.7 Mathematical Formulations](#47-mathematical-formulations)
  - [4.8 Data Flow Diagrams](#48-data-flow-diagrams)
- [Chapter 5: Implementation](#chapter-5-implementation)
  - [5.1 Datasets, Data Sources, and Experiment Configurations](#51-datasets-data-sources-and-experiment-configurations)
  - [5.2 Open-Source Libraries and Frameworks](#52-open-source-libraries-and-frameworks)
  - [5.3 Attack Scenarios Implemented](#53-attack-scenarios-implemented)
  - [5.4 Machine Learning Models, Hyperparameters, and Trust–ML Fusion](#54-machine-learning-models-hyperparameters-and-trustml-fusion)
  - [5.5 Core Algorithms](#55-core-algorithms)
  - [5.6 SHA-256 Tamper-Evident Audit Mechanism](#56-sha-256-tamper-evident-audit-mechanism)
  - [5.7 Streamlit Cybersecurity Operations Centre Dashboard](#57-streamlit-cybersecurity-operations-centre-dashboard)
- [Chapter 6: Experimental Results and Analysis](#chapter-6-experimental-results-and-analysis)
  - [6.1 System Outputs and Verified Capabilities](#61-system-outputs-and-verified-capabilities)
  - [6.2 Performance Visualization](#62-performance-visualization)
  - [6.3 Quantitative Result Analysis](#63-quantitative-result-analysis)
  - [6.4 Limitations of the Current Implementation](#64-limitations-of-the-current-implementation)
- [Chapter 7: Conclusion](#chapter-7-conclusion)
  - [7.1 Summary of Implemented System and Verified Findings](#71-summary-of-implemented-system-and-verified-findings)

---

## List of Figures

- **Figure 4.1:** High-Level Three-Layer System Architecture
- **Figure 4.2:** Dynamic Clustering, Cluster-Head Election, and Trust Evaluation Workflow
- **Figure 4.3:** Context-Level Data Flow Diagram (Level-0 DFD)
- **Figure 4.4:** Level-1 Data Flow Diagram of Simulation, Preprocessing, ML, Audit, and Dashboard Components
- **Figure 4.5:** Level-2 Data Flow Diagram for Intra-Cluster Trust, Recommendation Integrity, and Calibrated ML Fusion
- **Figure 5.1:** SHA-256 Tamper-Evident Audit Hash-Chain Structure
- **Figure 6.1:** Baseline V1 Intrusion Detection Model and Trust–ML Comparison (`results/plots/ml_comparison.png`)
- **Figure 6.2:** Dynamic Temporal Trust Evolution in `exp08_combined_scenario` (`results/plots/trust_evolution_exp08.png`)
- **Figure 6.3:** Random Forest Gini Feature Importance in V1 (`results/plots/feature_importance.png`)
- **Figure 6.4:** Improved V2 8-Method Intrusion Detection Comparison on Held-Out Vehicles (`results/plots/improved_ml_comparison.png`)
- **Figure 6.5:** Confusion Matrices for Key V2 Detection Methods (`results/plots/improved_confusion_matrices.png`)
- **Figure 6.6:** Attack-Wise Held-Out Detection Recall Across All Six Attack Types (`results/plots/attack_wise_detection.png`)
- **Figure 6.7:** Multi-Seed Generalization Stability Across Independent Erlangen Route Seeds (`results/plots/multi_seed_stability.png`)

## List of Tables

- **Table 2.1:** Summary of Implemented Project Objectives and Verification Status
- **Table 3.1:** Functional Requirements Specification (`FR-01` to `FR-12`)
- **Table 3.2:** Non-Functional Requirements and Verified Observations
- **Table 3.3:** Verified Software Stack, Versions, and Project Roles
- **Table 3.4:** Important Project Source Files and Responsibilities
- **Table 4.1:** Nine-Category IEEE 802.11p S-IoV Message Protocol (`SIOVMsgCategory`)
- **Table 4.2:** Pre-Retrieval Trust Privacy Access Matrix (`TrustDataAccessService` and Protocol Rules)
- **Table 5.1:** Baseline V1 and Improved V2/Multi-Seed Simulation Configurations (`exp01`–`exp25`)
- **Table 5.2:** Datasets, Formats, Sources, and Key Attributes
- **Table 5.3:** Observable Machine-Learning Feature Sets (`ML_FEATURE_COLUMNS` and `ML_V2_FEATURE_COLUMNS`)
- **Table 5.4:** Implemented Attack Scenarios and Behavioral Profiles
- **Table 5.5:** Model Hyperparameters and Validation-Tuned Fusion Rules
- **Table 5.6:** Nine-View Streamlit SOC Dashboard Pages and Data Sources
- **Table 6.1:** Baseline V1 Simulation Suite Summary (`exp01`–`exp10`)
- **Table 6.2:** Improved V2 and Multi-Seed Simulation Suite Summary (`exp11`–`exp25`)
- **Table 6.3:** Baseline V1 ML and Trust-Comparison Metrics (`results/ml_metrics.json`)
- **Table 6.4:** Improved V2 8-Method Comparison on Held-Out Test Vehicles (`results/IMPROVED_ML_COMPARISON.csv`)
- **Table 6.5:** Attack-Wise Recall on Held-Out Test Vehicles (`results/ATTACK_WISE_DETECTION.csv`)
- **Table 6.6:** Multi-Seed Generalization Metrics for Seeds 42, 203, and 303 (`results/MULTI_SEED_RESULTS.csv`)
- **Table 6.7:** Deterministic Reproducibility Comparison (`results/runs/` vs. `results/audit_repro/`)

---

# Chapter 1: Introduction

## 1.1 Project Overview and Motivation

The **Internet of Vehicles (IoV)** extends Vehicular Ad-Hoc Networks (VANETs) into a connected transportation environment where vehicles exchange kinematic telemetry, road-hazard alerts, and peer trust assessments over wireless channels. Within this prototype, vehicles communicate directly with neighboring vehicles via **Vehicle-to-Vehicle (V2V)** IEEE 802.11p wireless frames and interact with roadside infrastructure via **Vehicle-to-Infrastructure (V2I)** relaying through a stationary **Roadside Unit (RSU)** (`rsu[0]`).

Reliable communication is essential for Intelligent Transportation Systems because vehicles act on received messages—for example, decelerating when approaching a reported pothole or rerouting away from a reported accident. However, open vehicular networks are vulnerable to insider misbehavior where authenticated or participating vehicles transmit misleading data:

- **False Speed Manipulation:** An attacker broadcasts an inflated speed (e.g., `actual_speed + 16.5 m/s` in `exp05_false_speed_attack`) to distort traffic-state estimation.
- **False Hazard Reports:** An attacker transmits fabricated `ACCIDENT`, `POTHOLE`, or `ROAD_HAZARD` warnings (`exp07`, `exp08`, `exp10`, `exp15`, `exp16`–`exp25`) to trigger unwarranted braking or detours.
- **On-Off Intermittent Misbehavior:** A strategic node alternates between honest and malicious reporting across a `30.0 s` duty cycle (`exp06`, `exp13`) so its trust score partially recovers during honest intervals.
- **False Traffic Recommendations (Bad-Mouthing):** An attacker reports honest ego speeds while injecting poisoned low peer trust recommendations (`0.05`) in intra-cluster reports (`exp07`, `exp14`, `exp19`, `exp22`, `exp25`) to degrade honest neighbors' indirect trust.

Relying solely on standalone trust evaluation produces slow reaction times (mean detection latency of `34.750 s` to `38.429 s` in our benchmarks) and low recall against intermittent or short-duration attacks. Conversely, uncalibrated Machine Learning (ML) models without trust context or probability calibration can suffer elevated false-positive rates (`760` false positives for balanced Random Forest in V1). Furthermore, sharing raw trust tables globally across all clusters exposes private behavioral assessments, and uncorroborated single-vehicle hazard broadcasts enable trivial false-event disruption.

To investigate these challenges systematically, this project implements a **simulation-based S-IoV research prototype** combining coupled SUMO `1.22.0` traffic simulation and OMNeT++ `6.3.0` / Veins `5.3.1` IEEE 802.11p networking over the Erlangen road network (`60` vehicles) with mobility-aware clustering, cluster-restricted dynamic trust management, recommendation-integrity evaluation, calibrated Trust + ML intrusion detection, SHA-256 hash-chained audit logging, and a 9-view Streamlit Cybersecurity Operations Centre (SOC) dashboard.

## 1.2 Implemented Contributions and System Scope

All capabilities documented in this report have been inspected directly in the repository source code, configuration files, datasets, and saved experiment outputs:

1. **Coupled Erlangen Mobility and IEEE 802.11p Network Simulation (`simulation/`):** Executed 25 coupled runs (`exp01`–`exp25`) across 4 deterministic SUMO route seeds (`42`, `101`, `203`, `303`) with `60` loaded and inserted vehicles per run over `200 s` (`0.1 s` SUMO step, `1.0 s` Veins tick).
2. **Mobility-Aware Clustering and Cluster-Head Recovery (`SIOVVehicleApp.cc`, `src/clustering/engine.py`):** Implemented 5-factor clustering suitability (`commRange = 400 m` default, `maxClusterSize = 12`, hysteresis `0.15`, residence `5.0 s`) and 4-factor CH scoring (`chTrustThreshold = 0.50`, handoff hysteresis `0.12`, leadership grace `6.0 s`), verified under forced CH failure in `exp09_ch_failure`.
3. **Cluster-Restricted Dynamic Trust and Recommendation-Integrity Defense (`SIOVVehicleApp.cc`, `src/trust/engine.py`):** Implemented Direct Trust (`DT`), Indirect Trust (`IT`), Combined Trust (`CT`), and Dynamic Temporal Trust (`T(t)`), plus Version 2 (`exp11`–`exp25`) `RecommendationIntegrityEvaluator` tracking `recCredibility` and `recDeviation` to isolate bad-mouthing recommendations (`FALSE_TRAFFIC_REC`).
4. **Protocol and Pre-Retrieval Trust Privacy (`SIOVVehicleApp.cc`, `src/trust/engine.py`, `dashboard/components/data_loader.py`):** Enforced private CH `memberTrustTable`, member-scoped `TRUST_FEEDBACK`, `trustFeedbackScore = -1.0` on inter-cluster `VERIFIED_EVENT_ALERT` frames, and `TrustDataAccessService` pre-retrieval authorization (`Cluster Head`, `Cluster Member`, `Outside Observer`).
5. **Physical Hazard Interaction and Corroborated Dissemination (`SIOVCoordinator.cc`, `SIOVVehicleApp.cc`, `SIOVRsuApp.cc`, `src/events/verifier.py`):** Coupled physical SUMO potholes (`4319352#1`) and accidents (`30350450#1`) with multi-reporter corroboration (`>= 2` unique reporters within `120 m`, weighted support `>= 1.15`) and SUMO `changeRoute()` rerouting.
6. **Six-Type Attack Injection and Leakage-Free Calibrated ML Fusion (`src/ml/detector.py`, `src/ml/improved_detector.py`):** Built vehicle-wise `GroupShuffleSplit` pipelines (`0` vehicle overlap) over 12 features (`97,732` V1 rows) and 14 features (`145,700` V2 rows), evaluating Trust-Only, Logistic Regression, Random Forest, Isolation Forest (V1), and validation-tuned calibrated Trust + ML fusion across multiple route seeds.
7. **SHA-256 Tamper-Evident Audit Logging (`src/audit/hash_chain.py`):** Generated and verified chronological local `prev_hash` $\to$ `current_hash` audit chains (`audit_log.csv`) for all 25 runs.
8. **9-View Dark SOC Streamlit Dashboard (`dashboard/`):** Implemented `Page 0` (live disk-polling monitor reading `results/runs/<run_id>/`) and `Pages 1–8` (recorded-run replay and analytics with Erlangen `erlangen.net.xml` road geometry and privacy-enforced views).

## 1.3 Organisation of the Report

- **Chapter 2** states the technical problem and lists project objectives alongside their verified completion status.
- **Chapter 3** documents functional and non-functional requirements, the verified software stack, hardware status, and the actual repository directory and file structure.
- **Chapter 4** explains the system architecture, SUMO–OMNeT++–Veins coupling, 9-category message protocol, clustering, trust evaluation, privacy architecture, exact mathematical formulations, and Data Flow Diagrams.
- **Chapter 5** details the datasets, 25 simulation configurations, open-source frameworks, 6 attack models, ML architectures and hyperparameters, core algorithms in pseudocode, SHA-256 audit mechanism, and Streamlit dashboard.
- **Chapter 6** presents verified experimental outputs, plots, confusion matrices, attack-wise and multi-seed metrics, reproducibility checks, and observed implementation limitations.
- **Chapter 7** concludes the report by summarizing the verified system capabilities and findings.

---

# Chapter 2: Problem Statement and System Objectives

## 2.1 Problem Statement

In vehicular networks, vehicles depend on continuous V2V and V2I message exchanges while experiencing dynamic topology changes, variable link quality, and road hazards. Cryptographic identity checks alone cannot prevent an authenticated or participating insider vehicle from injecting false kinematic data (inflated speeds), fabricating road hazards (fake accidents or potholes), alternating between honest and malicious phases (`ON_OFF`), or submitting poisoned peer recommendations (`FALSE_TRAFFIC_REC`).

Standalone dynamic trust mechanisms respond slowly because temporal smoothing averages behavior across multiple ticks, whereas uncalibrated machine-learning classifiers trained on imbalanced telemetry can generate excessive false positives on benign traffic or suffer target/entity leakage if the same vehicle appears in both training and test splits. Simultaneously, unrestricted global sharing of per-vehicle trust scores violates intra-cluster privacy, and single-reporter hazard propagation allows malicious disruption of routing.

This project addresses these coupled challenges in a simulation prototype by integrating: (a) mobility-aware dynamic clustering and CH election, (b) cluster-restricted dynamic trust with recommendation-integrity evaluation, (c) multi-reporter event corroboration linked to physical SUMO traffic responses, (d) vehicle-wise leakage-free calibrated Trust + ML intrusion detection, (e) local SHA-256 hash-chained audit logging, and (f) role-scoped analytics in a Streamlit SOC dashboard.

## 2.2 Implemented Objectives and Verification Status

Table 2.1 documents each objective and its verified status based strictly on the inspected codebase and saved results.

| ID | Objective | Implementation & Evidence | Status |
|---|---|---|---|
| OBJ-1 | Simulate vehicular mobility on an urban road network | Coupled SUMO `1.22.0` on Erlangen (`erlangen.net.xml`, `60` vehicles, `200 s`, `0.1 s` step) across 4 route seeds (`42`, `101`, `203`, `303`) | **Achieved** (Seed `101` had 1 collision/teleport; seeds `42`, `203`, `303` had `0`) |
| OBJ-2 | Establish IEEE 802.11p V2V and RSU-assisted V2I communication | Veins `5.3.1` `Mac1609_4` / `Decider80211p` supporting all 9 `SIOVMsgCategory` types (`SIOVVehicleApp.cc`, `SIOVRsuApp.cc`) | **Achieved** (Minor: `SIOVRsuApp` relays 1–2 alerts without CSV TX log) |
| OBJ-3 | Implement dynamic clustering and CH election with failure recovery | 5-factor suitability, 4-factor CH scoring, hysteresis, max size 12, and `exp09_ch_failure` recovery | **Achieved** |
| OBJ-4 | Evaluate direct, indirect, and dynamic temporal trust with recommendation defense | `SIOVVehicleApp.cc` and `src/trust/engine.py` computing $DT$, $IT$, $CT$, $T(t)$, `recCredibility`, and `recDeviation` | **Achieved** |
| OBJ-5 | Restrict trust data access to authorized cluster scopes | Private CH `memberTrustTable`, member-unicast `TRUST_FEEDBACK`, `trustFeedbackScore = -1.0` inter-cluster alerts, `TrustDataAccessService` | **Achieved** (Caveat: `SIOVCoordinator` writes offline `trust_decisions.csv` for ML training) |
| OBJ-6 | Model physical road hazards and 6 attack types | SUMO pothole (`4319352#1`) and accident (`30350450#1` + reroute), plus `FALSE_SPEED`, `ON_OFF`, `FALSE_ROAD_EVENT`, `FALSE_ACCIDENT`, `FALSE_POTHOLE`, `FALSE_TRAFFIC_REC` | **Achieved** |
| OBJ-7 | Evaluate ML and Trust + ML fusion without data leakage | Vehicle-wise `GroupShuffleSplit` (`0` overlap), V1 (`97,732` rows) & V2 (`145,700` rows, 36/12/12 split, calibrated fusion) | **Partially Achieved** (`FALSE_SPEED` & `ON_OFF` 100% recall, `FALSE_TRAFFIC_REC` 53.46%, but `FALSE_POTHOLE` remains 0.0% recall) |
| OBJ-8 | Record security decisions in tamper-evident SHA-256 audit logs | Chronological `audit_log.csv` per run verified from `GENESIS_HASH` across all 25 runs | **Achieved** |
| OBJ-9 | Visualize and inspect system analytics via dashboard | 9-view Streamlit Dark SOC dashboard (`Page 0` live disk-polling + `Pages 1–8` replay) | **Achieved** (Live view polls disk CSVs rather than direct `opp_run` network sockets) |

*Table 2.1: Summary of Implemented Project Objectives and Verification Status.*

---

# Chapter 3: Requirements Specification and Project Structure

## 3.1 Functional and Non-Functional Requirements

### 3.1.1 Functional Requirements

| Req. ID | Title | Implemented Functional Behavior | Verification Evidence |
|---|---|---|---|
| **FR-01** | Vehicle Creation & Mobility | Load and insert `60` vehicles on Erlangen routes (`0–200 s`, `0.1 s` SUMO step) synchronized with OMNeT++ nodes via TraCI (`1.0 s` update interval). | `summary.xml`, `fcd.xml`, `run_metadata.json` (`loaded=60, inserted=60`), `test_real_simulation_outputs_and_consistency`. |
| **FR-02** | V2V & RSU Communication | Transmit and receive 9 `SIOVMessage` categories over IEEE 802.11p (`5.890 GHz`, `20 mW`, `6 Mbps`); `SIOVRsuApp` relays unseen `VERIFIED_EVENT_ALERT` frames once. | `.sca` scalars vs. `messages.csv`, `summarize_messages()`, `exp03`/`exp04`/`exp08`/`exp10` (`9/9` categories). |
| **FR-03** | Dynamic Cluster Formation | Form clusters within `commRange` (`400 m` default; `280 m` in `exp02`), max capacity `12`, using 5-factor suitability and `0.15` / `5.0 s` switch hysteresis. | `clusters.csv`, `SIOVVehicleApp::updateClusteringAndElection`, `test_dynamic_clustering_and_ch_failure_replacement`. |
| **FR-04** | Cluster-Head Election & Recovery | Elect CHs (`T >= 0.50`) using 4-factor score, enforce `0.12` / `6.0 s` handoff hysteresis, merge small clusters (`<= 2` members), and recover from CH failure. | `exp09_ch_failure` (`elections.csv` `CH_TIMEOUT_OR_FAILURE`, vehicle `44` `CH_FAILED`). |
| **FR-05** | Trust Computation & Integrity | Update $CR$, $MC$, $BC$, $DT$, peer-filtered $IT$, $CT$, and $T(t)$ every `1 s`, plus V2 `recCredibility` and `recDeviation` tracking. | `SIOVVehicleApp::evaluateMemberTrustAndSendFeedback`, `test_trust_calculations_and_bounds`, `test_recommendation_integrity_and_poisoning_resistance`. |
| **FR-06** | Pre-Retrieval Trust Privacy | Isolate `memberTrustTable` per CH, unicast `TRUST_FEEDBACK`, set `trustFeedbackScore = -1.0` on alerts, and filter `trust.csv` in `TrustDataAccessService` prior to UI return. | `summarize_messages()` (`privacy_leaks_detected=0`), `test_pre_retrieval_trust_privacy_enforcement`. |
| **FR-07** | Event Corroboration & Dissemination | Slow vehicles at SUMO pothole (`4319352#1`) and halt vehicle at accident (`30350450#1`); verify reports with `>= 2` unique reporters & support `>= 1.15`; reroute via `changeRoute`. | `exp03`, `exp04`, `exp08` `events.csv` & `fcd.csv`, `test_pothole_and_accident_physical_sumo_effects`. |
| **FR-08** | Attack Injection | Parse `attackerSpec` in `SIOVCoordinator` to activate 6 attack behaviors across configured `[start, end]` intervals and log ground truth to `attacks.csv`. | `omnetpp.ini`, `SIOVCoordinator::getActiveAttack`, `attacks.csv`. |
| **FR-09** | Dataset Export & Preprocessing | Parse SUMO XMLs and OMNeT++ `.sca`/CSVs, convert UTM32 to WGS84 (`pyproj`), verify ID consistency, and build `ml_dataset.csv` and `ml_v2_dataset.csv`. | `src/data_collection/pipeline.py`, `run_metadata.json`, `test_no_data_leakage_in_ml_features`. |
| **FR-10** | ML Training, Calibration & Fusion | Split strictly by `vehicle_id` (`GroupShuffleSplit`), train RF/LR/Isolation Forest, fit 3-fold `CalibratedClassifierCV` inside `Train`, and tune fusion on `Validation`. | `results/ml_metrics.json`, `results/improved_ml_comparison.json`, `.joblib` artifacts, `test_improved_ml_false_rec_and_multi_seed_outputs`. |
| **FR-11** | Audit Logging & Verification | Build chronological SHA-256 hash chains (`audit_log.csv`) per run and verify every `prev_hash` $\to$ `current_hash` transition from `GENESIS_HASH`. | `results/audit_verification.json`, `v2_experiment_summary.csv`, `test_sha256_audit_hash_chain_and_tamper_detection`. |
| **FR-12** | SOC Dashboard Analytics | Provide 9 Streamlit pages (`0` live disk-polling monitor + `1–8` replay) rendering Erlangen road geometry, clusters, trust, events, ML metrics, and audit checks. | `dashboard/app.py`, `dashboard/pages_impl.py`, `test_dashboard_data_loading`, `AppTest` verification. |

*Table 3.1: Functional Requirements Specification (`FR-01` to `FR-12`).*

### 3.1.2 Non-Functional Requirements

| Quality Attribute | Verified Evidence & Observations in Implementation |
|---|---|
| **Performance** | Mean IEEE 802.11p end-to-end packet delays range from `0.0637 ms` (`exp03`) to `0.1111 ms` (`exp04`). Mean test-set intrusion detection latency dropped from `38.429 s` (V1 Trust-Only) / `34.750 s` (V2 Trust-Only) to `17.875 s` (`E`) and `18.000 s` (`D`). Simulation wall-clock runtime is not logged. |
| **Scalability** | Cluster capacity is capped at `maxClusterSize = 12` to bound per-CH tick evaluation. All experiments evaluate a fixed `60`-vehicle fleet; larger fleet sizes (`> 60`) have not been benchmarked. |
| **Reliability** | `exp09_ch_failure` verifies silent CH timeout detection (`neighborTimeout = 3.5 s`) and automatic `CH_TIMEOUT_OR_FAILURE` recovery; event verification deduplicates repeated reports and expires uncorroborated claims (`4.0 s` / `10.0 s`). |
| **Security & Integrity** | Zero cross-cluster trust leaks in C++ messages; `FORBIDDEN_LEAKAGE_COLUMNS` excluded from ML features; `0` vehicle overlap across splits; 100% valid SHA-256 audit chains across all 25 runs (`5,131`–`5,986` records in V1 runs). |
| **Maintainability** | Modular separation across C++ (`simulation/src/`), Python domain packages (`src/clustering`, `src/trust`, `src/events`, `src/communication`, `src/attacks`, `src/ml`, `src/audit`, `src/data_collection`), UI (`dashboard/`), and `pytest` (`tests/`). |
| **Reproducibility** | Deterministic OMNeT++ `seed-set` (`42`–`51`, `101`–`305`), deterministic SUMO routes (`42`, `101`, `203`, `303`), and `random_state = 42` reproduce `exp01` and `exp08` row-for-row identically (`results/audit_repro/`). |
| **Privacy** | `TrustDataAccessService` excludes unauthorized trust rows prior to UI return (`0` rows returned for `Outside Observer`); only non-identifying aggregate metrics are exposed outside authorized scopes. |
| **Usability** | Dark SOC theme, sidebar run/time/role controls, interactive Erlangen MapLibre overlays, and one-click SHA-256 tamper testing in Page 8. |

*Table 3.2: Non-Functional Requirements and Verified Observations.*

## 3.2 Hardware and Software Requirements

### Hardware Requirements

- **Exact Hardware Used During Development:** **Not available in the current implementation/evidence.** The repository records software versions and OS details (`EXPERIMENT_REPRODUCIBILITY.md`), but does not document CPU, RAM, GPU, or storage hardware specifications.
- **Recommended Hardware (Advisory Only):** A multi-core x86_64 processor (4+ cores), 8–16 GB RAM (to host Windows 11 alongside WSL2 Linux running SUMO and OMNeT++), and 10+ GB free storage for raw `.sca`/FCD XMLs and processed CSV datasets.

### Software Requirements

All listed software components and versions are verified directly from `EXPERIMENT_REPRODUCIBILITY.md`, `requirements.txt`, `omnetpp.ini`, and module imports:

| Software / Library | Verified Version | Environment | Role in the Implemented System |
|---|---|---|---|
| Windows 11 | `10.0.26300-SP0` | Host OS | Executes Python ETL, ML training, audit verification, `pytest`, and Streamlit |
| WSL2 (`opp_env`) | Linux `6.6.90` x86_64 | Simulation OS | Compiles `libsiov.so` and runs coupled SUMO + OMNeT++/Veins simulations |
| OMNeT++ | `6.3.0` (`251110-bb3d6a4731`) | WSL2 | Discrete-event network simulator (`opp_run -u Cmdenv`) |
| Veins | `5.3.1` | WSL2 | IEEE 802.11p MAC/PHY (`Mac1609_4`, `Decider80211p`), `SimpleObstacleShadowing`, `veins_launchd`, TraCI |
| INET | `4.6.0` | WSL2 | Loaded in `opp_env` workspace (`~/vanet-workspace`) |
| Eclipse SUMO | `1.22.0` | WSL2 + Host | Microscopic road traffic simulation (`erlangen.net.xml`, `randomTrips.py`, `duarouter`) |
| Python | `3.13.7` | Host | Core analytics, ML, audit, and dashboard runtime |
| Pandas | `2.3.3` | Python | Tabular CSV ingestion, grouping, merging, and dataset export |
| NumPy | `2.4.2` | Python | Vectorized numeric calculations and vehicle-cluster bootstrap CIs |
| Scikit-learn | `1.9.1` | Python | `RandomForestClassifier`, `LogisticRegression`, `IsolationForest`, `CalibratedClassifierCV`, `StandardScaler`, `GroupShuffleSplit` |
| Joblib | `1.6.0` | Python | Serializes and loads trained `.joblib` ML models |
| PyProj | `3.8.0` | Python | Projects SUMO UTM Zone 32N `(x, y)` to WGS84 `(lat, lon)` (`EPSG:4326`) |
| `sumolib` | `1.28.0` (`>=1.22.0` req.) | Python | Reads road network edge geometries from `erlangen.net.xml` |
| Matplotlib | `3.10.8` | Python | Exports static research figures to `results/plots/` |
| Plotly | `6.6.0` | Python | Renders interactive MapLibre maps and SOC charts in Streamlit |
| Streamlit & `streamlit-autorefresh` | `1.55.0` (`>=1.0.1` autorefresh) | Python | Serves the 9-view Dark SOC dashboard (`dashboard/app.py`) |
| Pytest | `9.2.0` | Python | Runs the automated validation suite (`tests/test_siov_framework.py`) |
| SciPy | `>=1.13.0` (`requirements.txt`) | Python | Numerical dependency required alongside Scikit-learn |

*Table 3.3: Verified Software Stack, Versions, and Project Roles.*

## 3.3 Actual Project Directory Structure and Key Source Files

Based on verified workspace inspection, the repository is structured as follows:

```text
siov-research/
├── README.md                          # Project overview and exact execution commands
├── ARCHITECTURE.md                    # High-level layered architecture & privacy design notes
├── requirements.txt                   # Python package dependencies
├── KNOWN_LIMITATIONS.md               # Honest limitation log for V1 baseline
├── RESEARCH_VALIDATION_REPORT.md      # Independent V1 audit & verification report
├── EXPERIMENT_REPRODUCIBILITY.md      # V1 software versions, seeds, and repro results
├── FINAL_IMPROVEMENT_REPORT.md        # V2 & multi-seed benchmark summary
├── PRIVACY_VALIDATION_REPORT.md       # Pre-retrieval trust privacy audit report
├── UPDATED_RESEARCH_METHODOLOGY.md    # V2 recommendation-integrity & calibration methodology
├── UPDATED_EXPERIMENT_REPRODUCIBILITY.md # V2 & multi-seed route/command specification
├── SESSION_RESUME_STATUS.md           # Development checkpoint documentation
├── IMPROVED_ML_COMPARISON.csv         # V2 8-method held-out test metrics (copy)
├── MULTI_SEED_RESULTS.csv             # V2 multi-seed breakdown (copy)
├── ATTACK_WISE_DETECTION.csv          # V2 per-attack recall breakdown (copy)
├── METRIC_VERIFICATION.csv            # Verified audit checklist across core components
├── simulation/
│   ├── run_sim.sh                     # Coupled SUMO + Veins opp_run execution script
│   ├── src/
│   │   ├── SIOVMessage.msg            # 9-category IEEE 802.11p packet definition
│   │   ├── SIOVCoordinator.h/.cc/.ned # Global hazard, attack, and CSV telemetry module
│   │   ├── SIOVVehicleApp.h/.cc/.ned  # Core vehicle clustering, trust, event, attack logic
│   │   ├── SIOVRsuApp.cc              # RSU VERIFIED_EVENT_ALERT relay module
│   │   └── libsiov.so                 # Compiled Veins extension shared library
│   ├── scenarios/erlangen/
│   │   ├── omnetpp.ini                # 25 experiment configs (exp01..exp25)
│   │   ├── SIOVErlangenScenario.ned   # Network topology (rsu[1], coordinator, Scenario)
│   │   ├── erlangen.net.xml           # Erlangen SUMO road network
│   │   ├── erlangen.poly.xml          # Building polygons for obstacle shadowing
│   │   ├── config.xml & antenna.xml   # 802.11p pathloss, shadowing, decider, antenna
│   │   └── erlangen_60*.rou.xml       # 60-vehicle routes (seeds 42, 101, 203, 303)
│   └── backup/                        # Pre-improvement and Veins baseline backups
├── src/
│   ├── run_pipeline.py                # V1 export, ML training, audit & plotting runner
│   ├── run_improved_pipeline.py       # V2 & multi-seed export, calibration & plotting runner
│   ├── data_collection/pipeline.py    # SUMO XML & OMNeT++ .sca parser + WGS84 projection
│   ├── clustering/engine.py           # Python DynamicClusterManager & suitability scoring
│   ├── trust/engine.py                # DT/IT/Temporal trust, RecIntegrity, TrustDataAccessService
│   ├── communication/analytics.py     # 9-category message metrics & privacy leak check
│   ├── events/verifier.py             # Python EventVerifier corroboration engine
│   ├── attacks/validator.py           # 6 attack type registry & summary helper
│   ├── ml/detector.py                 # V1 ML pipeline (12 features, 70/30 vehicle split)
│   ├── ml/improved_detector.py        # V2 ML pipeline (14 features, 60/20/20 calibrated fusion)
│   └── audit/hash_chain.py            # SHA-256 TamperEvidentAuditLog builder & verifier
├── dashboard/
│   ├── app.py                         # Main Streamlit SOC entry point (Pages 0–8)
│   ├── pages_impl.py                  # Renderers for all 9 dashboard views
│   └── components/
│       ├── data_loader.py             # Cached replay + uncached live CSV & privacy loaders
│       └── theme.py                   # Dark SOC styling, KPI cards & cluster color palette
├── tests/
│   └── test_siov_framework.py         # Automated pytest suite (13 test functions)
├── data/processed/
│   ├── exp01..exp25/                  # Per-run enriched CSVs, audit_log.csv, run_metadata.json
│   ├── ml_dataset.csv                 # V1 ML dataset (97,732 rows, 12 features)
│   └── ml_v2_dataset.csv              # V2 ML dataset (145,700 rows, 14 features)
├── models/                            # Saved .joblib models (incl. rf_calibrated_v2.joblib, lr_calibrated_v2.joblib)
├── results/
│   ├── runs/exp01..exp25/             # Raw SUMO + OMNeT++ + coordinator outputs
│   ├── audit_repro/                   # Reproducibility re-runs for exp01 and exp08
│   ├── experiment_summary.csv         # V1 10-run summary
│   ├── v2_experiment_summary.csv      # V2 15-run summary
│   ├── ml_metrics.json                # V1 ML metrics & feature importances
│   ├── improved_ml_comparison.json    # V2 fusion parameters, metrics, CIs & importances
│   ├── audit_verification.json        # SHA-256 verification status for exp01..exp10
│   ├── ml_test_predictions.csv & improved_ml_test_predictions.csv
│   └── plots/                         # 7 generated Matplotlib PNG figures
└── documentation/                     # Project documentation deliverables
```

Table 3.4 summarizes the primary source files and their exact roles.

| Source File | Language | Primary Responsibility |
|---|---|---|
| `simulation/src/SIOVMessage.msg` | OMNeT++ MSG | Defines `SIOVMsgCategory` (1–9) and 27 custom packet fields extending `BaseFrame1609_4`. |
| `simulation/src/SIOVCoordinator.h/.cc` | C++ | Parses `attackerSpec`, manages physical pothole/accident hazards, simulates CH failure, writes `live_status.json` and 7 raw CSV logs. |
| `simulation/src/SIOVVehicleApp.h/.cc` | C++ | Implements `runTick()`, `onWSM()`, clustering, CH election, $DT$/$IT$/$T(t)$, recommendation integrity, event corroboration, and attack injection. |
| `simulation/src/SIOVRsuApp.cc` | C++ | Stationary RSU relay forwarding unseen `VERIFIED_EVENT_ALERT` messages once. |
| `src/data_collection/pipeline.py` | Python | Parses `summary.xml`, `fcd.xml`, `.sca`, projects UTM32 $\to$ WGS84, verifies ID overlap, and writes `data/processed/<run_id>/`. |
| `src/clustering/engine.py` | Python | Mirrors multi-factor dynamic clustering and CH failure recovery for standalone verification. |
| `src/trust/engine.py` | Python | Implements $DT$/$IT$/$T(t)$, `RecommendationIntegrityEvaluator`, `ClusterTrustManager`, and `TrustDataAccessService`. |
| `src/events/verifier.py` | Python | Implements `EventVerifier` deduplication, weighted support verification, and timeouts. |
| `src/ml/detector.py` & `improved_detector.py` | Python | Builds leakage-free feature datasets, performs vehicle-wise splits, trains/calibrates models, and benchmarks Trust + ML fusion. |
| `src/audit/hash_chain.py` | Python | Builds and verifies SHA-256 hash-chained `audit_log.csv` ledgers. |
| `dashboard/app.py`, `data_loader.py`, `pages_impl.py` | Python | Implements the 9-view Streamlit SOC dashboard with pre-retrieval trust privacy enforcement. |
| `tests/test_siov_framework.py` | Python | Automated `pytest` suite validating trust math, privacy, clustering, events, audit chains, leakage checks, and outputs. |

*Table 3.4: Important Project Source Files and Responsibilities.*


---

# Chapter 4: System Design and Methodology

## 4.1 System Architecture

The implemented S-IoV research prototype operates across three distinct layers connecting WSL2 network/traffic simulation with Windows Python data processing, intrusion detection, cryptographic audit logging, and Streamlit visualization.

1. **Coupled Simulation Layer (WSL2 `opp_env`):**  
   Eclipse SUMO `1.22.0` simulates microscopic vehicle motion on the Erlangen road network (`erlangen.net.xml`) over `200 s` (`0.1 s` physics step). `veins_launchd` and Veins `5.3.1` synchronize SUMO vehicle states with OMNeT++ `6.3.0` network nodes (`node[0..59]` and `rsu[0]`) every `1.0 s` via TraCI. Each vehicle runs `SIOVVehicleApp`, executing clustering, trust updates, event verification, and attack injection, while `SIOVCoordinator` records all raw telemetry, cluster snapshots, elections, trust decisions, events, messages, and ground-truth attacks to `results/runs/<run_id>/`.
2. **Python Analytics, ML & Audit Layer (`src/`):**  
   `src/data_collection/pipeline.py` ingests raw SUMO XMLs, OMNeT++ `.sca` scalars, and coordinator CSVs, projects coordinates from UTM Zone 32N to WGS84 (`EPSG:4326`), verifies 60/60 vehicle ID consistency, and writes run-tagged CSVs under `data/processed/<run_id>/`. `src/ml/detector.py` (V1) and `src/ml/improved_detector.py` (V2) construct strictly observable feature matrices, perform vehicle-wise `GroupShuffleSplit` partitioning, train/calibrate classifiers, and tune fusion thresholds on validation vehicles. `src/audit/hash_chain.py` constructs and verifies per-run SHA-256 hash-chained `audit_log.csv` files.
3. **Privacy-Enforced SOC Dashboard Layer (`dashboard/`):**  
   `dashboard/app.py` serves 9 interactive views: `Page 0` (`Live Simulation`) polls raw CSV flushes and `live_status.json` from `results/runs/<run_id>/` via `safe_read_live_csv()`, while `Pages 1–8` replay processed simulation runs from `data/processed/<run_id>/`. All trust queries route through `TrustDataAccessService` (`src/trust/engine.py`) prior to reaching UI tables or Plotly charts.

```mermaid
flowchart TB
    subgraph L1["Layer 1: Coupled Simulation Subsystem (WSL2 opp_env)"]
        SUMO["Eclipse SUMO 1.22.0\n(Erlangen Network, 60 Vehicles, 0.1s step)"]
        TRACI["Veins 5.3.1 TraCI Coupling\n(veins_launchd, 1.0s sync)"]
        OMNET["OMNeT++ 6.3.0 / IEEE 802.11p\n(SIOVVehicleApp, SIOVRsuApp)"]
        COORD["SIOVCoordinator\n(Hazard/Attack Spec & Raw CSV Logger)"]
        SUMO <-->|"Positions, Speeds,\nslowDown, changeRoute"| TRACI
        TRACI <-->|"Mobility Updates &\nTraCI Commands"| OMNET
        OMNET <-->|"Telemetry, Events,\nTrust & Attack Lookup"| COORD
    end

    subgraph L2["Layer 2: Python Processing, ML & Audit Pipeline"]
        PIPE["Data Collection Pipeline\n(XML/SCA Parsing, UTM32->WGS84)"]
        TRUST["Trust & Privacy Engine\n(DT/IT/Temporal, RecIntegrity, TrustDataAccessService)"]
        ML["ML Intrusion Detection\n(Vehicle-Wise Split, Calibrated RF/LR + Trust Fusion)"]
        AUDIT["SHA-256 Audit Ledger\n(prev_hash -> current_hash Verification)"]
        PIPE --> ML
        PIPE --> AUDIT
        ML --> AUDIT
        PIPE --> TRUST
    end

    subgraph L3["Layer 3: Streamlit SOC Dashboard"]
        LIVE["Page 0: Live Disk-Polling Monitor\n(safe_read_live_csv + live_status.json)"]
        REPLAY["Pages 1-8: Recorded-Run Replay & Analytics\n(MapLibre Erlangen Map, Trust, ML, Audit)"]
    end

    COORD -->|"fcd.xml, summary.xml, *.sca,\nraw CSVs"| PIPE
    COORD -->|"live_status.json & flushed CSVs"| LIVE
    PIPE -->|"data/processed/<run_id>/"| TRUST
    TRUST -->|"Pre-Retrieval Authorized Data"| REPLAY
    ML -->|"Metrics, Predictions, Plots"| REPLAY
    AUDIT -->|"audit_log.csv"| REPLAY
```

*Figure 4.1: High-Level Three-Layer System Architecture.*

## 4.2 SUMO–OMNeT++–Veins Integration

Bidirectional coupling is orchestrated by `simulation/run_sim.sh` and `simulation/scenarios/erlangen/omnetpp.ini`:

- **Launch & Synchronization:** `run_sim.sh` generates run-specific `run_<CONFIG_NAME>.sumo.cfg` and `run_<CONFIG_NAME>.launchd.xml` files, starts `veins_launchd -c sumo -p <PORT>`, and runs `opp_run -u Cmdenv` loading `libveins.so` and `libsiov.so`. `TraCIScenarioManagerLaunchd` polls SUMO every `updateInterval = 1s`.
- **Wireless Channel & Physical Environment:** `omnetpp.ini` and `config.xml` configure a `3200m x 3200m` playground with building obstacles from `erlangen.poly.xml` (`SimpleObstacleShadowing`, `9 dB/cut`, `0.4 dB/m`), `SimplePathlossModel` (`alpha = 2.0`), `Decider80211p` (`5.890 GHz`), `Mac1609_4` (`txPower = 20 mW`, `bitrate = 6 Mbps`, `noiseFloor = -98 dBm`, `minPowerLevel = -110 dBm`), `maxInterfDist = 2600 m`, and a monopole antenna (`antennaOffsetZ = 1.895 m` on vehicles).
- **Bidirectional Feedback:**
  - *SUMO $\to$ OMNeT++:* `SIOVVehicleApp` reads `mobility->getPositionAt(simTime())`, `mobility->getSpeed()`, `mobility->getHeading().getRad()`, and `mobility->getRoadId()` to drive clustering, trust evaluation, and hazard proximity checks. Coordinates are converted to approximate SUMO UTM coordinates in C++ via `omnetToSumoApprox()` (using Erlangen `convBoundary` `(644465.09, 5491786.25)` to `(647071.55, 5494795.98)` with `25 m` margin) and joined with exact `fcd.xml` coordinates in Python.
  - *OMNeT++ $\to$ SUMO:* When `SIOVCoordinator::checkPhysicalPothole()` detects a vehicle inside an active pothole zone (`4319352#1`), `SIOVVehicleApp` executes `traciVehicle->slowDown(potholeHaz.speedLimit, 2.0)` and `traciVehicle->setMaxSpeed(4.5)`. When `shouldTriggerAccident()` triggers on `30350450#1`, the involved vehicle calls `traciVehicle->setSpeed(0.0)` for `accidentDuration`; vehicles receiving a verified `ACCIDENT` alert call `traciVehicle->changeRoute(evEdge, 9999)` if not already on that edge.

## 4.3 Vehicle Communication Protocol

`simulation/src/SIOVMessage.msg` defines `SIOVMessage` extending Veins `BaseFrame1609_4` with `dataLengthBits = 512 bit` and `headerLength = 80 bit` (configured in `omnetpp.ini`). Every `1.0 s` tick (`scheduleAt(simTime() + uniform(0.05, 0.25), tickEvt)` initial jitter), each vehicle broadcasts a `CLUSTER_STATUS_UPDATE` beacon carrying its physical speed and heading, followed by role-specific transmissions (`CLUSTER_HEAD_ANNOUNCEMENT`, `TRUST_FEEDBACK`, `EVENT_VERIFICATION`, `VERIFIED_EVENT_ALERT` for CHs; `MEMBER_REPORT`, `EVENT_REPORT`, `CLUSTER_JOIN_REQUEST`, `CLUSTER_LEAVE_NOTIFICATION` for members).

| Enum | Message Category | Sender $\to$ Receiver | Purpose and Key Fields |
|---:|---|---|---|
| 1 | `MEMBER_REPORT` | Member $\to$ Current CH | Reports speed (`reportedSpeed`), heading, road edge, and optional peer recommendation (`recTargetId`, `recDirectTrust`). |
| 2 | `TRUST_FEEDBACK` | CH $\to$ Member (`mId`) | Delivers updated `temporalTrust` (`trustFeedbackScore`) and trust tier (`evidenceSummary`) privately to `mId`. |
| 3 | `EVENT_REPORT` | Member $\to$ Current CH | Submits `PROVISIONAL` `POTHOLE`, `ACCIDENT`, or `ROAD_HAZARD` report (`eventId`, `eventPosX/Y`, `severity`). |
| 4 | `EVENT_VERIFICATION` | CH $\to$ Own Cluster (`currentClusterId`) | Broadcasts `VERIFIED` or `REJECTED` event state and `evidenceSummary` to own cluster members. |
| 5 | `VERIFIED_EVENT_ALERT` | CH $\to$ `ALL_CHS` / RSU $\to$ Cluster | Inter-cluster alert (`targetClusterId = "ALL_CLUSTERS"`, `trustFeedbackScore = -1.0`); relayed once by receiving CHs and `SIOVRsuApp`. |
| 6 | `CLUSTER_HEAD_ANNOUNCEMENT` | CH $\to$ `ALL` | Advertises `clusterId`, `memberCount`, `chScore`, speed, and heading to neighboring nodes. |
| 7 | `CLUSTER_JOIN_REQUEST` | Vehicle $\to$ Target CH | Requests admission into `targetClusterId` (`maxClusterSize = 12`). |
| 8 | `CLUSTER_LEAVE_NOTIFICATION` | Member $\to$ Current CH | Notifies old CH when switching clusters or arriving at destination (`finish()`). |
| 9 | `CLUSTER_STATUS_UPDATE` | Vehicle $\to$ `ALL` | Periodic 1 Hz beacon announcing kinematic state (`actualSpeed`), `headingDeg`, `clusterId`, `senderRole`, and `chScore`. |

*Table 4.1: Nine-Category IEEE 802.11p S-IoV Message Protocol (`SIOVMsgCategory`).*

## 4.4 Dynamic Clustering and Cluster-Head Selection

Dynamic clustering prevents unstable cluster churn and ensures Cluster Heads are well-connected, stable, and trustworthy:

- **Neighbor Maintenance:** On every received `SIOVMessage`, `onWSM()` updates `neighbors[senderId]`. Entries older than `neighborTimeout = 3.5 s` are pruned at the start of `runTick()`, removing departed members from `myMembers` and `memberTrustTable`.
- **Cluster Membership Rules:** An `UNCLUSTERED` vehicle evaluates all `CH` neighbors within `commRange` (`400 m` default; `280 m` in `exp02`) with `memberCount < 12` using the 5-factor `computeSuitabilityForCandidate()` score (Section 4.7). If a suitable CH exists, it sends `CLUSTER_JOIN_REQUEST`; otherwise, after `1.5 s` post-spawn, if `myOwnTrustEstimate >= 0.50` and no neighbor outscores it by `> 0.02` (breaking ties by smaller `sumoId`), it calls `becomeClusterHead("INITIAL_FORMATION")` and creates cluster `CL_<mySumoId>`.
- **Hysteresis & CH Maintenance:** A `MEMBER` switches to a better CH only after `minClusterResidence = 5.0 s` if suitability improves by `> clusterHysteresis` (`0.15`). A `CH` steps down if `myOwnTrustEstimate < 0.50` (`CH_LOW_TRUST`), merges if `myMembers.size() <= 2` after `minLeadershipTime = 6.0 s` near a stronger CH within `0.85 * commRange` (`CH_CLUSTER_MERGE`), or hands off leadership to a member with trust `>= 0.50` whose `chScore` exceeds its own by `> chHysteresis` (`0.12`, `HYSTERESIS_HANDOFF`).
- **CH Failure Recovery:** If the current CH disappears from `neighbors` for `> 3.5 s`, moves out of `commRange`, or steps down, members immediately log `CH_TIMEOUT_OR_FAILURE`, `CH_OUT_OF_RANGE`, or `CH_STEPPED_DOWN` and either join another reachable CH or run deterministic CH re-election (`exp09_ch_failure`).

```mermaid
flowchart TD
    START(["Tick (every 1.0s)"]) --> PRUNE["Prune stale neighbors > 3.5s"]
    PRUNE --> ROLE{"Current Role?"}
    ROLE -->|"UNCLUSTERED"| FIND_CH{"Reachable CH\nSuitability >= 0?"}
    FIND_CH -->|"Yes"| JOIN["Send CLUSTER_JOIN_REQUEST\nRole = MEMBER"]
    FIND_CH -->|"No & t-spawn >= 1.5s\n& Trust >= 0.50"| TIE{"Higher CH-score\nneighbor?"}
    TIE -->|"No"| BECOME_CH["Become CH (CL_id)\nLog INITIAL_FORMATION"]
    TIE -->|"Yes"| STAY_UNC["Stay UNCLUSTERED"]

    ROLE -->|"MEMBER"| CHECK_CH{"CH lost, out of range,\nor stepped down?"}
    CHECK_CH -->|"Yes"| RECOVER{"Another CH\nreachable?"}
    RECOVER -->|"Yes"| JOIN_NEW["Join Best CH\nLog CH_TIMEOUT_OR_FAILURE"]
    RECOVER -->|"No & Trust >= 0.50"| BECOME_CH2["Elect Self as CH"]
    CHECK_CH -->|"No"| HYST{"t-join >= 5s &\nBestSuit > CurSuit + 0.15?"}
    HYST -->|"Yes"| SWITCH["Leave Old & Join Best CH"]

    ROLE -->|"CH"| STEP_CHECK{"Own Trust < 0.50\nor Better Member > Score+0.12?"}
    STEP_CHECK -->|"Yes"| HANDOFF["Step Down / HYSTERESIS_HANDOFF"]
    STEP_CHECK -->|"No"| EVAL["Evaluate Member Trust (DT, RecIntegrity, IT, Temporal)\n& Pending Events -> Send TRUST_FEEDBACK / Alerts"]
```

*Figure 4.2: Dynamic Clustering, Cluster-Head Election, and Trust Evaluation Workflow.*

## 4.5 Dynamic Trust Evaluation and Recommendation Integrity

Every `1.0 s` tick, each CH calls `evaluateMemberTrustAndSendFeedback(now)` (`SIOVVehicleApp.cc`), mirrored in Python by `src/trust/engine.py`:

1. **Direct Trust (`DT`):** Derived strictly from firsthand CH observations of each member—Communication Reliability (`CR`, ratio of received to expected reports), Message Consistency (`MC`, penalizing reported speed deviations `> 3.0 m/s`, uncorroborated deviations vs. peer median `> 8.0 m/s`, and `rejectedEventsCount`), and Behavioural Consistency (`BC`, mean times `(1 - std)` over an 8-tick `mcHistory` window).
2. **Recommendation-Integrity Evaluation (V2, `exp11`–`exp25`):** In `runTick()`, honest members attach peer kinematic link observations (`recTargetId`, `recDirectTrust`) on `MEMBER_REPORT` frames rather than only attackers sending recommendations. The CH compares each recommendation $r_{k \to j}$ against a reference (`0.5 * DT(j) + 0.5 * median(peerRecs)` when $\ge 3$ peer reports exist, else `DT(j)`), updating `recDeviation` and `recCredibility`. Persistent extreme inconsistency (`inconsistentRecCount >= 2` and `recCredibility < 0.70`) scales down `BC`.
3. **Robust Indirect Trust (`IT`) and Dynamic Temporal Trust (`T`):** To prevent a single bad-mouthing recommender from poisoning an honest vehicle's indirect trust, `IT` filters out recommenders with `temporalTrust < 0.60` or `recCredibility < 0.55` and excludes uncorroborated single extreme mismatches (`|rec - DT(j)| > 0.35` when `< 2` recommenders agree), weighting remaining inputs by `T(CH, k) * recCredibility(k)` with a safe fallback to `DT` when the denominator is `<= 1e-6`. Combined trust (`0.7 * DT + 0.3 * IT`) is smoothed via exponential temporal trust (`0.8 * T(t-1) + 0.2 * CT(t)`).

## 4.6 Trust Privacy Architecture

Trust privacy is enforced across three layers (`PRIVACY_VALIDATION_REPORT.md`, `SIOVVehicleApp.cc`, `src/trust/engine.py`, `dashboard/components/data_loader.py`):

- **C++ Wireless Protocol Isolation:** Each CH maintains `memberTrustTable` strictly for vehicles in `myMembers`. `TRUST_FEEDBACK` sets `receiverSumoId = mId` and is ignored by a member unless `senderId == currentChId`. Cross-cluster `VERIFIED_EVENT_ALERT` frames explicitly set `trustFeedbackScore = -1.0` and carry zero trust tables.
- **Python Domain Guard (`ClusterTrustManager`):** Raises `TrustPrivacyError` if asked to update trust for a non-member and returns `None` or `{}` for cross-cluster or unauthorized member queries.
- **Pre-Retrieval Dashboard Authorization (`TrustDataAccessService`):** `load_run_bundle()` never loads `trust.csv`. Instead, `TrustDataAccessService.query_authorized_trust()` applies `_authorization_mask(df, ctx)` *before* returning any DataFrame to `dashboard/pages_impl.py`. Table 4.2 shows the resulting access scope.

| Viewer Role (`TrustAccessContext`) | `query_authorized_trust` Scope | Inter-Cluster `VERIFIED_EVENT_ALERT` | Aggregate Summary |
|---|---|---|---|
| **Cluster Head** | Own cluster members only (`cluster_id == viewer_cluster_id`) | `trustFeedbackScore = -1.0` | Own cluster mean/min/counts |
| **Cluster Member** | Own vehicle rows only (`cluster_id == viewer_cluster_id` & `vehicle_id == viewer_vehicle_id`) | `trustFeedbackScore = -1.0` | Own vehicle summary |
| **Outside Observer** | `0` rows (physically absent from returned DataFrame) | `trustFeedbackScore = -1.0` | Non-identifying system mean, min, and category counts only |

*Table 4.2: Pre-Retrieval Trust Privacy Access Matrix (`TrustDataAccessService` and Protocol Rules).*

## 4.7 Mathematical Formulations

All equations below match the exact formulas implemented in `simulation/src/SIOVVehicleApp.cc`, `src/clustering/engine.py`, `src/trust/engine.py`, `src/events/verifier.py`, and `src/audit/hash_chain.py`.

### 1. Cluster-Head Suitability Score (`computeMyChScore`, `compute_ch_score`)

$$
S_{\text{CH}}(i) = 0.30 \cdot N_{\text{score}}(i) + 0.25 \cdot L_{\text{qual}}(i) + 0.25 \cdot M_{\text{stab}}(i) + 0.20 \cdot \text{clip}(T_{\text{own}}(i), 0, 1) \tag{4.1}
$$

- $N_{\text{score}}(i) = \min(1.0, |\mathcal{N}_i| / 10.0)$: normalized active neighbor count within `commRange`.
- $L_{\text{qual}}(i) = \frac{1}{|\mathcal{N}_i|} \sum_{k \in \mathcal{N}_i} \min(1.0, \text{rx}_{i,k} / \max(1, \text{exp}_{i,k}))$ ($0.5$ if $\mathcal{N}_i = \emptyset$): mean neighbor packet reception ratio.
- $M_{\text{stab}}(i) = 0.5 \cdot \max(0, 1 - \sigma_v(i)/10.0) + 0.5 \cdot \max(0, 1 - \Delta\theta_{\max}(i)/90.0)$ ($0.85$ if history size $< 2$): speed standard deviation $\sigma_v$ and maximum consecutive heading change $\Delta\theta_{\max}$ over an 8-sample window.
- $T_{\text{own}}(i) \in [0, 1]$: vehicle $i$'s own trust estimate (initialized at $0.75$).
- **Result Range & Usage:** $S_{\text{CH}}(i) \in [0, 1]$; governs CH election tie-breaking, cluster merging, and CH handoff (`0.12` hysteresis).

### 2. Candidate Cluster Suitability (`computeSuitabilityForCandidate`, `compute_suitability`)

For $d(v,c) \le R_{\text{comm}}$ and $\text{memberCount}(c) < 12$ (or $c$'s cluster already containing $v$):

$$
\text{Suit}(v, c) = 0.25 \cdot \text{prox} + 0.20 \cdot \text{reach} + 0.20 \cdot \text{speedSim} + 0.20 \cdot \text{dirSim} + 0.15 \cdot \text{linkStab} \tag{4.2}
$$

- $\text{prox} = \max(0, 1 - d(v,c)/R_{\text{comm}})$, $\text{reach} = \min(1.0, \text{rx}_{v,c}/\max(1, \text{exp}_{v,c}))$, $\text{speedSim} = \max(0, 1 - |s_v - s_c|/20.0)$, $\text{dirSim} = \frac{1 + \cos(\Delta\psi_{v,c})}{2}$, $\text{linkStab} = \min(1.0, (t - t_{\text{firstSeen}}(c))/10.0)$.
- **Result Range & Usage:** $\text{Suit}(v,c) \in [0, 1]$ (or $-1.0$ if ineligible); selects the best reachable CH and enforces the `0.15` cluster-switch hysteresis.

### 3. Direct Trust (`DT`) and Sub-Components

$$
CR(m,t) = \min\left(1.0,\, \frac{\text{reportsReceived}_m}{\max(1, \text{reportsExpected}_m)}\right) \tag{4.3}
$$

With $\Delta v = |v_{\text{rep}}(m) - v_{\text{traj}}(m)|$ evaluated when $\Delta t_{\text{win}} \le 2.5\text{ s}$, and $\tilde{v}_{\text{peer}}$ equal to the median cluster-peer speed:

$$
\text{pen}_{\text{speed}} = \begin{cases} \min\left(1.0,\, \frac{\Delta v - 3.0}{12.0}\right) + 0.15 \cdot \mathbb{I}(\Delta v > 5.0 \land |v_{\text{rep}} - \tilde{v}_{\text{peer}}| > 8.0), & \text{if } \Delta v > 3.0 \\ 0.0, & \text{otherwise} \end{cases} \tag{4.4}
$$

$$
MC(m,t) = \max\Big(0.0,\, \big(1.0 - \min(1.0, \text{pen}_{\text{speed}})\big) - \min(0.65,\, 0.35 \cdot N_{\text{rejected}}(m))\Big) \tag{4.5}
$$

Over sliding window $\mathcal{H}_{\text{MC}}(m)$ (length $\le 8$) with mean $\mu_{\text{MC}}$ and standard deviation $\sigma_{\text{MC}}$:

$$
BC_{\text{base}}(m,t) = \text{clip}\big(\mu_{\text{MC}} \cdot (1.0 - \sigma_{\text{MC}}),\, 0,\, 1\big) \tag{4.6}
$$

In V2, if $N_{\text{inconsRec}}(m) \ge 2$ and $C_m(t-1) < 0.70$, $BC(m,t) = \max(0.0,\, BC_{\text{base}}(m,t) \cdot C_m(t-1))$; otherwise $BC(m,t) = BC_{\text{base}}(m,t)$. Direct trust is:

$$
DT(m,t) = \text{clip}\big(0.40 \cdot MC(m,t) + 0.30 \cdot CR(m,t) + 0.30 \cdot BC(m,t),\, 0,\, 1\big) \in [0, 1] \tag{4.7}
$$

### 4. Recommendation-Integrity Evaluation (V2)

$$
r_{\text{ref}}(j) = \begin{cases} 0.50 \cdot DT(j) + 0.50 \cdot \text{median}(\text{peerRecs}(j)), & \text{if } |\text{peerRecs}(j)| \ge 3 \\ DT(j), & \text{otherwise} \end{cases} \tag{4.8}
$$

$$
\text{dev}_k(t) = \frac{1}{|J_k|} \sum_{j \in J_k} \left| r_{k \to j} - r_{\text{ref}}(j) \right| \tag{4.9}
$$

$$
C_k(t) = \begin{cases}
\text{clip}\big(0.65 \cdot C_k(t-1) + 0.35 \cdot \max(0, 1 - \text{dev}_k(t)),\, 0,\, 1\big), & \text{if } \text{dev}_k(t) > 0.30 \text{ (and } N_{\text{inconsRec}}(k)\mathrel{+}=1\text{)} \\
\text{clip}\big(0.85 \cdot C_k(t-1) + 0.15 \cdot 1.0,\, 0,\, 1\big), & \text{if } \text{dev}_k(t) \le 0.30
\end{cases} \tag{4.10}
$$

### 5. Indirect Trust (`IT`), Combined Trust (`CT`), and Dynamic Temporal Trust (`T`)

Let $\mathcal{K}_{\text{valid}}(m)$ be intra-cluster recommenders $k \notin \{\text{CH}, m\}$ with $T_{\text{CH}, k} \ge 0.60$, $C_k \ge 0.55$, and not violating the uncorroborated extreme mismatch filter ($|r_{k \to m} - DT(m)| > 0.35$ when fewer than $2$ recommenders agree):

$$
IT(m,t) = \begin{cases}
\text{clip}\left(\dfrac{\sum_{k \in \mathcal{K}_{\text{valid}}(m)} r_{k \to m} \cdot (T_{\text{CH}, k} \cdot C_k)}{\sum_{k \in \mathcal{K}_{\text{valid}}(m)} (T_{\text{CH}, k} \cdot C_k)},\, 0,\, 1\right), & \text{if denominator } > 10^{-6} \\
DT(m,t), & \text{otherwise}
\end{cases} \tag{4.11}
$$

$$
CT(m,t) = \text{clip}\big(0.70 \cdot DT(m,t) + 0.30 \cdot IT(m,t),\, 0,\, 1\big) \in [0, 1] \tag{4.12}
$$

$$
T(m,t) = \text{clip}\big(0.80 \cdot T(m,t-1) + 0.20 \cdot CT(m,t),\, 0,\, 1\big) \in [0, 1] \tag{4.13}
$$

With $T(m,0) = 0.75$, scores map to `"Highly Trusted"` ($\ge 0.80$), `"Trusted"` ($[0.60, 0.80)$), `"Suspicious"` ($[0.40, 0.60)$), and `"Untrusted"` ($< 0.40$).

### 6. Event Corroboration (`evaluatePendingEvents`, `EventVerifier`)

With spatial matching radius $120.0\text{ m}$, unique reporter set $\mathcal{U}_e$, and weighted support $W_e = \sum_{u \in \mathcal{U}_e} T(u, t_{\text{report}})$:

$$
\text{State}(e, t) = \begin{cases}
\text{VERIFIED}, & \text{if } |\mathcal{U}_e| \ge 2 \text{ and } W_e \ge 1.15 \\
\text{REJECTED}, & \text{if } |\mathcal{U}_e| = 1 \text{ and } W_e < 0.45 \text{ and } (t - t_{\text{first}}(e) \ge 4.0\text{ s}) \\
\text{REJECTED}, & \text{if } |\mathcal{U}_e| = 1 \text{ and } (t - t_{\text{first}}(e) \ge 10.0\text{ s}) \\
\text{PROVISIONAL}, & \text{otherwise}
\end{cases} \tag{4.14}
$$

### 7. SHA-256 Hash-Chain Record Digest (`compute_record_hash`)

With genesis hash $H_{-1} = \texttt{"0"}^{64}$:

$$
H_i = \text{SHA256}\Big(\text{JSON}_{\text{sorted, compact}}\big(\text{timestamp}_i,\, \text{vehicle\_id}_i,\, \text{cluster\_id}_i,\, \text{cluster\_head\_id}_i,\, \text{trust\_decision}_i,\, \text{event\_id}_i,\, \text{detection\_decision}_i,\, \text{prev\_hash} = H_{i-1}\big)\Big) \tag{4.15}
$$

## 4.8 Data Flow Diagrams

Figures 4.3, 4.4, and 4.5 illustrate data movement at the Context, Level-1, and Level-2 granularities.

```mermaid
flowchart LR
    OP["User / SOC Analyst"] -->|"omnetpp.ini, Route Seeds,\nViewer Role & Run ID"| SYS(("0.0\nS-IoV Simulation, Trust,\nML IDS & Audit System"))
    SUMO_EXT["SUMO Traffic Engine\n(Erlangen Network)"] <-->|"TraCI Mobility States &\nSlowdown / Reroute Commands"| SYS
    SYS -->|"Processed Datasets, ML Metrics,\nSHA-256 Audit Logs, Plots"| REPO[("Local Disk Artifacts\n(data/, models/, results/)")]
    SYS -->|"Role-Scoped Map, Trust,\nAlerts & Verification Views"| OP
```

*Figure 4.3: Context-Level Data Flow Diagram (Level-0 DFD).*

```mermaid
flowchart TB
    EXT_CFG["omnetpp.ini & erlangen_60*.rou.xml"] --> P1["1.0 Coupled SUMO +\nOMNeT++/Veins Simulation"]
    P1 -->|"fcd.xml, summary.xml,\n*.sca, raw CSVs"| P2["2.0 Data Export &\nUTM32->WGS84 Projection"]
    P1 -->|"live_status.json,\nflushed raw CSVs"| P5["5.0 Streamlit SOC Dashboard\n(Page 0 Live & Pages 1-8 Replay)"]
    P2 -->|"data/processed/<run_id>/"| D1[("Processed Run Store")]
    D1 --> P3["3.0 Feature Engineering,\nCalibration & ML Fusion"]
    D1 --> P4["4.0 SHA-256 Hash-Chain\nAudit Builder & Verifier"]
    P3 -->|"ml_metrics.json,\nimproved_ml_comparison.json,\n*.joblib"| D2[("Models & Benchmark Store")]
    P3 -->|"Flagged Detections"| P4
    P4 -->|"audit_log.csv,\naudit_verification.json"| D1
    D1 -->|"via TrustDataAccessService"| P5
    D2 --> P5
```

*Figure 4.4: Level-1 Data Flow Diagram of Simulation, Preprocessing, ML, Audit, and Dashboard Components.*

```mermaid
flowchart LR
    VEH["Cluster Member Vehicles"] -->|"MEMBER_REPORT\n(speed, heading, recTargetId, recDT)"| CH_DT["3.1 Direct Trust\n(MC, CR, BC -> DT)"]
    VEH -->|"Peer Kinematics &\nEVENT_REPORT"| CH_DT
    CH_DT -->|"DT(j)"| REC_INT["3.2 Recommendation Integrity\n(ref = 0.5*DT + 0.5*median;\nrecDev, recCredibility)"]
    REC_INT -->|"Filtered r_{k->j}, C_k"| CH_IT["3.3 Robust Indirect Trust\n(T>=0.60, C_k>=0.55,\nno single mismatch >0.35)"]
    CH_DT --> CH_COMB["3.4 Dynamic Temporal Trust\n(CT=0.7DT+0.3IT;\nT=0.8T_{t-1}+0.2CT)"]
    CH_IT --> CH_COMB
    CH_COMB -->|"TRUST_FEEDBACK\n(Member-Scoped)"| VEH
    CH_COMB -->|"dynamic_trust, rec_credibility,\nrec_deviation"| ML_FEAT["3.5 Observable 14-Feature\nVector (Zero Leakage)"]
    VEH_RAW["vehicles.csv, messages.csv,\nevents.csv"] --> ML_FEAT
    ML_FEAT -->|"Vehicle-Wise Split\n(36 Train / 12 Val / 12 Test)"| ML_CAL["3.6 Calibrated RF (Isotonic)\n& LR (Sigmoid) + Trust Fusion"]
    ML_CAL -->|"Alerts & Metrics"| AUDIT_OUT["3.7 Audit Log & Dashboard\n(Pre-Retrieval Privacy Gate)"]
```

*Figure 4.5: Level-2 Data Flow Diagram for Intra-Cluster Trust, Recommendation Integrity, and Calibrated ML Fusion.*

---

# Chapter 5: Implementation

## 5.1 Datasets, Data Sources, and Experiment Configurations

All data is generated from 25 coupled SUMO `1.22.0` + OMNeT++ `6.3.0` / Veins `5.3.1` simulation runs configured in `simulation/scenarios/erlangen/omnetpp.ini`. Each run simulates `60` vehicles over `200 s` (`0.1 s` SUMO step, `1.0 s` application tick, `400 m` default `commRange`).

| Suite | Configs | Route File (SUMO Seed) | OMNeT++ `seed-set` | Key Features Tested |
|---|---|---|---|---|
| **V1 Baseline** | `exp01`–`exp10` | `erlangen_60.rou.xml` (`42`) | `42`–`51` | Normal traffic (`exp01`), `280m` clustering (`exp02`), pothole (`exp03`), accident + reroute (`exp04`), false speed (`exp05`), on-off (`exp06`), false event/rec (`exp07`), combined (`exp08`), 45s CH failure (`exp09`), ML benchmark (`exp10`) |
| **V2 Seed 42** | `exp11`–`exp16` | `erlangen_60.rou.xml` (`42`) | `142`, `146`–`150` | V2 Recommendation-Integrity Defense across normal, false speed, on-off, 5-attacker `FALSE_TRAFFIC_REC` (`exp14`), false event (`exp15`), combined (`exp16`) |
| **V2 Seed 101** | `exp17`–`exp19` | `erlangen_60_s101.rou.xml` (`101`) | `101`–`103` | Multi-seed normal, combined (6 attacks + hazards), and false rec (`1` collision/teleport at `0.1 s` step) |
| **V2 Seed 203** | `exp20`–`exp22` | `erlangen_60_s203.rou.xml` (`203`) | `203`–`205` | Multi-seed normal, combined, and false rec (`0` collisions/teleports) |
| **V2 Seed 303** | `exp23`–`exp25` | `erlangen_60_s303.rou.xml` (`303`) | `303`–`305` | Multi-seed normal, combined, and false rec (`0` collisions/teleports) |

*Table 5.1: Baseline V1 and Improved V2/Multi-Seed Simulation Configurations (`exp01`–`exp25`).*

### Data Pipeline Stages and Schema

`src/data_collection/pipeline.py` separates raw simulator outputs (`results/runs/<run_id>/`) from enriched per-run datasets (`data/processed/<run_id>/`) and aggregated ML datasets (`ml_dataset.csv`, `ml_v2_dataset.csv`). Table 5.2 documents all primary artifacts.

| Artifact | Source | Key Attributes / Size | Purpose | Format |
|---|---|---|---|---|
| `erlangen_60*.rou.xml` | SUMO `randomTrips.py` + `duarouter` | `60` validated trips (`--min-distance 1200`, `--fringe-factor 2`) | Vehicle route definitions | XML |
| `fcd.xml`, `summary.xml`, `tripinfo.xml` | Eclipse SUMO `1.22.0` | `x, y, speed, angle, lane`, `loaded, inserted, collisions, halting` | Traffic state & physical hazard evidence | XML |
| `*.sca`, `omnetpp.log` | OMNeT++ `6.3.0` / Veins | `SentPackets`, `SNIRLostPackets`, `RXTXLostPackets`, `TotalLostPackets`, `generatedWSMs`, `receivedWSMs` | PHY/MAC 802.11p network statistics | Scalar Text |
| `vehicles.csv` | `mobility_telemetry.csv` + `fcd.xml` | `run_id, timestamp, vehicle_id, pos_x/y, sumo_x/y, lat/lon, speed_actual, speed_reported, cluster_id, role, is_malicious_active, attack_type` | Per-second vehicle state & ground-truth flag | CSV |
| `messages.csv` | `SIOVCoordinator` | `timestamp, send_time, delay, sender_id, receiver_id, msg_category, cluster_id, target_cluster_id, event_id, direction` | V2V/V2I message & privacy verification | CSV |
| `clusters.csv` & `elections.csv` | `SIOVCoordinator` | `cluster_id, cluster_head_id, member_count, member_ids`; `old_ch_id, new_ch_id, reason, candidate_score` | Cluster snapshots & CH transitions | CSV |
| `trust.csv` | `trust_decisions.csv` | `direct_trust, indirect_trust, combined_trust, temporal_trust, message_consistency, comm_reliability, behavioural_consistency, trust_category`, plus `rec_credibility, rec_deviation` (V2) | Intra-cluster trust logs (13 cols V1; 15 cols V2) | CSV |
| `events.csv` & `attacks.csv` | `SIOVCoordinator` | `event_id, event_type, state, corroborating_count, unique_reporters`; `attacker_id, attack_type, original_value, manipulated_value` | Event corroboration & attack logs | CSV |
| `audit_log.csv` | `src/audit/hash_chain.py` | `seq, timestamp, vehicle_id, cluster_id, trust_decision, event_id, detection_decision, prev_hash, current_hash` | SHA-256 hash-chained audit trail | CSV |
| `ml_dataset.csv` | `src/ml/detector.py` | `97,732` rows (`94,857` benign [`97.058%`], `2,875` malicious [`2.942%`]), 12 features | V1 70/30 vehicle-wise benchmark (`42` train / `18` test vehicles) | CSV |
| `ml_v2_dataset.csv` | `src/ml/improved_detector.py` | `145,700` rows (`138,878` benign [`95.318%`], `6,822` malicious [`4.682%`]), 14 features | V2 60/20/20 vehicle-wise benchmark (`36` train / `12` val / `12` test) | CSV |

*Table 5.2: Datasets, Formats, Sources, and Key Attributes.*

## 5.2 Open-Source Libraries and Frameworks

- **SUMO `1.22.0` & `sumolib` `1.28.0`:** Microscopic road traffic engine generating Erlangen routes, FCD/summary outputs, physical pothole/accident effects, and road edge shapes for dashboard mapping.
- **OMNeT++ `6.3.0`, Veins `5.3.1`, & INET `4.6.0`:** Coupled discrete-event simulator providing IEEE 802.11p MAC/PHY (`Mac1609_4`, `Decider80211p`), `SimpleObstacleShadowing`, and `veins_launchd` TraCI integration.
- **Python `3.13.7`, Pandas `2.3.3`, NumPy `2.4.2`, & PyProj `3.8.0`:** Used for XML/CSV ETL, UTM32-to-WGS84 projection (`EPSG:4326`), feature aggregation, and vehicle-cluster bootstrap confidence intervals.
- **Scikit-learn `1.9.1` & Joblib `1.6.0`:** Implements `RandomForestClassifier`, `LogisticRegression`, `IsolationForest`, `CalibratedClassifierCV`, `StandardScaler`, `GroupShuffleSplit`, metrics (`roc_auc_score`, `average_precision_score`), and `.joblib` serialization.
- **Streamlit `1.55.0`, `streamlit-autorefresh`, Plotly `6.6.0`, Matplotlib `3.10.8`, & Pytest `9.2.0`:** Powers the 9-view Dark SOC dashboard, interactive MapLibre maps, static plots (`results/plots/`), and automated regression tests.

## 5.3 Attack Scenarios Implemented

All six attack types are configured via `attackerSpec` in `omnetpp.ini` and executed in `SIOVVehicleApp.cc`:

| Attack Type | Manipulated Behavior in `SIOVVehicleApp.cc` | Intended Effect | Detection & Evidence |
|---|---|---|---|
| `FALSE_SPEED` | Sends `reportedSpeed = actualSpeed + 16.5` m/s on `MEMBER_REPORT` (`isMaliciousTx = true`). | Falsifies speed state; penalizes `MC` when $\Delta v > 3.0\text{ m/s}$. | **100.0% recall** (`125/125`) across all V2 ML & fusion models. |
| `ON_OFF` | Cycles `30.0 s` period (`onOffDutyRatio = 0.5`: benign `0–15 s`, `FALSE_SPEED` `15–30 s`). | Evades slow trust decay by recovering trust in benign phases (`0.328` $\to$ `0.951` in `exp06`). | **100.0% recall** (`135/135`) across all V2 ML & fusion models vs. `64.44%` Trust-Only. |
| `FALSE_TRAFFIC_REC` | Sends honest `actualSpeed` ($\Delta v = 0$) while setting `recDirectTrust = 0.05` for a peer on `MEMBER_REPORT`. | Poisons indirect trust (`IT`) of honest neighbors while evading kinematic features (`0%` LR / `8.5%` RF in V1). | V2 `RecommendationIntegrityEvaluator` raises `rec_deviation` to `0.731` (vs. `0.015` benign) and improves recall to **53.46%** (`E`) / **50.36%** (`D`). |
| `FALSE_ACCIDENT` | Every `6.0 s`, sends fake `EVENT_REPORT` (`ACCIDENT`, offset `+480m, -480m`, severity `3`). | Attempts false congestion/rerouting; rejected by CH after `4–10 s`, increasing `rejectedEventsCount`. | **79.23% recall** (`E`) and **56.92%** (`D`) on `130` test samples. |
| `FALSE_ROAD_EVENT` | Every `6.0 s`, sends fake `EVENT_REPORT` (`ROAD_HAZARD`, offset `+480m, -480m`, severity `3`). | Uncorroborated alert rejected by CH; lowers `MC` & `event_report_consistency`. | **78.46% recall** (`E`) and **60.77%** (`D`) on `130` test samples. |
| `FALSE_POTHOLE` | Every `6.0 s`, sends fake `EVENT_REPORT` (`POTHOLE`, offset `+480m, -480m`, severity `3`). | Rejected by CH, but ticks lacking prior rejected-event flags look identical to benign telemetry in the 14 features. | **0.0% recall** (`0/130`) in calibrated V2 models (`0.77%` in `Original_OR_Fusion`). |

*Table 5.4: Implemented Attack Scenarios and Behavioral Profiles.*

## 5.4 Machine Learning Models, Hyperparameters, and Trust–ML Fusion

### Observable Feature Engineering and Anti-Leakage Splits

Both `src/ml/detector.py` (V1) and `src/ml/improved_detector.py` (V2) enforce `assert set(FEATURES).isdisjoint(FORBIDDEN_LEAKAGE_COLUMNS)` (excluding `is_malicious`, `is_malicious_active`, `attack_type`, `start_time`, `end_time`, `original_value`, `manipulated_value`) and split strictly by `vehicle_id` via `GroupShuffleSplit` (`vehicle_overlap == 0`).

- **V1 Split (`ml_dataset.csv`, `97,732` rows):** `70/30` vehicle-wise split yielding `42` train vehicles (`67,923` rows, `1,910` malicious) and `18` test vehicles (`29,809` rows, `965` malicious).
- **V2 Split (`ml_v2_dataset.csv`, `145,700` rows):** 3-way `60/20/20` vehicle-wise split yielding `36` train vehicles (`87,119` rows, `4,205` malicious), `12` validation vehicles (`30,420` rows, `1,548` malicious), and `12` test vehicles (`28,161` rows, `1,069` malicious), verified to include all 6 attack categories in the held-out test split.

| Feature | Source | V1 (`12`) | V2 (`14`) | ML-Only | Meaning |
|---|---|---|---|---|---|
| `actual_speed`, `reported_speed`, `speed_deviation` | `vehicles.csv` | Yes | Yes | Yes | Physical speed, claimed speed, $\|\text{rep} - \text{act}\|$ |
| `packet_delivery_ratio` | `vehicles.csv` | Yes | Yes | Yes | $\text{clip}(\text{rx} / \max(1, \text{tx} + \text{rx}), 0, 1)$ |
| `message_frequency` | `messages.csv` | Yes | Yes | Yes | TX messages per `(t_sec, vehicle_id)` |
| `behaviour_change` | Derived | Yes | Yes | Yes | $\|\Delta\text{speed\_deviation}\| + 10 \cdot \|\Delta\text{message\_consistency}\|$ |
| `event_report_consistency` | `events.csv` | Yes | Yes | Yes | `0.2` from first `REJECTED` event onward; else `1.0` |
| `message_consistency`, `comm_reliability` | `trust.csv` | Yes | Yes | No | CH-computed $MC$ and $CR$ (prior fill `1.0`) |
| `direct_trust`, `indirect_trust`, `dynamic_trust` | `trust.csv` | Yes | Yes | No | CH-computed $DT$, $IT$, `temporal_trust` (prior fill `0.78`) |
| `rec_credibility`, `rec_deviation` | `trust.csv` (V2) | No | Yes | Yes (V2) | Recommender credibility $C_k$ (fill `1.0`) & deviation (fill `0.0`) |

*Table 5.3: Observable Machine-Learning Feature Sets (`ML_FEATURE_COLUMNS` and `ML_V2_FEATURE_COLUMNS`).*

### Models, Hyperparameters, and Validation-Only Fusion Criterion

In **V1 (`detector.py`)**, models use `RandomForestClassifier(n_estimators=150, max_depth=10, class_weight="balanced", random_state=42)`, `Pipeline([StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)])`, `Pipeline([StandardScaler(), IsolationForest(contamination=0.05, random_state=42)])` (fit on `y_train == 0`), `A_Trust_Only` (`dynamic_trust < 0.62`), `B_ML_Only` (balanced RF on 7 non-trust features), and `C_Combined_Trust_ML` (`(trust_pred == 1) | (rf_prob >= 0.50)`).

In **V2 (`improved_detector.py`)**, 3-fold CV probability calibration (`CalibratedClassifierCV(..., cv=3)`) is fit inside `Train` only (`isotonic` for RF, `sigmoid` for LR), and fusion weights + thresholds $\tau \in [0.05, 0.95]$ are tuned strictly on `Validation` to **maximize Validation F1 subject to Validation FPR $\le 0.015$**:

| V2 Method ID | Architecture / Calibration | Tuned Rule (`improved_ml_comparison.json`) |
|---|---|---|
| `A_Trust_Only` | Trust deficit `1 - dynamic_trust` | `1 - dynamic_trust >= 0.23` (`dynamic_trust <= 0.77`) |
| `B_LR_ML_Only` | `StandardScaler` + `LogisticRegression(max_iter=1000)` on 9 non-trust cols | Default threshold `0.50` |
| `B2_Logistic_Regression_Full` | `StandardScaler` + `LogisticRegression(max_iter=1000)` on 14 cols | Default threshold `0.50` |
| `C_Random_Forest_Base` | `RandomForestClassifier(n_estimators=150, max_depth=12, min_samples_leaf=4)` | Default threshold `0.50` |
| `Original_OR_Fusion` | `RF(n_estimators=150, max_depth=10, class_weight="balanced")` | `(dynamic_trust < 0.62) \| (P_RF_bal >= 0.50)` |
| `D_Calibrated_RF_Trust_Fusion` | `CalibratedClassifierCV(RF_base, method="isotonic", cv=3)` | `0.95 * P_RF_cal + 0.05 * (1 - dynamic_trust) >= 0.31` (Val F1 `0.7798`) |
| `E_Calibrated_LR_Trust_Fusion` | `CalibratedClassifierCV(LR_base, method="sigmoid", cv=3)` | `0.85 * P_LR_cal + 0.15 * (1 - dynamic_trust) >= 0.09` (Val F1 `0.7386`) |
| `F_Validation_Tuned_Fusion` | Grid blend of `RF_cal`, `LR_cal`, `1 - dynamic_trust`, `1 - rec_credibility` | `0.70*P_RF_cal + 0.15*P_LR_cal + 0.15*(1-T) + 0.0*(1-C_k) >= 0.31` (Val F1 `0.7712`) |

*Table 5.5: Model Hyperparameters and Validation-Tuned Fusion Rules.*

## 5.5 Core Algorithms

### Algorithm 5.1: Dynamic Clustering & CH Election (`SIOVVehicleApp::updateClusteringAndElection`)

```text
INPUT: neighbors N_i, ego kinematics, T_own(i), parameters (R_comm, maxSize=12, H_cl=0.15, H_ch=0.12)
OUTPUT: updated role (CH | MEMBER | UNCLUSTERED), currentClusterId, elections.csv logs
1. Prune neighbors k in N_i where (now - k.lastSeen) > 3.5s; erase departed members from myMembers & memberTrustTable.
2. Compute S_CH(i) = 0.30*N_score + 0.25*L_qual + 0.25*M_stab + 0.20*clip(T_own(i), 0, 1).
3. Select bestCh = argmax_{k in N_i, k.role == "CH"} Suit(i, k) with d <= R_comm and memberCount < 12.
4. IF myRole == "CH":
     IF T_own(i) < 0.50 AND bestCh exists -> JoinCluster(bestCh); LogElection("CH_LOW_TRUST"); RETURN.
     IF |myMembers| <= 2 AND (now - leadershipStart >= 6.0s) AND bestCh within 0.85*R_comm
        AND (bestCh.memberCount > |myMembers|+1 OR (equal size AND bestCh.chScore > S_CH(i)+0.05))
        -> JoinCluster(bestCh); LogElection("CH_CLUSTER_MERGE"); RETURN.
     IF now - leadershipStart >= 6.0s: find member m with T_m >= 0.50 maximizing S_CH(m) > S_CH(i) + 0.12;
        IF found -> LogElection("HYSTERESIS_HANDOFF"); transition to MEMBER under m; RETURN.
5. ELSE IF myRole == "MEMBER":
     IF currentCh lost OR d(i, currentCh) > R_comm OR currentCh.role != "CH":
       IF bestCh exists -> JoinCluster(bestCh); LogElection(reason)
       ELSE IF T_own(i) >= 0.50 AND no neighbor > S_CH(i)+0.02 (tie-break: smaller ID) -> BecomeCH(reason)
       ELSE -> role = "UNCLUSTERED"
     ELSE IF bestCh != currentCh AND (now - joinTime >= 5.0s) AND Suit(bestCh) > Suit(currentCh) + 0.15:
       JoinCluster(bestCh)
6. ELSE (UNCLUSTERED):
     IF bestCh exists -> JoinCluster(bestCh)
     ELSE IF (now - spawnTime >= 1.5s) AND T_own(i) >= 0.50 AND no higher neighbor -> BecomeCH("INITIAL_FORMATION")
```

### Algorithm 5.2: Trust Evaluation & Recommendation Integrity (`evaluateMemberTrustAndSendFeedback`)

```text
INPUT: myMembers, memberTrustTable, intraRecommendations (k -> j), neighbor kinematics
OUTPUT: updated DT, IT, CT, T(t), recCredibility, recDeviation; trust_decisions.csv; TRUST_FEEDBACK packets
1. Compute medianPeerSpeed across cluster members in neighbors.
2. FOR each member m != CH:
     reportsExpected += 1; CR = min(1.0, reportsReceived / max(1, reportsExpected)).
     IF dt_win <= 2.5s: compute speedPenalty from |lastReportedSpeed - neighbor.speed| (> 3.0 m/s),
       +0.15 if > 5.0 m/s and |reported - medianPeerSpeed| > 8.0 m/s.
     MC = max(0.0, (1 - speedPenalty) - min(0.65, 0.35 * rejectedEventsCount)).
     Update mcHistory (cap 8); baseBc = clip(mean * (1 - std), 0, 1).
     BC = baseBc * recCredibility if (inconsistentRecCount >= 2 AND recCredibility < 0.70) else baseBc.
     DT = clip(0.4*MC + 0.3*CR + 0.3*BC, 0, 1).
3. FOR each recommender k in myMembers:
     meanDev = mean_j |r_{k->j} - ref(j)|, where ref(j) = 0.5*DT(j) + 0.5*median(recs(j)) if |recs(j)|>=3 else DT(j).
     IF meanDev > 0.30: inconsistentRecCount += 1; recCredibility = 0.65*recCredibility + 0.35*max(0, 1 - meanDev)
     ELSE: recCredibility = 0.85*recCredibility + 0.15.
4. FOR each member m != CH:
     extremeCount = count_k(|r_{k->m} - DT(m)| > 0.35).
     Aggregate r_{k->m} weighted by T(k)*recCredibility(k) for k with T(k)>=0.60, recCredibility(k)>=0.55,
       skipping if |r_{k->m} - DT(m)| > 0.35 AND extremeCount < 2.
     IT = clip(num/den, 0, 1) if den > 1e-6 else DT.
     CT = clip(0.7*DT + 0.3*IT, 0, 1); T = clip(0.8*T_prev + 0.2*CT, 0, 1).
     Log trust decision; send TRUST_FEEDBACK(to=m, score=T).
```

### Algorithm 5.3: Event Validation, Calibration Fusion & SHA-256 Audit Verification

- **Event Validation (`evaluatePendingEvents`):** Merge `EVENT_REPORT` frames from own cluster members within `120 m`; deduplicate `uniqueReporters`; set `VERIFIED` if `nRep >= 2 && weightedSupport >= 1.15`, or `REJECTED` if uncorroborated after `4.0 s` (`weightedSupport < 0.45`) or `10.0 s`; disseminate `VERIFIED_EVENT_ALERT` to `ALL_CHS` with `trustFeedbackScore = -1.0`.
- **Calibrated Trust + ML Fusion (`improved_detector.py`):** Split by `vehicle_id` (`36 / 12 / 12`), calibrate RF (`isotonic`) and LR (`sigmoid`) via 3-fold CV strictly inside `Train`, grid-search fusion weights and $\tau$ on `Validation` (`Val FPR <= 0.015`), and evaluate once on `Test`.
- **SHA-256 Audit Chain (`hash_chain.py`):** Sort trust, election, event, and detection events by timestamp; compute $H_i = \text{SHA256}(\text{compact\_sorted\_json}(\text{record}_i, H_{i-1}))$ from `GENESIS_HASH = "0"*64`; verify sequentially by checking both `prev_hash` linkage and recomputed `current_hash`.

## 5.6 SHA-256 Tamper-Evident Audit Mechanism

`src/audit/hash_chain.py` implements `TamperEvidentAuditLog` as a **local, append-only SHA-256 hash-chained ledger**. As explicitly documented in the source code and dashboard Page 8, this mechanism is **not** a distributed blockchain: it does not run multi-node consensus, mining, or smart contracts across vehicles. Instead, each security-relevant record (`timestamp`, `vehicle_id`, `cluster_id`, `cluster_head_id`, `trust_decision`, `event_id`, `detection_decision`) is canonically serialized alongside `prev_hash` and hashed via SHA-256 so any post-hoc modification breaks both the modified record's `current_hash` and every downstream `prev_hash` link.

```mermaid
flowchart LR
    G["GENESIS_HASH\n0000...0000 (64 zeros)"] -->|"prev_hash"| R0["Record 0\n(timestamp, veh, cluster,\ntrust_decision, event, det)\n-> current_hash H_0"]
    R0 -->|"prev_hash = H_0"| R1["Record 1\n...\n-> current_hash H_1"]
    R1 -->|"prev_hash = H_1"| R2["Record 2\n...\n-> current_hash H_2"]
    R2 -.->|"Tampering at Record i\ninvalidates H_i and H_{i+1}..."| RN["Record N\n-> current_hash H_N"]
```

*Figure 5.1: SHA-256 Tamper-Evident Audit Hash-Chain Structure.*

## 5.7 Streamlit Cybersecurity Operations Centre Dashboard

`dashboard/app.py`, `dashboard/components/data_loader.py`, and `dashboard/pages_impl.py` implement a 9-view Dark SOC interface. Importantly, `Page 0` monitors raw CSV files on disk via `safe_read_live_csv()` and `streamlit_autorefresh` (tailing `messages.csv` and reading `live_status.json`), while `Pages 1–8` replay completed processed runs using a `Simulation Time (s)` slider—meaning the dashboard does **not** stream live packets over a network socket from `opp_run`.

| Page | Mode | Primary Visuals & Capabilities |
|---|---|---|
| **0. Live Simulation** | Disk CSV Polling (`results/runs/`) | Run status (`RUNNING`/`STOPPED`), Erlangen MapLibre overlay, live calibrated RF+Trust alerts (`rf_calibrated_v2.joblib`), recent messages, and role-scoped trust summary. |
| **1. Command Centre** | Replay (`data/processed/`) | Fleet KPIs, SUMO vehicle lifecycle curves, cluster count/size curves, MAC stats, and `privacy_leaks_detected`. |
| **2. Live Vehicle Map** | Replay | Real `erlangen.net.xml` road geometry (`load_erlangen_road_segments()`), `400m` comm rings, intra/inter-cluster links, `♛` CHs, hazard markers, and privacy-scoped vehicle inspector. |
| **3. Cluster Intelligence** | Replay | Active cluster bar chart, CH election reasons pie chart, OMNeT++ spatial topology plot, and cluster/election logs. |
| **4. Trust Intelligence** | Replay (Pre-Retrieval Gated) | Enforces `TrustDataAccessService`; blocks `Outside Observer` with access-denied message while showing non-identifying aggregates; plots DT/IT/Temporal curves for authorized viewers. |
| **5. Road Events & Cyber** | Replay | Pothole/Accident verification timeline, attacker-type bar chart, and `VERIFIED_EVENT_ALERT` propagation table. |
| **6. Communication Analytics** | Replay | 9-category TX/RX bar chart, end-to-end 802.11p packet delay histogram (ms), and MAC SNIR/RXTX loss summary. |
| **7. ML & Research Results** | Replay (`results/`) | Model comparison table, interactive confusion matrix selector, Random Forest feature importance, and 10-run summary table. *(Note: renders `ml_metrics.json`; `improved_ml_comparison.json` is loaded by `load_ml_and_summary()`).* |
| **8. Audit & System Logs** | Replay | Live SHA-256 chain verification status, interactive `"Simulate Tamper Test"` button, audit table, and `omnetpp.log` tail viewer. |

*Table 5.6: Nine-View Streamlit SOC Dashboard Pages and Data Sources.*


---

# Chapter 6: Experimental Results and Analysis

## 6.1 System Outputs and Verified Capabilities

All 25 coupled simulation experiments (`exp01`–`exp25`) produced complete SUMO XML outputs, OMNeT++ `.sca` scalars, coordinator CSVs, processed datasets (`data/processed/<run_id>/`), and verified SHA-256 `audit_log.csv` ledgers. Tables 6.1 and 6.2 present the verified run-level metrics from `results/experiment_summary.csv` and `results/v2_experiment_summary.csv`.

| Run ID | Loaded / Inserted | TX Msgs | RX Msgs | Mean Delay (ms) | MAC Sent | MAC Lost | Unique Clusters | CH Elections | Verified / Rejected | Attack Records | Mean / Min Trust |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `exp01_normal_traffic` | 60 / 60 | 23,820 | 95,647 | 0.0954 | 23,820 | 67,072 | 56 | 339 | 0 / 0 | 0 | 0.9394 / 0.774 |
| `exp02_dynamic_clustering` | 60 / 60 | 23,978 | 94,937 | 0.0970 | 23,978 | 66,566 | 54 | 360 | 0 / 0 | 0 | 0.9396 / 0.720 |
| `exp03_pothole_event` | 60 / 60 | 23,388 | 132,955 | 0.0637 | 23,389 | 65,455 | 52 | 263 | 5 / 0 | 0 | 0.9508 / 0.732 |
| `exp04_accident_event` | 60 / 60 | 23,707 | 90,784 | 0.1111 | 23,708 | 64,986 | 55 | 354 | 2 / 0 | 0 | 0.9369 / 0.720 |
| `exp05_false_speed_attack` | 60 / 60 | 24,049 | 96,016 | 0.1047 | 24,049 | 66,595 | 53 | 361 | 0 / 0 | 630 | 0.9102 / 0.498 |
| `exp06_on_off_attack` | 60 / 60 | 24,214 | 96,246 | 0.0969 | 24,214 | 67,318 | 52 | 363 | 0 / 0 | 280 | 0.9156 / 0.208 |
| `exp07_false_event_attack` | 60 / 60 | 24,462 | 96,665 | 0.1073 | 24,462 | 69,016 | 52 | 381 | 0 / 19 | 166 | 0.9272 / 0.297 |
| `exp08_combined_scenario` | 60 / 60 | 24,063 | 129,215 | 0.0684 | 24,064 | 64,132 | 50 | 286 | 6 / 10 | 279 | 0.9305 / 0.300 |
| `exp09_ch_failure` | 60 / 60 | 23,795 | 95,754 | 0.0985 | 23,795 | 69,160 | 54 | 366 | 0 / 0 | 0 | 0.9347 / 0.740 |
| `exp10_trust_ml_benchmark` | 60 / 60 | 23,606 | 126,879 | 0.0679 | 23,608 | 59,358 | 50 | 257 | 5 / 10 | 475 | 0.9124 / 0.290 |

*Table 6.1: Baseline V1 Simulation Suite Summary (`exp01`–`exp10`, from `results/experiment_summary.csv`).*

| Run ID | Route Seed | Loaded / Inserted | Collisions / Teleports | TX Msgs | RX Msgs | Mean Delay (ms) | Verified / Rejected | Attack Records | Mean Trust | Audit Valid |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `exp11_v2_normal_traffic` | 42 | 60 / 60 | 0 / 0 | 23,771 | 95,198 | 0.1004 | 0 / 0 | 0 | 0.9378 | True |
| `exp12_v2_false_speed` | 42 | 60 / 60 | 0 / 0 | 24,010 | 95,837 | 0.0958 | 0 / 0 | 630 | 0.8900 | True |
| `exp13_v2_on_off` | 42 | 60 / 60 | 0 / 0 | 23,812 | 95,219 | 0.0918 | 0 / 0 | 280 | 0.9146 | True |
| `exp14_v2_false_traffic_rec` | 42 | 60 / 60 | 0 / 0 | 23,972 | 95,433 | 0.1029 | 0 / 0 | 513 | 0.9332 | True |
| `exp15_v2_false_event` | 42 | 60 / 60 | 0 / 0 | 23,944 | 94,375 | 0.1042 | 0 / 31 | 97 | 0.9286 | True |
| `exp16_v2_combined` | 42 | 60 / 60 | 0 / 0 | 23,565 | 127,822 | 0.0761 | 5 / 19 | 293 | 0.9333 | True |
| `exp17_s101_normal` | 101 | 60 / 60 | 1 / 1 | 23,385 | 116,458 | 0.0798 | 0 / 0 | 0 | 0.9459 | True |
| `exp18_s101_combined` | 101 | 60 / 60 | 1 / 1 | 23,760 | 130,728 | 0.0822 | 7 / 16 | 351 | 0.8969 | True |
| `exp19_s101_false_rec` | 101 | 60 / 60 | 1 / 1 | 23,858 | 114,371 | 0.0926 | 0 / 0 | 477 | 0.9305 | True |
| `exp20_s203_normal` | 203 | 60 / 60 | 0 / 0 | 23,388 | 96,791 | 0.0969 | 0 / 0 | 0 | 0.9363 | True |
| `exp21_s203_combined` | 203 | 60 / 60 | 0 / 0 | 24,524 | 127,195 | 0.0907 | 8 / 10 | 326 | 0.9405 | True |
| `exp22_s203_false_rec` | 203 | 60 / 60 | 0 / 0 | 23,994 | 98,775 | 0.0996 | 0 / 0 | 459 | 0.9276 | True |
| `exp23_s303_normal` | 303 | 60 / 60 | 0 / 0 | 23,476 | 109,034 | 0.0877 | 0 / 0 | 0 | 0.9415 | True |
| `exp24_s303_combined` | 303 | 60 / 60 | 0 / 0 | 24,293 | 141,604 | 0.0798 | 7 / 25 | 387 | 0.9379 | True |
| `exp25_s303_false_rec` | 303 | 60 / 60 | 0 / 0 | 23,172 | 110,876 | 0.0813 | 0 / 0 | 332 | 0.9378 | True |

*Table 6.2: Improved V2 and Multi-Seed Simulation Suite Summary (`exp11`–`exp25`, from `results/v2_experiment_summary.csv`).*

Key verified behavioral capabilities observed in the saved simulation artifacts include:

- **Physical SUMO Hazard Coupling (`RESEARCH_VALIDATION_REPORT.md`):** In `exp03_pothole_event` (edge `4319352#1`), mean vehicle speed dropped from `15.506 m/s` (`exp01`) to `4.506 m/s` (`98.65%` of FCD records `< 6.0 m/s`). In `exp04_accident_event` (edge `30350450#1`), vehicle `9` stopped (`< 0.2 m/s`) for `55 s`, reducing edge mean speed from `18.558 m/s` (`exp01`) to `9.106 m/s`.
- **Cluster-Head Failure Recovery (`exp09_ch_failure`):** Vehicle `44` entered `CH_FAILED` for `45` ticks (`75.062 s`–`119.062 s`), ceasing beacons and triggering `CH_TIMEOUT_OR_FAILURE` re-elections (`elections.csv`).
- **Dynamic Trust Degradation & Recovery (`exp06_on_off_attack`):** Vehicles `6` and `18` exhibited trust drops to `0.328` and `0.332` during active attack windows and recovery to `0.951` and `1.000` during benign windows.
- **Recommendation-Integrity Separation (`exp14_v2_false_traffic_rec`):** Benign vehicles maintained `rec_deviation = 0.015` (mean trust `0.942`, min `0.740`), while `FALSE_TRAFFIC_REC` attackers averaged `rec_deviation = 0.731` (max `0.950`, trust down to `0.636`).
- **SHA-256 Audit Verification & Tamper Detection:** All 10 V1 runs (`5,131`–`5,986` records each in `results/audit_verification.json`) and all 15 V2 runs (`audit_valid = True`) verified intact. Modifying `trust_decision` at record `10` in `exp08_combined_scenario/audit_log.csv` returned `(False, 10, "Hash mismatch (tampering detected) at record 10")`.
- **Automated Test Suite & UI Validation:** `tests/test_siov_framework.py` passed `10/10` tests in `15.33 s` for V1 (`EXPERIMENT_REPRODUCIBILITY.md`), and was subsequently expanded to `13` test functions covering V2 recommendation integrity, pre-retrieval trust privacy, and multi-seed outputs. All 8 replay dashboard pages passed `streamlit.testing.v1.AppTest` against `exp08_combined_scenario` (`RESEARCH_VALIDATION_REPORT.md`); note that static screenshot image files of the Streamlit dashboard are not saved in the repository.

## 6.2 Performance Visualization

The following seven figures are the actual Matplotlib plots generated by `src/run_pipeline.py` and `src/run_improved_pipeline.py` and stored in `results/plots/`.

![Baseline V1 Intrusion Detection Model and Trust-ML Comparison](../results/plots/ml_comparison.png)

*Figure 6.1: Baseline V1 Intrusion Detection Model and Trust–ML Comparison across Precision, Recall, F1-Score, and FPR on 18 held-out test vehicles (`29,809` rows). Source: `results/plots/ml_comparison.png`.*

![Dynamic Temporal Trust Evolution in exp08_combined_scenario](../results/plots/trust_evolution_exp08.png)

*Figure 6.2: Dynamic Temporal Trust Evolution comparing honest vs. malicious vehicles in `exp08_combined_scenario`, showing separation relative to the `0.60` Trusted and `0.40` Untrusted thresholds. Source: `results/plots/trust_evolution_exp08.png`.*

![Random Forest Gini Feature Importance in V1](../results/plots/feature_importance.png)

*Figure 6.3: Random Forest Gini Feature Importance across the 12 V1 observable features (`speed_deviation: 0.2122`, `event_report_consistency: 0.2074`). Source: `results/plots/feature_importance.png`.*

![Improved V2 8-Method Intrusion Detection Comparison](../results/plots/improved_ml_comparison.png)

*Figure 6.4: Improved V2 8-Method Intrusion Detection Comparison on 12 held-out test vehicles (`28,161` rows), contrasting Trust-Only, LR/RF baselines, Original OR Fusion, and Calibrated Fusion (`D`, `E`, `F`). Source: `results/plots/improved_ml_comparison.png`.*

![Confusion Matrices for Key V2 Detection Methods](../results/plots/improved_confusion_matrices.png)

*Figure 6.5: Held-Out Confusion Matrices for five key V2 detection methods (`A_Trust_Only`, `Original_OR_Fusion`, `D_Calibrated_RF_Trust_Fusion`, `E_Calibrated_LR_Trust_Fusion`, `F_Validation_Tuned_Fusion`). Source: `results/plots/improved_confusion_matrices.png`.*

![Attack-Wise Held-Out Detection Recall](../results/plots/attack_wise_detection.png)

*Figure 6.6: Attack-Wise Detection Recall on held-out test vehicles across all six attack categories (`FALSE_ACCIDENT`, `FALSE_POTHOLE`, `FALSE_ROAD_EVENT`, `FALSE_SPEED`, `FALSE_TRAFFIC_REC`, `ON_OFF`). Source: `results/plots/attack_wise_detection.png`.*

![Multi-Seed Generalization Stability](../results/plots/multi_seed_stability.png)

*Figure 6.7: Multi-Seed Generalization Stability showing held-out F1-Score across independent Erlangen SUMO route seeds (`42`, `203`, `303`). Source: `results/plots/multi_seed_stability.png`.*

## 6.3 Quantitative Result Analysis

### Standard Evaluation Metric Definitions

Given True Positives ($TP$: malicious ticks correctly flagged), True Negatives ($TN$: benign ticks correctly cleared), False Positives ($FP$: benign ticks falsely flagged), and False Negatives ($FN$: malicious ticks missed):

$$
\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}, \qquad
\text{Precision} = \frac{TP}{TP + FP}, \qquad
\text{Recall} = \frac{TP}{TP + FN} \tag{6.1}
$$

$$
F_1 = 2 \cdot \frac{\text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}, \qquad
\text{FPR} = \frac{FP}{FP + TN} \tag{6.2}
$$

ROC-AUC measures ranking separability across all thresholds ($TPR$ vs. $FPR$), PR-AUC (`average_precision_score`) summarizes Precision–Recall trade-offs under class imbalance (`2.942%` V1 / `4.682%` V2 malicious), and Detection Latency measures mean seconds elapsed between a malicious vehicle's first attack tick in a run and its first positive alert.

### Baseline V1 Results (`results/ml_metrics.json`)

| Method | Accuracy | Precision | Recall | F1-Score | FPR | ROC-AUC | PR-AUC | Latency (s) | CM `[[TN,FP],[FN,TP]]` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Random Forest** | 0.9681 | 0.5049 | 0.8031 | 0.6200 | 0.0263 | **0.9578** | **0.8216** | 13.125 | `[[28084, 760], [190, 775]]` |
| **Logistic Regression** | **0.9910** | **0.9145** | 0.7979 | **0.8522** | 0.0025 | 0.8964 | 0.8067 | **9.286** | `[[28772, 72], [195, 770]]` |
| **Isolation Forest** | 0.9221 | 0.1814 | 0.4000 | 0.2496 | 0.0604 | 0.8342 | 0.1615 | 27.571 | `[[27102, 1742], [579, 386]]` |
| **A. Trust-Only** (`< 0.62`) | 0.9769 | **0.9479** | 0.3016 | 0.4575 | **0.0006** | 0.7612 | 0.4298 | 38.429 | `[[28828, 16], [674, 291]]` |
| **B. ML-Only** (no trust) | 0.9556 | 0.4071 | **0.8176** | 0.5436 | 0.0398 | 0.9552 | 0.8172 | 13.625 | `[[27695, 1149], [176, 789]]` |
| **C. Combined Trust+ML** | 0.9678 | 0.5016 | 0.8093 | 0.6193 | 0.0269 | **0.9581** | 0.8014 | 13.125 | `[[28068, 776], [184, 781]]` |

*Table 6.3: Baseline V1 ML and Trust-Comparison Metrics (`results/ml_metrics.json` & `RESEARCH_VALIDATION_REPORT.md`).*

In V1, `Logistic Regression` achieved the highest F1 (`0.8522`) because `RandomForestClassifier(class_weight="balanced")` heavily upweighted the `2.942%` minority class and pushed `760` benign boundary samples above `p = 0.50`, and `C_Combined_Trust_ML` (`(trust < 0.62) | (rf_prob >= 0.50)`) inherited all `760` RF false positives plus `16` Trust-only false positives (`776` FPs). Additionally, `FALSE_ROAD_EVENT` (`255` rows) fell 100% into training vehicles under `random_state=42`, and `FALSE_TRAFFIC_REC` achieved `0.0%` (`0/130`) LR recall and `8.5%` (`11/130`) RF recall.

### Improved V2 Results (`results/IMPROVED_ML_COMPARISON.csv`, `improved_ml_comparison.json`)

| Method | Accuracy | Precision | Recall | F1-Score | F1 95% CI | FPR | ROC-AUC | PR-AUC | Latency (s) | CM `[[TN,FP],[FN,TP]]` |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| **A. Trust-Only** (`1-T >= 0.23`) | 0.9657 | 0.6656 | 0.1955 | 0.3022 | `[0.1576, 0.4309]` | 0.0039 | 0.6867 | 0.2060 | 34.750 | `[[26987,105],[860,209]]` |
| **B. LR ML-Only** | 0.9773 | 0.9072 | 0.4481 | 0.5999 | `[0.2965, 0.8009]` | 0.0018 | 0.8524 | 0.6402 | 19.000 | `[[27043,49],[590,479]]` |
| **B2. LR Full Features** | 0.9772 | 0.8538 | 0.4808 | 0.6152 | `[0.3430, 0.7974]` | 0.0032 | 0.8873 | 0.6361 | 20.375 | `[[27004,88],[555,514]]` |
| **C. Random Forest Base** | **0.9801** | **0.9653** | 0.4949 | 0.6543 | `[0.4294, 0.8236]` | **0.0007** | 0.8759 | 0.6600 | 19.625 | `[[27073,19],[540,529]]` |
| **Original OR Fusion** | 0.9691 | 0.5973 | 0.5716 | 0.5841 | `[0.4088, 0.7310]` | 0.0152 | 0.8568 | 0.5443 | 19.222 | `[[26680,412],[458,611]]` |
| **D. Calibrated RF + Trust** | 0.9791 | 0.8136 | 0.5837 | **0.6797** | `[0.4959, 0.8102]` | 0.0053 | 0.8912 | 0.6499 | 18.000 | `[[26949,143],[445,624]]` |
| **E. Calibrated LR + Trust** | 0.9700 | 0.5965 | **0.6445** | 0.6196 | `[0.4527, 0.7742]` | 0.0172 | 0.8900 | 0.6245 | **17.875** | `[[26626,466],[380,689]]` |
| **F. Validation-Tuned Fusion** | 0.9791 | 0.8202 | 0.5762 | 0.6769 | `[0.4907, 0.8094]` | 0.0050 | **0.8953** | **0.6749** | 18.000 | `[[26957,135],[453,616]]` |

*Table 6.4: Improved V2 8-Method Comparison on Held-Out Test Vehicles (`results/IMPROVED_ML_COMPARISON.csv`).*

**Precision–Recall Trade-Off and Calibration Impact:**  
`C_Random_Forest_Base` exhibits the highest precision (`0.9653`, `19` FPs) but misses over half of attack ticks (`Recall = 0.4949`). Conversely, `E_Calibrated_LR_Trust_Fusion` achieves the highest recall (`0.6445`) and fastest detection (`17.875 s`) at the cost of `466` FPs (`Precision = 0.5965`, `FPR = 0.0172`). `D_Calibrated_RF_Trust_Fusion` (`0.95 * P_RF_cal + 0.05 * (1 - T) >= 0.31`) achieves the best F1 (`0.6797`), **reducing false positives by 65.3%** compared to `Original_OR_Fusion` (`143` vs. `412` FPs) while increasing recall (`0.5837` vs. `0.5716`) and lowering latency (`18.000 s` vs. `19.222 s`). `F_Validation_Tuned_Fusion` achieves the highest ranking metrics (`ROC-AUC = 0.8953`, `PR-AUC = 0.6749`) with `FPR = 0.0050`. Top V2 RF Gini importances (`improved_ml_comparison.json`) were `speed_deviation` (`0.2055`), `rec_deviation` (`0.1983`), `direct_trust` (`0.1634`), and `rec_credibility` (`0.0921`).

### Attack-Wise and Multi-Seed Breakdown (`ATTACK_WISE_DETECTION.csv`, `MULTI_SEED_RESULTS.csv`)

| Attack Type | Test Samples | `A_Trust` | `B_LR_Only` | `C_RF_Base` | `Orig_OR` | `D_CalRF+T` | `E_CalLR+T` | `F_ValTuned` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `FALSE_SPEED` | 125 | 0.3760 | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** |
| `ON_OFF` | 135 | 0.6444 | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** |
| `FALSE_ACCIDENT` | 130 | 0.0462 | 0.0000 | 0.3615 | 0.4538 | 0.5692 | **0.7923** | 0.5308 |
| `FALSE_ROAD_EVENT` | 130 | 0.2308 | 0.0231 | 0.1308 | 0.6154 | 0.6077 | **0.7846** | 0.5923 |
| `FALSE_TRAFFIC_REC` | 419 | 0.0931 | 0.5155 | 0.4893 | 0.5036 | 0.5036 | **0.5346** | 0.5012 |
| `FALSE_POTHOLE` | 130 | 0.0000 | 0.0000 | 0.0000 | **0.0077** | 0.0000 | 0.0000 | 0.0000 |

*Table 6.5: Attack-Wise Recall on Held-Out Test Vehicles (`results/ATTACK_WISE_DETECTION.csv`).*

| Route Seed | Test / Malicious Rows | Method | Precision | Recall | F1-Score | FPR | ROC-AUC | PR-AUC |
|---:|---:|---|---:|---:|---:|---:|---:|---:|
| **42** | 11,253 / 650 | `A_Trust_Only` | 0.7692 | 0.2615 | 0.3904 | 0.0048 | 0.7164 | 0.3089 |
| **42** | 11,253 / 650 | `Original_OR_Fusion` | 0.6289 | 0.6154 | 0.6221 | 0.0223 | 0.8621 | 0.6100 |
| **42** | 11,253 / 650 | `D_Calibrated_RF_Trust_Fusion` | 0.8327 | 0.6354 | **0.7208** | 0.0078 | 0.9073 | 0.7228 |
| **42** | 11,253 / 650 | `E_Calibrated_LR_Trust_Fusion` | 0.6476 | **0.7154** | 0.6798 | 0.0239 | 0.9140 | 0.7144 |
| **42** | 11,253 / 650 | `F_Validation_Tuned_Fusion` | **0.8371** | 0.6246 | 0.7154 | **0.0075** | **0.9217** | **0.7615** |
| **203** | 5,832 / 290 | `A_Trust_Only` | 0.7667 | 0.0793 | 0.1437 | **0.0013** | 0.6562 | 0.1322 |
| **203** | 5,832 / 290 | `Original_OR_Fusion` | 0.6838 | 0.5966 | 0.6372 | 0.0144 | 0.8839 | 0.6515 |
| **203** | 5,832 / 290 | `D_Calibrated_RF_Trust_Fusion` | 0.8827 | 0.5966 | 0.7119 | 0.0042 | 0.9020 | 0.6457 |
| **203** | 5,832 / 290 | `E_Calibrated_LR_Trust_Fusion` | 0.6350 | **0.6000** | 0.6170 | 0.0180 | 0.9017 | 0.6660 |
| **203** | 5,832 / 290 | `F_Validation_Tuned_Fusion` | **0.8958** | 0.5931 | **0.7137** | 0.0036 | **0.9060** | **0.6736** |
| **303** | 5,682 / 129 | `A_Trust_Only` | 0.4103 | 0.1240 | 0.1905 | 0.0041 | 0.6459 | 0.1028 |
| **303** | 5,682 / 129 | `Original_OR_Fusion` | 0.6786 | 0.2946 | 0.4108 | 0.0032 | 0.7702 | 0.3460 |
| **303** | 5,682 / 129 | `D_Calibrated_RF_Trust_Fusion` | 0.9268 | 0.2946 | 0.4471 | 0.0005 | **0.7852** | 0.3950 |
| **303** | 5,682 / 129 | `E_Calibrated_LR_Trust_Fusion` | **0.9615** | **0.3876** | **0.5525** | **0.0004** | 0.7354 | **0.4073** |
| **303** | 5,682 / 129 | `F_Validation_Tuned_Fusion` | 0.9500 | 0.2946 | 0.4497 | **0.0004** | 0.7378 | 0.4018 |

*Table 6.6: Multi-Seed Generalization Metrics for Seeds 42, 203, and 303 (`results/MULTI_SEED_RESULTS.csv`).*

### Deterministic Reproducibility (`EXPERIMENT_REPRODUCIBILITY.md`)

| Experiment | Original SUMO (Loaded/Inserted) | Re-Run SUMO (Loaded/Inserted) | Original `messages.csv` | Re-Run `messages.csv` | Original `events.csv` | Re-Run `events.csv` |
|---|---:|---:|---:|---:|---:|---:|
| `exp01_normal_traffic` | 60 / 60 | 60 / 60 | 119,474 | 119,474 | 0 | 0 |
| `exp08_combined_scenario` | 60 / 60 | 60 / 60 | 153,281 | 153,281 | 34 | 34 |

*Table 6.7: Deterministic Reproducibility Comparison (`results/runs/` vs. `results/audit_repro/`).*

## 6.4 Limitations of the Current Implementation

Inspecting the codebase, validation reports (`KNOWN_LIMITATIONS.md`, `RESEARCH_VALIDATION_REPORT.md`, `FINAL_IMPROVEMENT_REPORT.md`, `PRIVACY_VALIDATION_REPORT.md`), and saved CSVs establishes the following verified limitations:

1. **`FALSE_POTHOLE` Detection Blind Spot (`0.0%` Recall in V2 Calibrated Models):** Across `130` held-out `FALSE_POTHOLE` attack rows, fake pothole reports lacking prior rejected CH event logs are indistinguishable from benign traffic in the 14 observable features (`ATTACK_WISE_DETECTION.csv`).
2. **Route Seed `101` Micro-Collision and Test-Partition Skew:** Seed `101` (`exp17`–`exp19`) experienced `1` SUMO collision and `1` teleport at `0.1 s` step length (`v2_experiment_summary.csv`) and had `0` malicious vehicles in the random 12-vehicle held-out test partition (`FINAL_IMPROVEMENT_REPORT.md`).
3. **Single-City Simulation Scope (No Real-World Deployment):** All 25 runs evaluate 60 vehicles on the Erlangen road network (`erlangen.net.xml`); cross-city geometry transfer (e.g., other cities) and physical vehicle hardware damage (e.g., tyre/suspension effects) are not modeled.
4. **Offline Observer CSV (`trust_decisions.csv`) for ML Benchmarking:** While C++ wireless packets (`SIOVVehicleApp.cc`), `ClusterTrustManager`, and `TrustDataAccessService` strictly enforce cluster trust isolation, `SIOVCoordinator` still writes a unified `trust_decisions.csv` per run on disk for offline research ML feature extraction (`PRIVACY_VALIDATION_REPORT.md`).
5. **Disk-Polling Live View vs. Direct Network Socket Streaming:** The Streamlit SOC dashboard replays processed datasets (`Pages 1–8`) and monitors active runs via disk CSV polling (`Page 0: safe_read_live_csv`), rather than streaming live packets over a network socket from `opp_run`.
6. **Dashboard Page 7 Artifact Scope:** While `load_ml_and_summary()` loads `improved_ml_comparison.json`, `render_ml_research()` in `dashboard/pages_impl.py` currently renders V1 `ml_metrics.json` and `experiment_summary.csv`.
7. **Default Python Prior Fills for Un-Evaluated Cluster Heads:** Cluster Heads do not evaluate themselves in `memberTrustTable`. Consequently, `detector.py` and `improved_detector.py` fill missing CH/first-tick trust columns with fixed defaults (`temporal/direct/indirect = 0.78`, `MC/CR = 1.0`, `rec_credibility = 1.0`, `rec_deviation = 0.0`).
8. **RSU Relay CSV Logging Gap & Broadcast Loss Metric Definition:** `SIOVRsuApp::onWSM()` relays `1–2` `VERIFIED_EVENT_ALERT` frames in `exp03`, `exp04`, `exp08`, and `exp10` without logging TX rows to `messages.csv`, and `summarize_mac_scalars()` computes PHY/MAC broadcast airframe loss (`TotalLostPackets / (receivedWSMs + TotalLostPackets)`) over the `2600 m` interference distance rather than unicast application PDR.
9. **Cross-Run Benign Feature Duplication in V1 & Local Audit Scope:** In V1 (`exp01`–`exp10`), sharing `erlangen_60.rou.xml` (`seed=42`) produced `8,986` identical benign feature rows across runs (mitigated in V2 via seeds `42`, `101`, `203`, `303`). Additionally, `TamperEvidentAuditLog` provides local SHA-256 hash-chain tamper detection rather than distributed multi-node consensus.

---

# Chapter 7: Conclusion

## 7.1 Summary of Implemented System and Verified Findings

This project implements and validates a simulation-based S-IoV security and reliability framework combining Eclipse SUMO `1.22.0`, OMNeT++ `6.3.0`, Veins `5.3.1`, INET `4.6.0`, Python `3.13.7`, Scikit-learn `1.9.1`, SHA-256 hash-chained audit logging, and a 9-view Streamlit SOC dashboard over the Erlangen road network (`60` vehicles, `25` coupled simulation experiments).

Key verified achievements demonstrated in the repository evidence include:

- **Coupled Mobility, Clustering & Resilience:** Verified bidirectional SUMO–OMNeT++ execution (`60/60` loaded and inserted vehicles, `0` collisions across seeds `42`, `203`, `303`), physical pothole speed drops (`15.506` $\to$ `4.506 m/s`), physical accident stopping (`55 s`) with `changeRoute()` rerouting, and `CH_TIMEOUT_OR_FAILURE` cluster recovery (`exp09_ch_failure`).
- **Cluster-Restricted Trust & Recommendation-Integrity Defense:** Implemented $DT$, $IT$, $CT$, and temporal $T(t)$ alongside V2 `RecommendationIntegrityEvaluator`, separating `FALSE_TRAFFIC_REC` attackers (`rec_deviation = 0.731`) from honest vehicles (`0.015`) while enforcing `0` cross-cluster protocol leaks and pre-retrieval authorization (`TrustDataAccessService`).
- **Leakage-Free Calibrated Trust + ML Intrusion Detection:** Eliminated train/validation/test vehicle overlap (`36/12/12` split, `145,700` rows in V2) and improved held-out F1 from `0.3022` (Trust-Only) and `0.5841` (`Original_OR_Fusion`) to `0.6797` (`D_Calibrated_RF_Trust_Fusion`), cutting false positives by `65.3%` (`143` vs. `412`), achieving `100%` recall on `FALSE_SPEED` and `ON_OFF`, and raising `FALSE_TRAFFIC_REC` recall from `0.0%`/`8.5%` (V1) to `53.46%` (`E_Calibrated_LR_Trust_Fusion`).
- **Tamper-Evident Auditability & Reproducibility:** Verified 100% valid SHA-256 hash chains across all 25 runs, deterministic row-for-row re-run parity (`exp01`, `exp08`), and interactive inspection via the 9-view Streamlit SOC dashboard—while documenting honest remaining gaps such as `0.0%` `FALSE_POTHOLE` recall and single-city simulation scope.
