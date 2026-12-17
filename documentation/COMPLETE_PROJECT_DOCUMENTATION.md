# Complete Project Documentation: Enhancing Vehicular Network Reliability Through Dynamic Trust Evaluation

**Research Focus**: Trust-Aware Machine Learning Approach for Intrusion Detection and Verified Road Event Dissemination in the Social Internet of Vehicles (S-IoV)  
**Workspace**: `c:\Users\dalav\siov-research` (WSL2 mount: `/c/Users/dalav/siov-research`)  
**Documentation Mode**: Read-only project audit and mentor-ready technical guide based strictly on observed files, simulation logs, datasets, and test outputs.

---

## 0. How to Explain This Project to Your Mentor (5-Minute Walkthrough)

> **30-Second Elevator Pitch**  
> *"Sir/Ma'am, in the Social Internet of Vehicles (S-IoV), vehicles form social clusters and warn each other about potholes or accidents. Encryption stops outsiders, but an **authenticated insider** can still send fake speeds or fake hazard alerts. In this project, we built a coupled **SUMO + OMNeT++ / Veins** vehicular simulation on the real Erlangen road network with **60 vehicles**, combined **dynamic cluster-based trust** with **calibrated Machine Learning**, enforced **pre-retrieval cluster trust privacy**, logged decisions in a **SHA-256 hash chain**, and built an **8-page SOC dashboard** to visualize and verify everything across **25 experiments and 4 route seeds**."*

### Step-by-Step Story to Walk Your Mentor Through
1. **The Real Simulation (Not Synthetic CSVs)**:
   - We did **not** generate fake Python trajectories. **SUMO 1.22.0** moves 60 vehicles on the real **Erlangen, Germany** road network, while **OMNeT++ 6.3.0 + Veins 5.3.1** simulates real IEEE 802.11p V2V/V2I wireless communication (`SimplePathlossModel` + `SimpleObstacleShadowing` for buildings) via TraCI.
   - Potholes (`exp03`, `exp08`, `exp16`) physically slow vehicles down in SUMO (`4.51 m/s` vs `15.51 m/s` normal), and accidents (`exp04`) physically stop a vehicle (`55s`) so surrounding cars detect congestion, send `EVENT_REPORT`s over 802.11p, verify them via independent corroboration, and reroute.
