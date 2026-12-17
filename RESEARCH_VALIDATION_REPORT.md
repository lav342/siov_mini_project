# S-IoV Research Validation Audit Report

**Project**: *Enhancing Vehicular Network Reliability Through Dynamic Trust Evaluation*  
**Audit Date**: 2026-12-08  
**Audit Scope**: Independent verification of simulation authenticity, dynamic clustering & trust, road events & attacks, ML intrusion detection, hash-chain audit logging, Streamlit dashboard, and reproducibility.  
**Rule Applied**: All claims below are verified directly against source files, simulation logs, datasets, and test outputs observed during this audit without altering project code or fabricating results.

---

## Executive Summary & Issue Classification

| Severity | Count | Summary |
|---|---:|---|
| **CRITICAL** | 0 | No fabricated data, no train/test vehicle leakage, no broken simulation pipelines, and no unverified core claims were found. |
| **MAJOR** | 3 | (1) `FALSE_TRAFFIC_REC` attacks evade current 12-feature ML detectors (`119/130` FN in RF, `130/130` FN in LR); (2) `C_Combined_Trust_ML` (`F1=0.6193`) underperforms `Logistic Regression` (`F1=0.8522`) due to uncalibrated OR fusion with `rf_prob >= 0.50`; (3) Dashboard trust privacy loads full `trust.csv` in Python before filtering via `apply_dashboard_trust_privacy()`, and `SIOVCoordinator` logs a global observer `trust_decisions.csv` across all clusters. |
| **MINOR** | 6 | (1) Python fills `0.78` prior trust for CHs/uninitialized ticks in `detector.py` and `pages_impl.py`; (2) `SIOVRsuApp` relays 1–2 `VERIFIED_EVENT_ALERT` frames in `exp03`/`exp04`/`exp08`/`exp10` without logging TX rows to `messages.csv`; (3) `mac_loss_rate` reflects 2600m broadcast interference overhearing rather than unicast PDR; (4) `FALSE_ROAD_EVENT` (`255` rows) fell 100% into the train split under `GroupShuffleSplit(random_state=42)`; (5) `8,986` exact feature-vector duplicates exist across benign runs sharing the same Erlangen route trace; (6) Dashboard is recorded-run replay via time slider rather than live socket streaming. |
| **VERIFIED** | 12 | Coupled SUMO 1.22.0 + OMNeT++ 6.3.0 / Veins 5.3.1 execution across all 10 experiments; 60/60 loaded & inserted vehicles; real 802.11p packet TX/RX & delays; all 9 message categories (`exp03`, `exp04`, `exp08`, `exp10`); dynamic clustering & `exp09` CH failure recovery; physical SUMO pothole & accident effects; all 6 attack types; 0 vehicle overlap in ML split; SHA-256 hash-chain integrity & tamper detection; 8-page dashboard rendering & privacy redaction; 10/10 `pytest` pass; deterministic run reproduction. |

---

## 1. Simulation Authenticity

- **VERIFIED — Coupled SUMO + OMNeT++ Execution Across All 10 Runs**:
  - Every run `exp01_normal_traffic` through `exp10_trust_ml_benchmark` under `results/runs/` contains coupled OMNeT++ scalar/vector outputs (`*.sca`, `*.vec`, `*.vci`, `omnetpp.log`), SUMO mobility outputs (`fcd.xml`, `summary.xml`, `tripinfo.xml`), and Veins `SIOVCoordinator` logs (`messages.csv`, `mobility_telemetry.csv`, `clusters.csv`, `elections.csv`, `trust_decisions.csv`, `events.csv`, `attacks.csv`).
  - Supporting sources: [simulation/run_sim.sh](simulation/run_sim.sh), [simulation/scenarios/erlangen/omnetpp.ini](simulation/scenarios/erlangen/omnetpp.ini), [simulation/src/SIOVCoordinator.cc](simulation/src/SIOVCoordinator.cc).
- **VERIFIED — 60 Loaded and 60 Inserted Vehicles**:
  - Verified in every `results/runs/*/summary.xml` and `data/processed/*/run_metadata.json`: `loaded = 60`, `inserted = 60`, `peak_running = 60`, `collisions = 0`, `teleports = 0`.
  - Vehicle IDs (`"0"`..`"59"`) are 100% consistent between `fcd.xml` (`mobility->getExternalId()`) and OMNeT++ telemetry (`is_consistent = true` in all 10 `run_metadata.json` files).