2. **Dynamic Clustering & Cluster Head (CH) Privacy**:
   - Vehicles group dynamically using distance (`400m`), 802.11p link quality, speed similarity, heading similarity, and hysteresis (so they don't ping-pong between clusters).
   - **Privacy Rule**: Only a Cluster Head computes and sees trust for its *own* cluster members. When CHs alert other clusters (`VERIFIED_EVENT_ALERT`), `trustFeedbackScore` is stripped (`-1.0`). In Python, `TrustDataAccessService` enforces role authorization **before** returning records to the dashboard (`Outside Observer` gets `0` rows).
3. **Why Both Trust AND Machine Learning Are Needed**:
   - **Trust alone** (`A_Trust_Only`) decays slowly (`0.8*T(t-1) + 0.2*Combined`), so it catches only `19.6%` of malicious ticks (`F1 = 0.3022`) and takes **`34.75s`** to react.
   - **Original uncalibrated OR fusion** (`Trust < 0.62 OR Balanced_RF >= 0.50`) reacted faster but caused **`412` false positives** (`F1 = 0.5841`).
   - **Our Improved Calibrated RF + Trust Fusion** (`D_Calibrated_RF_Trust_Fusion`, tuned strictly on validation vehicles, never test vehicles) achieved **`F1 = 0.6797`** and cut false positives by **`65.3%`** (`143` vs `412`), cutting latency from `34.75s` down to **`18.0s`**.
4. **Solving the Hardest Attack (`FALSE_TRAFFIC_REC`)**:
   - A clever attacker reports honest speed (`speed_deviation = 0`) while quietly sending fake peer recommendations (`0.05`) to smear honest neighbors.
   - Originally (`exp01`–`exp10`), Logistic Regression had **`0%`** recall (`0/130`) on this attack. By adding **Recommendation-Integrity Evaluation** (`rec_credibility`, `rec_deviation`, and outlier-filtering in Indirect Trust), held-out recall jumped to **`50.36%–53.46%`**, and a single malicious node can no longer poison an honest vehicle's trust.
5. **Auditability & Live Demo**:
   - Every trust decision, CH election, and verified event is linked in a local **SHA-256 hash chain** (`audit_log.csv`), verified valid across all `25/25` runs, with a live **Simulate Tamper Test** button on Page 8 of the Streamlit dashboard.

### Quick Numbers Card (Keep Handy During Your Presentation)
- **Vehicles & Network**: `60` vehicles, Erlangen (`2.6 km × 3.0 km`), `200s` per run, `0` collisions/teleports on seeds `42, 203, 303` (`1` collision on `seed=101`).
- **Experiments**: `25` coupled simulations (`exp01`–`exp10` baseline V1 + `exp11`–`exp25` improved V2 across `4` route seeds).
- **Datasets**: `97,732` rows (V1) and `145,700` rows (V2), `0` vehicle overlap across Train (`36`) / Val (`12`) / Test (`12`) vehicles.
- **Best Detection**: `D_Calibrated_RF_Trust_Fusion` (`F1 = 0.6797`, `FPR = 0.0053`, `ROC-AUC = 0.8912`); `F_Validation_Tuned_Fusion` (`ROC-AUC = 0.8953`, `PR-AUC = 0.6749`).
- **Tests**: `13/13` `pytest` tests passing (`19.48s`); `8/8` Streamlit pages verified via `AppTest`.

---

## 1. Project Overview and Research Motivation

- **Project Title**: Enhancing Vehicular Network Reliability Through Dynamic Trust Evaluation.
- **Research Domain**: Vehicular Ad-Hoc Networks (VANETs), Social Internet of Vehicles (S-IoV), V2X Cybersecurity, Dynamic Trust Management, and Machine Learning Intrusion Detection.
- **S-IoV vs. Conventional IoV**: Conventional IoV focuses primarily on physical kinematic connectivity (Vehicle-to-Vehicle [V2V] and Vehicle-to-Infrastructure [V2I] packet exchange). **Social Internet of Vehicles (S-IoV)** treats vehicles as autonomous social peers that organize into dynamic, mobility-aware clusters, maintain local trust tables over observed behavioral and communication history, exchange peer recommendations, and corroborate physical road-hazard claims before propagating verified alerts across clusters.
- **Motivation & Real-World Importance**: Safety-critical V2X applications (pothole warnings, accident alerts, cooperative rerouting) fail if compromised or selfish vehicles broadcast falsified speeds, fabricate accidents/potholes, behave intermittently (on-off attacks), or poison peer recommendations. Purely cryptographic authentication cannot detect an authenticated insider node reporting false sensor/telemetry values; therefore, dynamic trust evaluation combined with calibrated machine learning intrusion detection and tamper-evident audit logging is required.

---

## 2. Problem Statement and Objectives

### Problem Statement
In dense urban vehicular networks, an insider attacker can forge kinematic telemetry (`FALSE_SPEED`), alternate between honest and malicious phases (`ON_OFF`), inject fake road hazards (`FALSE_ACCIDENT`, `FALSE_POTHOLE`, `FALSE_ROAD_EVENT`), or manipulate indirect trust (`FALSE_TRAFFIC_REC`) without violating link-layer framing. Relying solely on slow-decaying Exponentially Weighted Moving Average (EWMA) trust yields high detection latency and low recall (`0.1955–0.3016`), whereas uncalibrated ML fusion using logical `OR` (`trust_pred OR rf_prob >= 0.50`) causes excessive false positives (`412–776` FPs). Furthermore, exposing per-vehicle trust tables across clusters violates intra-cluster trust privacy.

### Research Objectives
1. Couple a validated 60-vehicle Erlangen SUMO mobility model with IEEE 802.11p Veins/OMNeT++ wireless simulation (`libsiov.so`) without modifying the baseline Veins installation.
2. Implement mobility-aware dynamic clustering and hysteresis-stabilized Cluster Head (CH) election with failure recovery.
3. Implement cluster-restricted Direct, Indirect (recommendation-integrity-protected), and Temporal Trust with strict pre-retrieval privacy enforcement.
4. Simulate physical SUMO road hazards (potholes and accidents) and evidence-based event verification (`PROVISIONAL`, `VERIFIED`, `REJECTED`) with inter-cluster alert dissemination and SUMO rerouting.
5. Inject all 6 attack categories (`FALSE_SPEED`, `ON_OFF`, `FALSE_ROAD_EVENT`, `FALSE_ACCIDENT`, `FALSE_POTHOLE`, `FALSE_TRAFFIC_REC`) while isolating ground truth from ML features.
6. Benchmark Trust-only, ML-only, uncalibrated `OR` fusion, and validation-calibrated Trust + ML fusion across vehicle-wise splits and multiple SUMO route seeds.
7. Maintain a SHA-256 hash-chained tamper-evident audit log and an 8-page Dark SOC Streamlit dashboard.

---

## 3. Complete Project Folder Structure

Workspace scan (excluding `.venv`, `.pytest_cache`, and `__pycache__`) recorded **839 project files** across the following layout (`dashboard/.venv` is also present on disk as an external Python virtual environment):

```text
siov-research/
├── README.md, ARCHITECTURE.md, requirements.txt
├── RESEARCH_VALIDATION_REPORT.md, METRIC_VERIFICATION.csv, KNOWN_LIMITATIONS.md
├── EXPERIMENT_REPRODUCIBILITY.md, SESSION_RESUME_STATUS.md
├── FINAL_IMPROVEMENT_REPORT.md, PRIVACY_VALIDATION_REPORT.md
├── UPDATED_RESEARCH_METHODOLOGY.md, UPDATED_EXPERIMENT_REPRODUCIBILITY.md
├── IMPROVED_ML_COMPARISON.csv, MULTI_SEED_RESULTS.csv, ATTACK_WISE_DETECTION.csv
├── documentation/
│   └── COMPLETE_PROJECT_DOCUMENTATION.md
├── simulation/
│   ├── run_sim.sh                    # Headless Cmdenv runner (exp01..exp25)
│   ├── run_visual.sh                 # Qtenv + sumo-gui runner
│   ├── src/                          # C++ Veins app & custom .msg (compiled to libsiov.so)
│   ├── scenarios/erlangen/           # erlangen.net.xml, routes, omnetpp.ini, NED
│   ├── backup/                       # Pre-improvement & baseline Veins snapshots
│   └── configs/                      # [EMPTY skeleton directory]
├── src/
│   ├── data_collection/pipeline.py   # SUMO XML + OMNeT++ .sca parser & exporter
│   ├── clustering/engine.py          # Python mirror of dynamic clustering & CH election
│   ├── trust/engine.py               # Trust math, RecommendationIntegrityEvaluator, TrustDataAccessService
│   ├── communication/analytics.py    # 9-category message stats & leak verification
│   ├── events/verifier.py            # PROVISIONAL / VERIFIED / REJECTED corroboration engine
│   ├── attacks/validator.py          # Attack metadata summary & supported types
│   ├── ml/detector.py                # Baseline ML (exp01-exp10: RF, LR, IsoForest, OR fusion)
│   ├── ml/improved_detector.py       # V2 calibrated fusion, 3-way split, multi-seed & attack-wise eval
│   ├── audit/hash_chain.py           # SHA-256 hash-linked audit logger & verifier
│   ├── run_pipeline.py               # V1 orchestrator (exp01-exp10)
│   └── run_improved_pipeline.py      # V2 & multi-seed orchestrator (exp11-exp25)
├── dashboard/
│   ├── app.py                        # 8-page Dark SOC Streamlit entry point
│   ├── pages_impl.py                 # Page renderers (with pre-retrieval privacy calls)
│   ├── components/data_loader.py     # Cached loaders + TrustDataAccessService bridge
│   ├── components/theme.py           # Dark SOC CSS & KPI cards
│   └── assets/, pages/               # [EMPTY skeleton directories]
├── data/
│   ├── processed/                    # Per-run CSVs (exp01..exp25), ml_dataset.csv, ml_v2_dataset.csv
│   └── raw/, attacks/, clusters/, events/, trust/  # [EMPTY skeleton directories]
├── models/                           # 6 serialized .joblib models
├── results/
│   ├── runs/                         # Raw OMNeT++ + SUMO + coordinator outputs (exp01..exp25)
│   ├── audit_repro/                  # Reproducibility re-runs (exp01, exp08)
│   ├── visual_demo_exp01_normal_traffic/ # Partial Qtenv run log (port 9999 conflict)
│   ├── plots/                        # 7 research PNG charts
│   └── *.csv, *.json                 # Summaries, predictions, audit & ML metrics
└── tests/test_siov_framework.py      # 13 automated pytest unit & integration tests
```

---

## 4. System Architecture

```mermaid
flowchart TB
    subgraph SIM["Coupled Simulation Layer (WSL2 opp_env)"]
        SUMO["SUMO 1.22.0\nErlangen (60 vehicles)\nfcd.xml, summary.xml, tripinfo.xml"]
        TRACI["TraCI + veins_launchd\nPorts 9991-9998"]
        OMNET["OMNeT++ 6.3.0 / Veins 5.3.1\nlibsiov.so (SIOVVehicleApp, SIOVRsuApp)\n802.11p MAC/PHY + SimpleObstacleShadowing"]
        COORD["SIOVCoordinator\nHazard/Attack Injector & CSV Logger"]
        SUMO <--> TRACI <--> OMNET
        OMNET --> COORD
    end

    subgraph PY["Python Processing, Trust, ML & Audit Layer"]
        PIPE["src/data_collection/pipeline.py\nUTM32->WGS84 + .sca + XML Join"]
        TRUST["src/trust/engine.py\nRecommendationIntegrityEvaluator\nTrustDataAccessService (Pre-Retrieval Auth)"]
        ML1["src/ml/detector.py (exp01-10)"]
        ML2["src/ml/improved_detector.py (exp11-25)\nCalibrated RF/LR + Validation-Tuned Fusion"]
        AUDIT["src/audit/hash_chain.py\nSHA-256 prev_hash -> current_hash"]
        COORD --> PIPE
        SUMO --> PIPE
        PIPE --> TRUST
        PIPE --> ML1
        PIPE --> ML2
        PIPE --> AUDIT
    end

    subgraph UI["8-Page Dark SOC Dashboard (Streamlit)"]
        LOADER["dashboard/components/data_loader.py"]
        PAGES["dashboard/app.py + pages_impl.py"]
        TRUST --> LOADER --> PAGES
        ML2 --> LOADER
        AUDIT --> LOADER
    end
```

```mermaid
sequenceDiagram
    participant M as Member Vehicle (SIOVVehicleApp)
    participant CH as Cluster Head (SIOVVehicleApp)
    participant OCH as External CH / RSU
    participant SUMO as SUMO via TraCI
    M->>CH: CLUSTER_STATUS_UPDATE / CLUSTER_JOIN_REQUEST (802.11p)
    M->>CH: MEMBER_REPORT (reportedSpeed + recTargetId + recDirectTrust)
    CH->>CH: Compute DT, RecCredibility, Robust IT, Temporal Trust
    CH-->>M: TRUST_FEEDBACK (receiverSumoId=M, private score)
    SUMO-->>M: Physical Pothole slowdown / Accident stoppage
    M->>CH: EVENT_REPORT (POTHOLE / ACCIDENT)
    CH->>CH: Corroborate unique reporters -> PROVISIONAL / VERIFIED / REJECTED
    CH->>M: EVENT_VERIFICATION
    CH->>OCH: VERIFIED_EVENT_ALERT (trustFeedbackScore = -1.0, NO trust table)
    OCH->>SUMO: Receiving vehicles call traciVehicle->changeRoute() on verified ACCIDENT
```

---

## 5. SUMO Implementation

- **Version**: Eclipse SUMO `1.22.0` (running in WSL2 `opp_env`, `/nix/store/...-sumo-1.22.0/bin/sumo`).
- **Road Network**: Erlangen, Germany (`simulation/scenarios/erlangen/erlangen.net.xml`, `1,052,158` bytes, copied unmodified from `~/vanet-workspace/veins-5.3.1/examples/veins/`).
  - Projection from `<location>` tag: `+proj=utm +zone=32 +ellps=WGS84 +datum=WGS84 +units=m +no_defs`.
  - `convBoundary`: `644465.09, 5491786.25` to `647071.55, 5494795.98` (approx. `2,606.5 m × 3,009.7 m`).
  - `origBoundary` (WGS84): `10.998195, 49.560791` to `11.034775, 49.587847`.
  - Polygon layer: `erlangen.poly.xml` (`188,142` bytes).
- **Vehicle & Route Generation**: Generated via `sumo-1.22.0/tools/randomTrips.py` + `duarouter` with `--begin 0 --end 60 --period 1.0 --min-distance 1200 --fringe-factor 2 --validate` (exactly **60 vehicles**, IDs `0`–`59`, departing `0.00s` to `59.00s`):
  - `erlangen_60.rou.xml` (seed `42`, baseline & V2 `exp01`–`exp16`) — `0` collisions, `0` teleports.
  - `erlangen_60_s101.rou.xml` (seed `101`, `exp17`–`exp19`) — `1` collision and `1` teleport at `0.1s` step length (`meanSpeed` intact, logged honestly in `v2_experiment_summary.csv`).
  - `erlangen_60_s203.rou.xml` (seed `203`, `exp20`–`exp22`) — `0` collisions, `0` teleports.
  - `erlangen_60_s303.rou.xml` (seed `303`, `exp23`–`exp25`) — `0` collisions, `0` teleports.
  - *(Note: `erlangen_60_s202.rou.xml` had 1 collision/teleport during initial validation and was removed; unused.)*
- **Simulation Parameters & Outputs**: `begin = 0`, `end = 200s`, `step-length = 0.1s` (`TraCIScenarioManager.updateInterval = 1s`). Outputs exported per run into `results/runs/<exp>/`: `fcd.xml` (~15 MB, sampled at `1.0s` into `9,759–9,996` records per run), `summary.xml`, and `tripinfo.xml`.
- **Startup**: `simulation/run_sim.sh` dynamically writes `run_<CONFIG>.sumo.cfg` and `run_<CONFIG>.launchd.xml` and launches `veins_launchd -c sumo -p <PORT>` (ports `9991`–`9998`, avoiding the pre-existing Qtenv/launchd process on port `9999`).

---

## 6. OMNeT++ and Veins Implementation

- **Simulator Stack**: OMNeT++ `6.3.0` (`build: 251110-bb3d6a4731`), Veins `5.3.1`, INET `4.6.0` (loaded via `opp_env 0.36.1`).
- **Non-Invasive Linking**: `~/vanet-workspace/veins-5.3.1/` was left untouched. Custom C++ sources in `simulation/src/` compile via `opp_makemake` into `simulation/src/libsiov.so` (`724,168` bytes) and link against `-lveins` at runtime.
- **NED Topology (`simulation/scenarios/erlangen/SIOVErlangenScenario.ned`)**: Extends `org.car2x.veins.nodes.Scenario`, instantiating `rsu[1]: RSU` (`SIOVRsuApp` at `(1300, 1500, 5)`), `tls[0]: TrafficLight`, `coordinator: SIOVCoordinator`, and dynamic `node[0..59]: Car` (`SIOVVehicleApp` + `Nic80211p` + `TraCIMobility`).
- **Wireless Channel (`omnetpp.ini` & `config.xml`)**:
  - `playgroundSizeX = 3200m`, `playgroundSizeY = 3200m`, `playgroundSizeZ = 50m` (expanded from Veins' `3000m` to prevent out-of-playground TraCI errors at `y = 3028.42m`).
  - IEEE 802.11p: `txPower = 20mW`, `bitrate = 6Mbps`, `minPowerLevel = -110dBm`, `noiseFloor = -98dBm`, `maxInterfDist = 2600m`, `SimplePathlossModel (alpha=2.0)`, `SimpleObstacleShadowing (db-per-cut=9, db-per-meter=0.4)`, `Decider80211p (5.890 GHz)`, `monopole` antenna (`antenna.xml`).
- **Custom Packet (`simulation/src/SIOVMessage.msg`)**: Extends `BaseFrame1609_4` with `msgCategory` (9 categories), `senderSumoId`, `receiverSumoId`, `clusterId`, `targetClusterId`, `senderRole`, `memberCount`, `chScore`, `senderPosX/Y`, `reportedSpeed`, `headingDeg`, `roadEdge`, `eventId`, `eventType`, `eventState`, `eventPosX/Y`, `severity`, `creationTime`, `expiryTime`, `evidenceSummary`, `trustFeedbackScore`, `recTargetId`, `recDirectTrust`, `isMaliciousTx`, `seqNum`.
- **Verified Packet Consistency**: In `exp01`, `exp02`, `exp05`, `exp06`, `exp07`, `exp09`, OMNeT++ scalar `generatedWSMs == SentPackets == messages.csv (TX)` to the exact single packet (`23,820 == 23,820 == 23,820` in `exp01`). In `exp03`, `exp04`, `exp08`, `exp10`, `generatedWSMs` exceeds `csv_tx` by `1–2` packets because `SIOVRsuApp::onWSM` (`simulation/src/SIOVRsuApp.cc`) relays `VERIFIED_EVENT_ALERT` via `sendDelayedDown(fwd)` without logging a coordinator `"TX"` row.
- **All 9 Message Categories**: Verified both transmitted and received over 802.11p in `exp03`, `exp04`, `exp08`, `exp10`, and `exp16`.

---

## 7. Vehicle & RSU Communication, Clustering, and CH Election

- **Dynamic Clustering (`SIOVVehicleApp::updateClusteringAndElection` & `src/clustering/engine.py`)**:
  - Vehicles broadcast `CLUSTER_STATUS_UPDATE` every `1.0s` (`tickInterval`, jittered `uniform(0.05, 0.25)` at spawn; neighbors expire after `3.5s`).
  - Candidate CH suitability score (for `dist <= 400m` and `memberCount < 12`):
    $$\text{SUITABILITY} = 0.25\,\text{Prox} + 0.20\,\text{Reach} + 0.20\,\text{SpeedSim} + 0.20\,\text{DirSim} + 0.15\,\text{LinkStab}$$
    where $\text{Prox} = \max(0, 1 - d/R)$, $\text{Reach} = \text{rxCount}/\max(1,\text{expectedCount})$, $\text{SpeedSim} = \max(0, 1 - |\Delta v|/20)$, $\text{DirSim} = 0.5(1+\cos\Delta\theta)$, $\text{LinkStab} = \min(1, \Delta t_{\text{seen}}/10)$.
  - Hysteresis prevents ping-pong switching (`clusterHysteresis = 0.15`, `minClusterResidence = 5.0s`). Small CHs (`<= 2` members) can merge into stronger nearby CHs (`CH_CLUSTER_MERGE`).
- **Cluster Head Election (`computeMyChScore`)**:
  $$\text{CH\_SCORE} = 0.30\,\text{Neighbour} + 0.25\,\text{LinkQuality} + 0.25\,\text{MobilityStability} + 0.20\,\text{TrustScore}$$
  with `chHysteresis = 0.12`, `minLeadershipTime = 6.0s`, `chTrustThreshold = 0.50`.
- **Verified Failure Recovery (`exp09_ch_failure`)**: Vehicle `44` simulated `CH_FAILED` for 45 ticks (`75.062s–119.062s`), triggering `CH_TIMEOUT_OR_FAILURE` re-elections across `76.052s–84.069s`.

---

## 8. Bengaluru Traffic Simulation

- **NOT PRESENT / NOT IMPLEMENTED**: This project uses the **Erlangen, Germany** OpenStreetMap-derived SUMO road network (`erlangen.net.xml`). No Bengaluru map, demand profile, or simulation exists in this repository.

---

## 9. Trust Evaluation Mechanism and Mathematical Formulas

Implemented in `SIOVVehicleApp::evaluateMemberTrustAndSendFeedback` (`simulation/src/SIOVVehicleApp.cc`) and mirrored in `src/trust/engine.py` (`TrustConfig`, `ClusterTrustManager`, `RecommendationIntegrityEvaluator`):

1. **Direct Trust ($DT$)**:
   $$DT = \text{clamp}_{[0,1]}\big(0.40 \cdot MC + 0.30 \cdot CR + 0.30 \cdot BC\big)$$
   - **Communication Reliability ($CR$)**: $\min(1.0, \text{reportsReceived} / \max(1, \text{reportsExpected}))$.
   - **Message Consistency ($MC$)**: Penalizes reported speed mismatch against beacon-observed trajectory speed beyond a `3.0 m/s` tolerance ($\text{speedPenalty} = \min(1, (|\Delta v|-3)/12)$, plus `+0.15` if also diverging $>8\text{ m/s}$ from cluster peer median), and deducts $\min(0.65, 0.35 \cdot \text{rejectedEventsCount})$. Normal braking/congestion stays within tolerance and is not penalized.
   - **Behavioural Consistency ($BC$)**: $\text{mean}(MC_{1..8}) \cdot (1 - \text{std}(MC_{1..8}))$. In V2 (`exp11`–`exp25`), if `inconsistentRecCount >= 2` and `recCredibility < 0.70`, $BC \leftarrow BC \cdot \text{recCredibility}$.

2. **Recommendation-Integrity Evaluation (V2 Enhancement, `exp11`–`exp25`)**:
   - Reference trust for target $j$: $R(j) = 0.5\,DT(j) + 0.5\,\text{median}(\text{peer\_recs}(j))$ if $\ge 3$ peers observed $j$, else $DT(j)$.
   - Recommender $k$'s deviation: $\text{recDeviation}(k) = \text{mean}_{j} |\text{rec}(k \to j) - R(j)|$.
   - If $\text{recDeviation}(k) > 0.30$: $\text{recCredibility}(k) \leftarrow 0.65\,\text{recCredibility}(k) + 0.35\,\max(0, 1 - \text{recDeviation}(k))$; else $0.85\,\text{recCredibility}(k) + 0.15$.
   - **Worked Example (`exp14_v2_false_traffic_rec`)**: Benign vehicles average $\text{recDeviation} = 0.015$ (trust mean `0.942`, min `0.740`), while `FALSE_TRAFFIC_REC` attackers sending `0.05` against `~0.85–0.95` honest peers average $\text{recDeviation} = 0.731$ (max `0.950`, trust dropping to `0.636`).

3. **Indirect Trust ($IT$) & Poisoning Resistance**:
   $$IT(CH, j) = \frac{\sum_{k \in \mathcal{K}_j} \text{rec}(k \to j) \cdot T(CH, k) \cdot C(k)}{\sum_{k \in \mathcal{K}_j} T(CH, k) \cdot C(k)}$$
   where $\mathcal{K}_j$ includes intra-cluster peers $k \neq j$ with $T(CH, k) \ge 0.60$ and $\text{recCredibility } C(k) \ge 0.55$, **excluding** uncorroborated single extreme mismatches ($|\text{rec}(k \to j) - DT(j)| > 0.35$ when $<2$ recommenders agree). If denominator $\le 10^{-6}$, $IT(CH,j)$ safely falls back to $DT(j)$. *(In V1 `exp01`–`exp10`, $C(k)$ was implicitly `1.0` without outlier exclusion.)*

4. **Dynamic Temporal Trust & Categories**:
   $$\text{COMBINED}(t) = 0.70\,DT(t) + 0.30\,IT(t)$$
   $$T(t) = 0.80\,T(t-1) + 0.20\,\text{COMBINED}(t), \quad T(0) = 0.75$$
   Categories: `0.80–1.00` **Highly Trusted**, `0.60–0.79` **Trusted**, `0.40–0.59` **Suspicious**, `< 0.40` **Untrusted**.

5. **Trust Privacy Enforcement**:
   - C++ packets: `memberTrustTable` is CH-local; `TRUST_FEEDBACK` sets `receiverSumoId = mId` and is ignored unless `senderId == currentChId`; `VERIFIED_EVENT_ALERT` sets `trustFeedbackScore = -1.0` (`0` privacy leaks verified by `summarize_messages()`).
   - Python Pre-Retrieval Access Control: `TrustDataAccessService` (`src/trust/engine.py`) filters `trust.csv` using `TrustAccessContext(viewer_role, viewer_cluster_id, viewer_vehicle_id)` **before** returning data to `dashboard/components/data_loader.py` (`Outside Observer` receives `0` rows while retaining aggregate non-identifying metrics). *Caveat*: `SIOVCoordinator` writes a unified simulation-observer `trust_decisions.csv` on disk for offline research/ML evaluation.

---

## 10. Attack Models, Physical Events, and Malicious Behaviour

All 6 attack types are configured via `*.coordinator.attackerSpec` in `omnetpp.ini`, injected in `SIOVVehicleApp.cc`, and logged separately with ground truth in `attacks.csv`:

1. **`FALSE_SPEED`**: Adds `+16.5 m/s` to `reportedSpeed` in `MEMBER_REPORT` while `speed_actual` remains physical SUMO speed (in `exp05`, malicious mean `speed_actual = 13.388` vs `speed_reported = 29.888 m/s`).
2. **`ON_OFF`**: Alternates honest and false-speed windows (`onOffCycleSeconds = 30s`, `onOffDutyRatio = 0.5`), demonstrating trust degradation (`0.328–0.332` in `exp06`) and recovery (`0.951–1.000`).
3. **`FALSE_ACCIDENT`**: Fabricates `EVENT_REPORT` (`ACCIDENT`) every `6s` at offset `(+480, -480) m`.
4. **`FALSE_POTHOLE`**: Fabricates `EVENT_REPORT` (`POTHOLE`) every `6s` at offset `(+480, -480) m`.
5. **`FALSE_ROAD_EVENT`**: Fabricates `EVENT_REPORT` (`ROAD_HAZARD`) every `6s` at offset `(+480, -480) m`.
6. **`FALSE_TRAFFIC_REC`**: Reports honest speed (`speed_deviation = 0`) while injecting poisoned peer trust recommendation `recDirectTrust = 0.05` on `MEMBER_REPORT`.

- **Explicitly NOT Implemented**: Position manipulation/spoofing in beacons (`senderPosX/Y`), Sybil identity forging, and coordinated multi-node collusion attacks are **NOT IMPLEMENTED**.
- **Physical SUMO Road Events & Corroboration (`EventVerifier`, `evaluatePendingEvents`)**:
  - **Pothole (`exp03`, `exp08`, `exp16`, etc.)**: On edge `4319352#1`, `traciVehicle->slowDown(4.5, 2.0)` / `setMaxSpeed(4.5)` reduces mean edge speed from `15.506 m/s` (`exp01`) to `4.506 m/s` (`98.65%` of FCD records `< 6.0 m/s` in `exp03`).
  - **Accident (`exp04`, `exp08`, `exp16`, etc.)**: On edge `30350450#1`, involved vehicle `9` stops (`setSpeed(0)`) for `55–60s` (`exp04` edge mean speed drops from `18.558` to `9.106 m/s`), and vehicles receiving `VERIFIED_EVENT_ALERT` reroute via `traciVehicle->changeRoute`.
  - **Verification States**: Unique reporters deduplicated; `>= 2` unique reporters & `weightedSupport >= 1.15` -> `VERIFIED`; single untrusted reporter (`< 0.45` after `4s`) or uncorroborated (`>= 10s`) -> `REJECTED`.

---

## 11. Dataset Generation and Preprocessing

- **Raw Sources (`results/runs/<exp>/`)**: SUMO (`fcd.xml`, `summary.xml`, `tripinfo.xml`), OMNeT++ (`*-0.sca`, `*.vec`), and `SIOVCoordinator` CSVs (`mobility_telemetry.csv`, `messages.csv`, `clusters.csv`, `elections.csv`, `trust_decisions.csv`, `events.csv`, `attacks.csv`).
- **Preprocessing (`src/data_collection/pipeline.py`)**:
  - Joins `mobility_telemetry.csv` with `1.0s`-sampled `fcd.xml` on `(round(timestamp), vehicle_id)` and converts Erlangen UTM32 coordinates to WGS84 `(lat, lon)` via `pyproj`.
  - Outputs per-run clean CSVs + `run_metadata.json` into `data/processed/<exp>/`.
- **ML Feature Datasets**:
  - **`ml_dataset.csv` (V1, `exp01`–`exp10`)**: `97,732` rows × `36` columns (`94,857` benign [`97.06%`], `2,875` malicious [`2.94%`], `60` vehicles, `10` runs). Missing values exist only in metadata/optional columns (`cluster_id`/`cluster_head_id`: `13,181` unclustered ticks; `attack_type`: `94,857` benign rows; `behavioural_consistency`: `47,686`); the `12` ML features have `0` missing values (using explicit prior fills `0.78` for un-evaluated CHs/first ticks).
  - **`ml_v2_dataset.csv` (V2, `exp11`–`exp25`)**: `145,700` rows × `39` columns (`138,878` benign [`95.32%`], `6,822` malicious [`4.68%`], `60` vehicles, `15` runs). Attack breakdown: `FALSE_TRAFFIC_REC` (`2,990`), `FALSE_SPEED` (`1,165`), `FALSE_ROAD_EVENT` (`762`), `FALSE_ACCIDENT` (`750`), `FALSE_POTHOLE` (`620`), `ON_OFF` (`535`).
- **Actual Sample Rows (`ml_v2_dataset.csv`)**:
  - Benign: `{run_id: 'exp11_v2_normal_traffic', timestamp: 1.146, vehicle_id: 0, actual_speed: 1.982, reported_speed: 1.982, speed_deviation: 0.0, direct_trust: 0.78, indirect_trust: 0.78, dynamic_trust: 0.78, rec_credibility: 1.0, rec_deviation: 0.0, is_malicious: 0}`
  - Malicious: `{run_id: 'exp12_v2_false_speed', timestamp: 45.18, vehicle_id: 14, actual_speed: 17.297, reported_speed: 33.797, speed_deviation: 16.5, direct_trust: 0.78, indirect_trust: 0.78, dynamic_trust: 0.78, rec_credibility: 1.0, rec_deviation: 0.0, is_malicious: 1, attack_type: 'FALSE_SPEED'}`

---

## 12. Machine Learning Implementation, Training, and Evaluation

### Pipeline 1: Baseline V1 (`src/ml/detector.py`, `exp01`–`exp10`)
- **Features (`12`)**: `actual_speed`, `reported_speed`, `speed_deviation`, `message_consistency`, `comm_reliability`, `packet_delivery_ratio`, `direct_trust`, `indirect_trust`, `dynamic_trust`, `message_frequency`, `behaviour_change`, `event_report_consistency` (zero ground-truth columns in `X`).
- **Split**: `GroupShuffleSplit(test_size=0.30, random_state=42)` grouped by `vehicle_id` (`42` train vehicles / `67,923` rows vs `18` test vehicles / `29,809` rows; **`0` vehicle overlap**).
- **Models & Hyperparameters**:
  - `RandomForestClassifier(n_estimators=150, max_depth=10, class_weight="balanced", random_state=42)`
  - `Pipeline([StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)])`
  - `Pipeline([StandardScaler(), IsolationForest(contamination=0.05, random_state=42)])` (fitted on normal training rows)
  - `A_Trust_Only` (`dynamic_trust < 0.62`), `B_ML_Only` (RF on 7 non-trust features), `C_Combined_Trust_ML` (`trust_pred == 1 | rf_prob >= 0.50`).
- **V1 Results (`results/ml_metrics.json` + forensic audit)**:
  - **Random Forest**: Acc `0.9681`, Prec `0.5049`, Rec `0.8031`, F1 `0.6200`, FPR `0.0263`, ROC-AUC `0.9578`, PR-AUC `0.8216`, Latency `13.125s`, CM `[[28084,760],[190,775]]`.
  - **Logistic Regression**: Acc `0.9910`, Prec `0.9145`, Rec `0.7979`, **F1 `0.8522`**, FPR `0.0025`, ROC-AUC `0.8964`, PR-AUC `0.8067`, Latency `9.286s`, CM `[[28772,72],[195,770]]`.
  - **Isolation Forest**: Acc `0.9221`, Prec `0.1814`, Rec `0.4000`, F1 `0.2496`, FPR `0.0604`, ROC-AUC `0.8342`, PR-AUC `0.1615`, Latency `27.571s`.
  - **A_Trust_Only**: F1 `0.4575` (Prec `0.9479`, Rec `0.3016`, FPR `0.0006`, Latency `38.429s`).
  - **B_ML_Only**: F1 `0.5436` (Prec `0.4071`, Rec `0.8176`, FPR `0.0398`).
  - **C_Combined_Trust_ML**: F1 `0.6193` (Prec `0.5016`, Rec `0.8093`, FPR `0.0269`). *Why V1 OR fusion lagged*: `class_weight="balanced"` inflated RF probabilities above `0.50` (`760` FPs), and `FALSE_TRAFFIC_REC` had `0%` LR / `8.5%` RF recall without recommendation-integrity features.

### Pipeline 2: Improved V2 Calibrated Fusion (`src/ml/improved_detector.py`, `exp11`–`exp25`)
- **Features (`14`)**: Adds observable `rec_credibility` and `rec_deviation`. Top RF V2 importances: `speed_deviation` (`0.2055`), `rec_deviation` (`0.1983`), `direct_trust` (`0.1634`), `rec_credibility` (`0.0921`).
- **3-Way Vehicle-Wise Split**: `36` Train (`87,119` rows, `4,205` mal) / `12` Val (`30,420` rows, `1,548` mal) / `12` Test (`28,161` rows, `1,069` mal); **`0` vehicle overlap** across all 3 splits; all 6 attack categories present in Test.
- **Calibration & Tuning**: `CalibratedClassifierCV(..., cv=3)` (`isotonic` for RF, `sigmoid` for LR) fitted on `Train` only; weights & thresholds tuned on `Validation` only maximizing `Validation F1` subject to `Validation FPR <= 0.015`.
- **V2 Held-Out Test Results (`IMPROVED_ML_COMPARISON.csv`)**:

| Method | Precision | Recall | F1-Score | F1 95% CI | FPR | ROC-AUC | PR-AUC | Latency (s) | CM `[[TN,FP],[FN,TP]]` |
|---|---:|---:|---:|---|---:|---:|---:|---:|---|
| `A_Trust_Only` (`tau=0.23`) | 0.6656 | 0.1955 | 0.3022 | `[0.1576, 0.4309]` | 0.0039 | 0.6867 | 0.2060 | 34.750 | `[[26987,105],[860,209]]` |
| `B_LR_ML_Only` | 0.9072 | 0.4481 | 0.5999 | `[0.2965, 0.8009]` | 0.0018 | 0.8524 | 0.6402 | 19.000 | `[[27043,49],[590,479]]` |
| `B2_Logistic_Regression_Full` | 0.8538 | 0.4808 | 0.6152 | `[0.3430, 0.7974]` | 0.0032 | 0.8873 | 0.6361 | 20.375 | `[[27004,88],[555,514]]` |
| `C_Random_Forest_Base` | **0.9653** | 0.4949 | 0.6543 | `[0.4294, 0.8236]` | **0.0007** | 0.8759 | 0.6600 | 19.625 | `[[27073,19],[540,529]]` |
| `Original_OR_Fusion` | 0.5973 | 0.5716 | 0.5841 | `[0.4088, 0.7310]` | 0.0152 | 0.8568 | 0.5443 | 19.222 | `[[26680,412],[458,611]]` |
| **`D_Calibrated_RF_Trust_Fusion`** (`0.95*P_RF + 0.05*(1-T) >= 0.31`) | 0.8136 | 0.5837 | **0.6797** | `[0.4959, 0.8102]` | 0.0053 | 0.8912 | 0.6499 | 18.000 | `[[26949,143],[445,624]]` |
| `E_Calibrated_LR_Trust_Fusion` (`0.85*P_LR + 0.15*(1-T) >= 0.09`) | 0.5965 | **0.6445** | 0.6196 | `[0.4527, 0.7742]` | 0.0172 | 0.8900 | 0.6245 | **17.875** | `[[26626,466],[380,689]]` |
| `F_Validation_Tuned_Fusion` (`0.70*P_RF + 0.15*P_LR + 0.15*(1-T) >= 0.31`) | 0.8202 | 0.5762 | 0.6769 | `[0.4907, 0.8094]` | 0.0050 | **0.8953** | **0.6749** | 18.000 | `[[26957,135],[453,616]]` |

- **Attack-Wise Held-Out Recall (`ATTACK_WISE_DETECTION.csv`)**:
  - `FALSE_SPEED` (`125` rows): `1.0000` (all ML/fusion methods) vs `0.3760` (`A_Trust_Only`).
  - `ON_OFF` (`135` rows): `1.0000` (all ML/fusion methods) vs `0.6444` (`A_Trust_Only`).
  - `FALSE_ACCIDENT` (`130` rows): `0.7923` (`E`), `0.5692` (`D`), `0.5308` (`F`), `0.0462` (`A_Trust_Only`).
  - `FALSE_ROAD_EVENT` (`130` rows): `0.7846` (`E`), `0.6077` (`D`), `0.5923` (`F`), `0.2308` (`A_Trust_Only`).
  - `FALSE_TRAFFIC_REC` (`419` rows): **`0.5346`** (`E`), **`0.5036`** (`D`), **`0.5012`** (`F`) vs `0.0931` (`A_Trust_Only`).
  - `FALSE_POTHOLE` (`130` rows): `0.0000` (`D`/`E`/`F`), `0.0077` (`Original_OR_Fusion`) — remains undetected because unrejected fake pothole ticks matched benign feature values.

---

## 13. Complete Experiments and Multi-Seed Summary (`exp01`–`exp25`)

All 25 runs configured `60` vehicles (`loaded = 60`, `inserted = 60`) for `200s` on Erlangen:

| Run ID | Seed | Focus / Config | TX / RX Msgs | Mean Delay (ms) | Verified / Rejected Events | Attack Records | Mean Trust |
|---|---:|---|---:|---:|---:|---:|---:|
| `exp01_normal_traffic` | 42 | Baseline normal traffic | 23,820 / 95,647 | 0.0954 | 0 / 0 | 0 | 0.9394 |
| `exp02_dynamic_clustering` | 43 | Clustering (`commRange=280m`) | 23,978 / 94,937 | 0.0970 | 0 / 0 | 0 | 0.9396 |
| `exp03_pothole_event` | 44 | Pothole on `4319352#1` (`25–185s`) | 23,388 / 132,955 | 0.0637 | 5 / 0 | 0 | 0.9508 |
| `exp04_accident_event` | 45 | Accident on `30350450#1` (`50–110s`) | 23,707 / 90,784 | 0.1111 | 2 / 0 | 0 | 0.9369 |
| `exp05_false_speed_attack` | 46 | 5 `FALSE_SPEED` attackers | 24,049 / 96,016 | 0.1047 | 0 / 0 | 630 | 0.9102 |
| `exp06_on_off_attack` | 47 | 4 `ON_OFF` attackers | 24,214 / 96,246 | 0.0969 | 0 / 0 | 280 | 0.9156 |
| `exp07_false_event_attack` | 48 | False accident/pothole/road + rec | 24,462 / 96,665 | 0.1073 | 0 / 19 | 166 | 0.9272 |
| `exp08_combined_scenario` | 49 | Pothole + accident + 5 attackers | 24,063 / 129,215 | 0.0684 | 6 / 10 | 279 | 0.9305 |
| `exp09_ch_failure` | 50 | CH failure at `75–120s` (veh 44) | 23,795 / 95,754 | 0.0985 | 0 / 0 | 0 | 0.9347 |
| `exp10_trust_ml_benchmark` | 51 | Pothole + accident + 8 attackers | 23,606 / 126,879 | 0.0679 | 5 / 10 | 475 | 0.9124 |
| `exp11_v2_normal_traffic` | 42 | V2 normal baseline | 23,771 / 95,198 | 0.1004 | 0 / 0 | 0 | 0.9378 |
| `exp12_v2_false_speed` | 42 | V2 `FALSE_SPEED` | 24,010 / 95,837 | 0.0958 | 0 / 0 | 630 | 0.8900 |
| `exp13_v2_on_off` | 42 | V2 `ON_OFF` | 23,812 / 95,219 | 0.0918 | 0 / 0 | 280 | 0.9146 |
| `exp14_v2_false_traffic_rec` | 42 | V2 dedicated `FALSE_TRAFFIC_REC` | 23,972 / 95,433 | 0.1029 | 0 / 0 | 513 | 0.9332 |
| `exp15_v2_false_event` | 42 | V2 false events | 23,944 / 94,375 | 0.1042 | 0 / 31 | 97 | 0.9286 |
| `exp16_v2_combined` | 42 | V2 pothole + accident + all 6 types | 23,565 / 127,822 | 0.0761 | 5 / 19 | 293 | 0.9333 |
| `exp17_s101_normal` | 101 | Multi-seed normal (`1` collision/teleport) | 23,385 / 116,458 | 0.0798 | 0 / 0 | 0 | 0.9459 |
| `exp18_s101_combined` | 101 | Multi-seed combined (`1` collision/teleport) | 23,760 / 130,728 | 0.0822 | 7 / 16 | 351 | 0.8969 |
| `exp19_s101_false_rec` | 101 | Multi-seed `FALSE_TRAFFIC_REC` (`1` coll/tp) | 23,858 / 114,371 | 0.0926 | 0 / 0 | 477 | 0.9305 |
| `exp20_s203_normal` | 203 | Multi-seed normal (`0` coll/tp) | 23,388 / 96,791 | 0.0969 | 0 / 0 | 0 | 0.9363 |
| `exp21_s203_combined` | 203 | Multi-seed combined (`0` coll/tp) | 24,524 / 127,195 | 0.0907 | 8 / 10 | 326 | 0.9405 |
| `exp22_s203_false_rec` | 203 | Multi-seed `FALSE_TRAFFIC_REC` (`0` coll/tp) | 23,994 / 98,775 | 0.0996 | 0 / 0 | 459 | 0.9276 |
| `exp23_s303_normal` | 303 | Multi-seed normal (`0` coll/tp) | 23,476 / 109,034 | 0.0877 | 0 / 0 | 0 | 0.9415 |
| `exp24_s303_combined` | 303 | Multi-seed combined (`0` coll/tp) | 24,293 / 141,604 | 0.0798 | 7 / 25 | 387 | 0.9379 |
| `exp25_s303_false_rec` | 303 | Multi-seed `FALSE_TRAFFIC_REC` (`0` coll/tp) | 23,172 / 110,876 | 0.0813 | 0 / 0 | 332 | 0.9378 |

- **Strongest Benchmark Configuration**: `exp16_v2_combined` + `D_Calibrated_RF_Trust_Fusion` (`F1 = 0.6797`, `ROC-AUC = 0.8912`, `FPR = 0.0053`), while `F_Validation_Tuned_Fusion` achieved the highest overall `ROC-AUC` (`0.8953`) and `PR-AUC` (`0.6749`).
- **Multi-Seed Results (`MULTI_SEED_RESULTS.csv`)**: Seed `101` had `0` malicious vehicles inside the random 12-vehicle test partition; across the remaining held-out seeds (`42`, `203`, `303`), `D_Calibrated_RF_Trust_Fusion` achieved F1 `0.7208` (`42`), `0.7119` (`203`), and `0.4471` (`303`), consistently beating `A_Trust_Only` (`0.3904`, `0.1437`, `0.1905`) and `Original_OR_Fusion` (`0.6221`, `0.6372`, `0.4108`).
- **Determinism (`results/audit_repro/`)**: Re-running `exp01` and `exp08` produced exact row-for-row parity (`119,474 == 119,474` messages; `153,281 == 153,281` messages, `34 == 34` events).

---

## 14. Audit Log and Integrity Verification

- **Mechanism (`src/audit/hash_chain.py`, `TamperEvidentAuditLog`)**: Local append-only SHA-256 hash chain linking `seq`, `timestamp`, `vehicle_id`, `cluster_id`, `cluster_head_id`, `trust_decision`, `event_id`, `detection_decision`, and `prev_hash` (genesis `"0"*64`) into `current_hash`.
- **Not a Distributed Blockchain**: There is no consensus protocol, P2P ledger replication, or mining; integrity is verified locally by `verify_records()` / `verify_csv()`.
- **`audit_valid` Status**: `True` across **all 25 runs** (`exp01`–`exp10`: `5,131–5,986` records each in `results/audit_verification.json`; `exp11`–`exp25`: all `True` in `results/v2_experiment_summary.csv`). Modifying row `10` of `exp08/audit_log.csv` triggered immediate failure: `Hash mismatch (tampering detected) at record 10`.

---

## 15. Streamlit Dashboard (`dashboard/`)

- **Entry Point**: `dashboard/app.py` (`streamlit run dashboard/app.py`), styled in `components/theme.py` (Dark SOC theme) and backed by `components/data_loader.py` (`TrustDataAccessService` pre-retrieval authorization) and `pages_impl.py`.
- **8 Implemented Pages** (verified via `AppTest`, `DASHBOARD_8_PAGES_VERIFIED`):
  1. `1. Command Centre`: Run KPIs, SUMO vehicle lifecycle curve, cluster size curve, OMNeT++ MAC stats.
  2. `2. Live Vehicle Map`: MapLibre dark basemap + `erlangen.net.xml` road polylines, cluster-colored markers, `♛` CH markers, `400m` rings, intra/inter-cluster links, potholes, accidents, role-scoped hover tooltips, vehicle trust history.
  3. `3. Cluster Intelligence`: Active clusters, member bars, election reason breakdown, 2D spatial topology graph.
  4. `4. Trust Intelligence`: Pre-retrieval authorized trust plots and tables (`Outside Observer` blocked with privacy-preserving aggregate summary).
  5. `5. Road Events & Cybersecurity`: Pothole/accident verification timeline, attack breakdown, verified alert dissemination path.
  6. `6. Communication Analytics`: Member->CH, CH->Member, CH->CH counts, all 9 message categories, 802.11p delay histogram, MAC loss stats.
  7. `7. ML & Research Results`: Confusion matrix viewer, RF feature importance, V1 ML metrics & experiment summary. *(Note: `data_loader.py` loads `improved_ml_comparison.json`, while `pages_impl.py` Page 7 currently renders the V1 `ml_metrics.json` layout.)*
  8. `8. Audit & System Logs`: SHA-256 chain status, interactive **Simulate Tamper Test** button, and `omnetpp.log` viewer.
- **Mode**: Replays persisted simulation runs via the sidebar `Simulation Time (s)` slider (not live socket streaming).

---

## 16. Testing and Validation (`tests/test_siov_framework.py`)

Executed `python -m pytest tests/test_siov_framework.py -v` cleanly with **13 passed in 19.48s** (`0` failed, `0` skipped):
- `test_trust_calculations_and_bounds`
- `test_trust_privacy_and_dashboard_redaction`
- `test_dynamic_clustering_and_ch_failure_replacement`
- `test_event_verification_deduplication_and_false_rejection`
- `test_sha256_audit_hash_chain_and_tamper_detection`
- `test_no_data_leakage_in_ml_features`
- `test_real_simulation_outputs_and_consistency`
- `test_pothole_and_accident_physical_sumo_effects`
- `test_omnet_scalars_and_ml_metrics_artifacts`
- `test_dashboard_data_loading`
- `test_recommendation_integrity_and_poisoning_resistance`
- `test_pre_retrieval_trust_privacy_enforcement`
- `test_improved_ml_false_rec_and_multi_seed_outputs`

---

## 17. Installation, Execution, and End-to-End Workflow

- **Environment**: Windows 11 (`Python 3.13.7`: `pandas 2.3.3`, `numpy 2.4.2`, `scikit-learn 1.9.1`, `streamlit 1.55.0`, `plotly 6.6.0`, `pyproj 3.8.0`, `joblib 1.6.0`, `matplotlib 3.10.8`, `pytest 9.2.0`) + WSL2 `opp_env` (`OMNeT++ 6.3.0`, `Veins 5.3.1`, `INET 4.6.0`, `SUMO 1.22.0`).
- **Exact Commands**:
  - Build C++ (`WSL`): `wsl -d opp_env bash -c ". ~/.nix-profile/etc/profile.d/nix.sh && ~/.venv/bin/opp_env run --workspace ~/vanet-workspace -c 'cd /c/Users/dalav/siov-research/simulation/src && make -j4 MODE=release'"`
  - Run Simulation (`WSL`): `wsl -d opp_env bash -c ". ~/.nix-profile/etc/profile.d/nix.sh && ~/.venv/bin/opp_env run --workspace ~/vanet-workspace -c '/c/Users/dalav/siov-research/simulation/run_sim.sh exp16_v2_combined 9991 erlangen_60.rou.xml'"`
  - Process V1 (`Windows`): `python src\run_pipeline.py`
  - Process V2/Multi-Seed (`Windows`): `python src\run_improved_pipeline.py`
  - Run Tests (`Windows`): `python -m pytest tests\test_siov_framework.py -v`
  - Launch Dashboard (`Windows`): `streamlit run dashboard\app.py`
- **Resolved Errors Recorded in Logs**: (1) `SIOVErlangenScenario.ned` package mismatch fixed by aligning empty package; (2) `veins_launchd` port `9999` collision (`Errno 98`, visible in `results/visual_demo_exp01_normal_traffic/launchd.log`) avoided by running headless batches on ports `9991–9998`; (3) Playground boundary crash at `(2632.41, 3028.42)` resolved by expanding `playgroundSizeX/Y` to `3200m`; (4) CSV float-casting mismatch on `audit_log.csv` fixed via string normalization in `verify_dataframe()`.

---

## 18. Research Contributions, Limitations, Incomplete Features & Future Work

- **Implemented & Experimentally Demonstrated**: Coupled 60-vehicle Erlangen Veins/SUMO framework; 9-category 802.11p cluster protocol; hysteresis-stabilized clustering & CH failure recovery; physical SUMO pothole/accident effects; Recommendation-Integrity Evaluation raising held-out `FALSE_TRAFFIC_REC` recall from `0.0–8.5%` to `50.36–53.46%`; validation-calibrated RF + Trust fusion (`F1 = 0.6797`, `-65.3%` FPs vs original OR fusion); pre-retrieval `TrustDataAccessService`; SHA-256 hash-chain audit logs; 8-page Dark SOC dashboard.
- **Partially Implemented / Incomplete Features**:
  - `FALSE_POTHOLE` held-out test recall remains `0.0000` (`0/130`).
  - `dashboard/pages_impl.py` Page 7 does not yet render `improved_ml_comparison.json` tables alongside V1 `ml_metrics.json`.
  - `seed=101` (`exp17–exp19`) had `1` SUMO collision/teleport and `0` malicious vehicles in its random test partition.
  - `SIOVRsuApp` relays `1–2` verified alerts without logging TX rows to `messages.csv`.
  - Empty skeleton folders remain (`dashboard/assets`, `dashboard/pages`, `data/raw`, `data/attacks`, `data/clusters`, `data/events`, `data/trust`, `simulation/configs`).
- **Not Implemented (Future Work)**: Position spoofing, Sybil attacks, multi-node collusion, explainable ML (SHAP/LIME), live socket streaming into Streamlit, cross-city maps (e.g., Bengaluru), and distributed blockchain consensus.

---

## 19. Condensed File Inventory (Core Artifacts)

| File / Directory | Purpose | Status |
|---|---|---|
| `simulation/src/SIOVVehicleApp.cc/.h/.ned` | Vehicle clustering, CH election, trust, recommendation integrity, hazards, attacks | Implemented & Compiled |
| `simulation/src/SIOVCoordinator.cc/.h/.ned` | Scenario config, hazard/attack registry, per-run CSV telemetry | Implemented & Compiled |
| `simulation/src/SIOVRsuApp.cc/.h/.ned` | RSU `VERIFIED_EVENT_ALERT` relay (omits CSV TX log) | Implemented (Minor gap) |
| `simulation/src/SIOVMessage.msg` | 9-category `BaseFrame1609_4` packet extension | Implemented & Compiled |
| `simulation/run_sim.sh` / `run_visual.sh` | Headless (`Cmdenv`) and GUI (`Qtenv`, port 9999 conflict) runners | Implemented / Visual partial |
| `simulation/scenarios/erlangen/*` | Erlangen map, 60-vehicle routes (`s42,s101,s203,s303`), `omnetpp.ini` (`exp01–exp25`) | Implemented & Verified |
| `src/data_collection/pipeline.py` | SUMO XML + OMNeT++ `.sca` + UTM->WGS84 exporter | Implemented & Verified |
| `src/clustering/engine.py` | Dynamic clustering & CH election mirror | Implemented & Tested |
| `src/trust/engine.py` | Trust math, `RecommendationIntegrityEvaluator`, `TrustDataAccessService` | Implemented & Tested |
| `src/communication/analytics.py` | 9-category message & privacy-leak analytics | Implemented & Tested |
| `src/events/verifier.py` | `PROVISIONAL` / `VERIFIED` / `REJECTED` verifier | Implemented & Tested |
| `src/attacks/validator.py` | 6-attack metadata validator | Implemented & Tested |
| `src/ml/detector.py` / `improved_detector.py` | V1 ML baseline & V2 calibrated Trust+ML fusion + multi-seed eval | Implemented & Verified |
| `src/audit/hash_chain.py` | SHA-256 hash-chain logger & verifier | Implemented & Tested |
| `src/run_pipeline.py` / `run_improved_pipeline.py` | V1 (`exp01–10`) and V2 (`exp11–25`) end-to-end pipelines | Implemented & Executed |
| `dashboard/app.py`, `pages_impl.py`, `components/*` | 8-page Dark SOC Streamlit app with pre-retrieval trust privacy | Implemented & Verified |
| `tests/test_siov_framework.py` | 13 automated unit & integration tests | Implemented & Passed (13/13) |
| `results/runs/exp01..exp25` & `data/processed/*` | Raw & processed outputs for all 25 experiments | Generated & Verified |
| `models/*.joblib` & `results/plots/*.png` | 6 trained ML models & 7 research plots | Generated & Verified |
| `dashboard/pages`, `dashboard/assets`, `data/raw`, `simulation/configs` | Initial workspace skeleton folders | Unused (Empty) |

---

## 20. Mentor Q&A / Viva Defense Cheat Sheet

Use these concise, evidence-backed answers if your mentor asks deep technical questions:

1. **Q: Why can't cryptographic signatures or PKI alone solve this problem?**  
   **A:** Cryptography verifies *who* sent a packet, not whether the *contents* are truthful. All 6 attacks we simulate (`FALSE_SPEED`, `ON_OFF`, `FALSE_ACCIDENT`, `FALSE_POTHOLE`, `FALSE_ROAD_EVENT`, `FALSE_TRAFFIC_REC`) model **authenticated insider nodes** sending valid 802.11p frames with falsified sensor/trust values.
2. **Q: Is your dataset synthetic or actually from a network simulator?**  
   **A:** It is 100% from coupled **SUMO 1.22.0 + OMNeT++ 6.3.0 / Veins 5.3.1** runs. Cross-checking OMNeT++ `.sca` files against `messages.csv` shows exact 1:1 packet agreement (e.g., `23,820` `generatedWSMs == SentPackets == csv_tx` in `exp01`).
3. **Q: Why did you use Erlangen instead of Bengaluru/another city?**  
   **A:** Erlangen (`erlangen.net.xml`) is the validated reference network shipped with Veins 5.3.1, complete with building obstacle polygons (`erlangen.poly.xml`) and UTM Zone 32 projection metadata. Cross-city transferability is explicitly documented as future work rather than claimed without testing.
4. **Q: How do you prove there is no ML data leakage?**  
   **A:** First, `FORBIDDEN_LEAKAGE_COLUMNS` (`is_malicious`, `attack_type`, `start_time`, `end_time`, etc.) are strictly excluded from the 14 input features (`assert` check in `improved_detector.py`). Second, we use a **3-way vehicle-wise `GroupShuffleSplit`** (`36` Train / `12` Val / `12` Test vehicles) with `vehicle_overlap = 0`. Third, probability calibration (`CalibratedClassifierCV`) uses `Train` only, and threshold/weight tuning uses `Validation` only—never `Test`.
5. **Q: Why did your improved fusion beat the original `OR` fusion, and why not just use Logistic Regression?**  
   **A:** The original `OR` fusion (`Trust < 0.62 | Balanced_RF >= 0.50`) inherited `412–760` false positives from unbalanced class weights. In V2, calibrating Random Forest via isotonic regression and tuning weights on `Validation` (`0.95*P_RF_cal + 0.05*(1-T) >= 0.31`) raised F1 from `0.5841` to **`0.6797`** (beating `LR Full` `0.6152` and `RF Base` `0.6543`) while cutting false positives by **65.3%** (`143` vs `412`).
6. **Q: How did you handle `FALSE_TRAFFIC_REC` (recommendation poisoning)?**  
   **A:** In V1 (`exp01`–`exp10`), `FALSE_TRAFFIC_REC` had `0%` recall in LR because attackers sent honest speeds (`speed_deviation = 0`). In V2 (`exp11`–`exp25`), Cluster Heads compare each peer recommendation against their own direct trust and peer median (`rec_deviation`, `rec_credibility`) and block uncorroborated single extreme mismatches (`> 0.35`) from poisoning `IT`. This raised held-out `FALSE_TRAFFIC_REC` recall to **`50.36%–53.46%`**.
7. **Q: Is your audit log a blockchain?**  
   **A:** **No**, and we explicitly avoid claiming blockchain. It is a local **SHA-256 cryptographic hash chain** (`TamperEvidentAuditLog`, `prev_hash -> current_hash`) that detects any post-hoc modification (`verify_csv` catches row-level tampering immediately across all `25/25` runs).
8. **Q: What are the honest remaining weaknesses you are transparent about?**  
   **A:** (1) `FALSE_POTHOLE` held-out test recall remained `0%` (`0/130`) when unrejected fake pothole ticks matched benign kinematics; (2) `seed=101` had `1` SUMO micro-collision and `0` malicious vehicles in its random 12-vehicle test split; (3) the dashboard replays saved runs via time slider rather than live `opp_run` socket streaming; and (4) `pages_impl.py` Page 7 displays V1 `ml_metrics.json` while `improved_ml_comparison.json` is stored in `results/` and `IMPROVED_ML_COMPARISON.csv`.

### 2-Minute Live Demo Flow for Your Mentor
1. Run `streamlit run dashboard\app.py` and select **`exp16_v2_combined`** (or **`exp08_combined_scenario`**) at **`t = 90s`**.
2. **Page 1 (Command Centre)**: Point out `60/60` inserted SUMO vehicles, active clusters, and real 802.11p TX/RX & MAC loss counts.
3. **Page 2 (Live Vehicle Map)**: Show Erlangen streets, color-coded clusters, gold `♛` Cluster Heads, 400m comm rings, orange pothole (`POTHOLE_4319352`), red accident (`ACCIDENT_30350450`), and yellow inter-cluster alerts. Hover over a node, then switch sidebar **Viewer Authorization Role** to **`Outside Observer`** to prove trust scores disappear (**pre-retrieval privacy**).
4. **Page 5 (Road Events & Cybersecurity)**: Show `VERIFIED` real hazards vs `REJECTED` fake reports.
5. **Page 8 (Audit & System Logs)**: Click **Simulate Tamper Test** to demonstrate live SHA-256 hash-chain tamper detection.