- **VERIFIED — Real OMNeT++/Veins Packet Counts & Delays**:
  - Cross-checking OMNeT++ `.sca` (`generatedWSMs`, `SentPackets`, `receivedWSMs`, `TotalLostPackets`) via `parse_omnet_scalars()` ([src/data_collection/pipeline.py](src/data_collection/pipeline.py)) against `messages.csv` shows exact 1:1 correspondence in `exp01`, `exp02`, `exp05`, `exp06`, `exp07`, `exp09` (`mac_gen_wsm == mac_sent == csv_tx`, e.g., `23,820 == 23,820 == 23,820` in `exp01`).
  - **MINOR — RSU Relay TX Gap**: In `exp03`, `exp04`, `exp08`, `exp10`, `mac_gen_wsm` exceeds `csv_tx` by `1` to `2` packets (`23,389 vs 23,388`, `23,708 vs 23,707`, `24,064 vs 24,063`, `23,608 vs 23,606`) because `SIOVRsuApp::onWSM` ([simulation/src/SIOVRsuApp.cc#L15](simulation/src/SIOVRsuApp.cc#L15)) forwards `VERIFIED_EVENT_ALERT` via `sendDelayedDown(fwd)` without logging a coordinator `"TX"` row.
  - **MINOR — PHY/MAC Broadcast Loss Ratio Definition**: `summarize_mac_scalars()` ([src/data_collection/pipeline.py#L158](src/data_collection/pipeline.py#L158)) computes `mac_loss_rate = total_lost / (receivedWSMs + total_lost)`. Because `maxInterfDist = 2600m` in `omnetpp.ini` causes distant nodes to overhear/drop broadcast airframes (`SNIRLostPackets` + `RXTXLostPackets`), this metric measures PHY/MAC broadcast airframe reception loss across the full radio interference neighborhood rather than unicast application PDR.
- **VERIFIED — All 9 SIOV Message Categories Transmitted & Received**:
  - Confirmed in `messages.csv` for `exp03`, `exp04`, `exp08`, and `exp10` (`tx_cats_count = 9`, `rx_cats_count = 9`). In normal/attack runs without verified road events (`exp01`, `exp02`, `exp05`, `exp06`, `exp09`), event categories are `0` as expected; `exp07` has `8` categories (false `EVENT_REPORT`s are rejected rather than disseminated as `VERIFIED_EVENT_ALERT`).
- **MINOR — Default Prior Fills Identified (Not Fabricated Simulation Data)**:
  - In [dashboard/pages_impl.py#L79-L80](dashboard/pages_impl.py#L79-L80) (`_enrich_snapshot_privacy`) and [src/ml/detector.py#L150](src/ml/detector.py#L150), Cluster Heads (which do not evaluate themselves in `memberTrustTable`) and first-tick unclustered nodes receive a default prior fill (`temporal_trust = 0.78`, `trust_category = "Trusted"`, `direct_trust/indirect_trust = 0.78`, `message_consistency = 1.0`, `comm_reliability = 1.0`). These are explicit Python fallback priors for un-evaluated CH/initial states, not simulated CH self-scores.

---

## 2. Dynamic Clustering and Trust

- **VERIFIED — Mobility-Aware Clustering & CH Failure Recovery**:
  - `SIOVVehicleApp::updateClusteringAndElection()` ([simulation/src/SIOVVehicleApp.cc](simulation/src/SIOVVehicleApp.cc)) and `DynamicClusterManager` ([src/clustering/engine.py](src/clustering/engine.py)) update clusters dynamically from 802.11p neighbor reachability, proximity, speed similarity, heading similarity, link duration, capacity (`12`), and hysteresis (`0.15` / `5s`).
  - In `exp09_ch_failure`, vehicle `44` entered `CH_FAILED` for 45 ticks (`t = 75.062s .. 119.062s`), ceasing beacon transmissions and triggering real `CH_TIMEOUT_OR_FAILURE` re-elections (e.g., `t=76.052s..84.069s` in `elections.csv`).
- **VERIFIED — Observed Trust Computation**:
  - `SIOVVehicleApp::evaluateMemberTrustAndSendFeedback()` ([simulation/src/SIOVVehicleApp.cc#L448](simulation/src/SIOVVehicleApp.cc#L448)) computes `DT = 0.4*MC + 0.3*CR + 0.3*BC`, `IT` over trustworthy intra-cluster peers (`T >= 0.60`, safe zero-denominator fallback), `COMBINED = 0.7*DT + 0.3*IT`, and `TEMPORAL_TRUST(t) = 0.8*T(t-1) + 0.2*COMBINED(t)` from actual received `MEMBER_REPORT` kinematics and packet counts.
  - Under `exp06_on_off_attack`, vehicles `6` and `18` exhibit genuine temporal trust degradation (`0.328` / `0.332`) and partial recovery (`0.951` / `1.000`).
- **VERIFIED + MAJOR NUANCE — Trust Privacy Enforcement**:
  - **Packet & Protocol Layer (`VERIFIED`)**: In `SIOVVehicleApp.cc`, `memberTrustTable` is private to each CH instance; `TRUST_FEEDBACK` is addressed individually to `mId` and ignored unless `senderId == currentChId`; `VERIFIED_EVENT_ALERT` explicitly sets `trustFeedbackScore = -1.0` and carries zero trust tables across clusters (`privacy_leaks_detected = 0` in `summarize_messages()`).
  - **Python Data-Access Layer (`VERIFIED`)**: `ClusterTrustManager` ([src/trust/engine.py#L86](src/trust/engine.py#L86)) raises `TrustPrivacyError` on cross-cluster writes and returns `None` / `{}` on unauthorized queries, verified by `test_trust_privacy_and_dashboard_redaction`.
  - **Architectural Nuance (`MAJOR`)**: `SIOVCoordinator` acts as an experiment-wide telemetry recorder writing `trust_decisions.csv` across all clusters to disk, and `dashboard/components/data_loader.py` loads the full `trust.csv` DataFrame in memory before `apply_dashboard_trust_privacy()` ([src/trust/engine.py#L169](src/trust/engine.py#L169)) redacts unauthorized rows (`NaN` / `"Redacted (Private)"`). Thus, while protocol packets and `ClusterTrustManager` enforce strict isolation, the dashboard relies on in-process filtering of an experiment-wide CSV rather than an authenticated per-cluster database service.

---

## 3. Events and Attack Implementation

- **VERIFIED — Physical SUMO Traffic Modification**:
  - **Pothole (`exp03_pothole_event`, edge `4319352#1`, `t=25..185s`)**: Compared to `exp01_normal_traffic` (`mean_speed = 15.506 m/s`, `min_speed = 8.92 m/s`, `0.0% < 6.0 m/s`), `exp03` shows `mean_speed = 4.506 m/s`, `min_speed = 4.37 m/s`, and `98.65%` of FCD records on `4319352#1` below `6.0 m/s` via `traciVehicle->slowDown` / `setMaxSpeed(4.5)`.
  - **Accident (`exp04_accident_event`, edge `30350450#1`, `t=50..110s`)**: Compared to `exp01` (`mean_speed = 18.558 m/s`, `0` stopped records on `30350450#1`), `exp04` records vehicle `9` physically stopped (`speed < 0.2 m/s`) for `55` consecutive seconds, dropping edge mean speed to `9.106 m/s`.
- **VERIFIED — OMNeT++ Packet Transport & Corroboration States**:
  - All `PROVISIONAL`, `VERIFIED`, and `REJECTED` transitions occur via `EVENT_REPORT` -> `evaluatePendingEvents()` ([simulation/src/SIOVVehicleApp.cc#L552](simulation/src/SIOVVehicleApp.cc#L552)) -> `EVENT_VERIFICATION` -> `VERIFIED_EVENT_ALERT`. In `exp08_combined_scenario`, `events.csv` logs `6` `VERIFIED` transitions (real pothole & accident) and `10` `REJECTED` transitions (uncorroborated fake events).
- **VERIFIED + MAJOR FINDING — All 6 Attack Types Injected, With Feature Gap on `FALSE_TRAFFIC_REC`**:
  - Observed totals across `exp05`–`exp08` and `exp10` in `attacks.csv`: `FALSE_SPEED` (`1,035`), `ON_OFF` (`480`), `FALSE_TRAFFIC_REC` (`194`), `FALSE_ACCIDENT` (`45`), `FALSE_POTHOLE` (`44`), `FALSE_ROAD_EVENT` (`32`).
  - In `exp05_false_speed_attack`, malicious ticks separate cleanly (`mean(speed_actual) = 13.388 m/s` vs `mean(speed_reported) = 29.888 m/s`; benign `13.333 == 13.333`).
  - **MAJOR FINDING**: In `SIOVVehicleApp.cc`, `FALSE_TRAFFIC_REC` sends honest speed (`speed_deviation = 0`) while injecting poisoned `recDirectTrust = 0.05`, and CH trust evaluation does not penalize outlier/bad-mouthing recommenders. Consequently, `FALSE_TRAFFIC_REC` remains nearly invisible in the 12 ML features.

---

## 4. Machine Learning Audit

- **Dataset & Class Distribution (`data/processed/ml_dataset.csv`)**:
  - Total rows: **`97,732`** (`94,857` benign [`97.058%`], `2,875` malicious [`2.942%`]).
  - Vehicle-wise `GroupShuffleSplit(test_size=0.30, random_state=42)` ([src/ml/detector.py#L193](src/ml/detector.py#L193)):
    - **Train**: `67,923` rows (`66,013` benign, `1,910` malicious) across `42` unique vehicles.
    - **Test**: `29,809` rows (`28,844` benign, `965` malicious) across `18` unique vehicles.
    - **Vehicle Overlap**: **`0`** (strictly zero).
- **Leakage & Duplicate Audit**:
  - **Target / Ground-Truth Leakage**: **None.** `ML_FEATURE_COLUMNS` strictly excludes `FORBIDDEN_LEAKAGE_COLUMNS` (`is_malicious`, `is_malicious_active`, `attack_type`, `start_time`, `end_time`, `original_value`, `manipulated_value`).
  - **Key Duplication**: **`0`** duplicate `(run_id, timestamp, vehicle_id)` rows.
  - **MINOR — Cross-Run Benign Feature Duplication**: `8,986` exact feature-vector duplicates exist across runs that share the identical `erlangen_60.rou.xml` mobility trace (`exp01`, `exp02`, `exp05`–`exp09`), though vehicle-wise grouping prevents any vehicle's rows from appearing in both train and test.
  - **MINOR — Attack-Type Split Skew**: Because attacks were assigned to specific vehicle IDs, `FALSE_ROAD_EVENT` (`255` malicious rows) fell 100% into the train split (`0` rows in the 18 test vehicles), while `FALSE_SPEED` (`525`), `FALSE_TRAFFIC_REC` (`130`), `FALSE_POTHOLE` (`125`), `FALSE_ACCIDENT` (`125`), and `ON_OFF` (`60`) appear in test.
  - **Temporal Nuance**: Inside the test set, `test_df` contains all timestamps of the 18 test vehicles, which is valid for cross-vehicle generalization (unseen vehicles across full runs).

- **Verified Test Metrics (Computed on `results/ml_test_predictions.csv` & saved `models/*.joblib`)**:

| Method | Accuracy | Precision | Recall | F1-Score | FPR | ROC-AUC | PR-AUC | Latency (s) | Confusion Matrix `[[TN,FP],[FN,TP]]` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Random Forest** | 0.9681 | 0.5049 | 0.8031 | 0.6200 | 0.0263 | **0.9578** | **0.8216** | 13.125 | `[[28084, 760], [190, 775]]` |
| **Logistic Regression** | **0.9910** | **0.9145** | 0.7979 | **0.8522** | 0.0025 | 0.8964 | 0.8067 | **9.286** | `[[28772, 72], [195, 770]]` |
| **Isolation Forest** | 0.9221 | 0.1814 | 0.4000 | 0.2496 | 0.0604 | 0.8342 | 0.1615 | 27.571 | `[[27102, 1742], [579, 386]]` |
| **A. Trust-Only** (`<0.62`) | 0.9769 | **0.9479** | 0.3016 | 0.4575 | **0.0006** | 0.7612 | 0.4298 | 38.429 | `[[28828, 16], [674, 291]]` |
| **B. ML-Only** (no trust cols) | 0.9556 | 0.4071 | **0.8176** | 0.5436 | 0.0398 | 0.9552 | 0.8172 | 13.625 | `[[27695, 1149], [176, 789]]` |
| **C. Combined Trust+ML** | 0.9678 | 0.5016 | 0.8093 | 0.6193 | 0.0269 | **0.9581** | 0.8014 | 13.125 | `[[28068, 776], [184, 781]]` |

- **Why Logistic Regression Outperforms Random Forest at Threshold `0.50` (Despite Lower ROC-AUC)**:
  1. Random Forest actually ranks malicious vs benign better overall (`ROC-AUC = 0.9578` vs `0.8964`, `PR-AUC = 0.8216` vs `0.8067`).
  2. However, `RandomForestClassifier(..., class_weight="balanced")` heavily upweights the `2.81%` malicious minority (~`35:1`) inside depth-10 trees, pushing benign boundary samples above `p = 0.50` (`760` FPs where mean `speed_deviation = 0.0`, `message_consistency = 1.0`, `dynamic_trust = 0.79`).
  3. `LogisticRegression` assigns clean monotonic weights to the dominant linear indicators (`speed_deviation: +1.1825`, `event_report_consistency: -0.5747`, `dynamic_trust: -0.4623`), keeping benign `speed_deviation = 0` records below `0.50` (`72` FPs, `Precision = 0.9145`).
- **Why `C_Combined_Trust_ML` Does Not Outperform Logistic Regression**:
  - In [src/ml/detector.py#L260](src/ml/detector.py#L260), `combined_pred = np.where((trust_pred == 1) | (rf_prob >= 0.50), 1, 0)` applies an uncalibrated logical **OR** with `rf_prob >= 0.50`, inheriting all `760` Random Forest FPs plus `16` Trust-only FPs (`776` total FPs), capping Combined F1 at `0.6193` even though it improves Recall (`0.8093` vs `0.3016` Trust-only) and Detection Latency (`13.125s` vs `38.429s` Trust-only) and attains the highest `ROC-AUC = 0.9581`.

---

## 5. Audit Log and Dashboard

- **VERIFIED — SHA-256 Hash-Chain Integrity & Tamper Detection**:
  - [src/audit/hash_chain.py](src/audit/hash_chain.py) implements a local SHA-256 `prev_hash -> current_hash` ledger (explicitly documented as a tamper-evident hash chain, not a distributed blockchain).
  - All 10 run audit logs (`5,131`–`5,986` records each) verified intact (`results/audit_verification.json`).
  - Empirical tamper test on `exp08_combined_scenario/audit_log.csv`: modifying `trust_decision` at record `10` returned `Original: (True, None)` -> `Tampered: (False, 10, "Hash mismatch (tampering detected) at record 10")`.
- **VERIFIED — All 8 Dashboard Pages & Privacy Redaction**:
  - Verified via `streamlit.testing.v1.AppTest` against real `exp08_combined_scenario` outputs: all 8 pages (`Command Centre`, `Live Vehicle Map`, `Cluster Intelligence`, `Trust Intelligence`, `Road Events & Cybersecurity`, `Communication Analytics`, `ML & Research Results`, `Audit & System Logs`) render with zero exceptions.
  - Page 2 renders actual `erlangen.net.xml` road geometry (`load_erlangen_road_segments()`), cluster-colored markers, `♛` CH markers, `400m` comm rings, intra/inter-cluster links, potholes, accidents, and role-scoped hover tooltips.
  - Switching sidebar role to `Outside Observer` blocks Page 4 (`Access Denied by Cluster Trust Privacy Rule: Outside-cluster viewers cannot view intra-cluster member trust tables.`) and redacts map hover trust fields.
- **MINOR — Replay vs Streaming**: The dashboard replays recorded simulation outputs via the `Simulation Time (s)` slider (`dashboard/app.py`), not live real-time streaming from a running `opp_run` socket.

---

## 6. Final Verdict

- **Research Demonstration**: **READY.** The coupled OMNeT++/Veins/SUMO pipeline, 8-page Dark SOC dashboard, real Erlangen road map, interactive privacy toggle, physical pothole/accident effects, and SHA-256 tamper test provide an authentic, compelling live demonstration.
- **Project Evaluation**: **READY.** Every core architectural, simulation, trust-privacy, event-verification, ML anti-leakage, audit, and automated testing (`10/10 pytest` pass) requirement is genuinely implemented and empirically verified.
- **Research Paper Submission**: **CONDITIONALLY READY (NEEDS TARGETED IMPROVEMENTS FIRST).** Before submitting to a peer-reviewed venue, address the 3 MAJOR findings honestly observed here: (a) calibrate RF probability threshold / fuse Trust with calibrated Logistic Regression or a multi-seed cross-validated ensemble so Combined outperforms individual baselines, (b) add recommender-outlier detection / consistency penalties so `FALSE_TRAFFIC_REC` is detectable, and (c) run multiple random route seeds (`erlangen_60`) per experiment to eliminate cross-run benign feature duplication and ensure all 6 attack types appear in held-out test folds.
