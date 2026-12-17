# Enhancing Vehicular Network Reliability Through Dynamic Trust Evaluation

**Cluster-Based Trust-Aware Internet of Vehicles (S-IoV) with ML Intrusion Detection & Verified Road Event Dissemination**

---

## Overview

This project implements a full-stack vehicular cybersecurity and road-event dissemination prototype built on **OMNeT++ 6.3.0**, **Veins 5.3.1**, **INET 4.6.0**, and **SUMO 1.22.0** over the real **Erlangen, Germany** road network, paired with a modular Python analytics, machine-learning, SHA-256 hash-chain audit, and 8-page Cybersecurity Operations Centre (SOC) Streamlit dashboard.

All simulation outputs in `results/runs/` and `data/processed/` are generated directly from coupled OMNeT++/Veins IEEE 802.11p wireless simulations and SUMO traffic runs with **60 loaded & inserted vehicles**. The original Veins environment at `~/vanet-workspace/veins-5.3.1/` remains completely unmodified.

---

## Key Capabilities Implemented

1. **60-Vehicle Erlangen Mobility & Coupled Veins 802.11p Simulation**
   - Validated 60-vehicle Erlangen routes ([erlangen_60.rou.xml](simulation/scenarios/erlangen/erlangen_60.rou.xml)) with `0` collisions and `0` teleports.
   - Custom Veins application library (`libsiov.so`) in [simulation/src/](simulation/src/) extending `DemoBaseApplLayer` and `BaseFrame1609_4`.
2. **Mobility-Aware Dynamic Clustering & CH Election**
   - Multi-factor clustering using proximity, 802.11p reachability/PDR, relative speed, heading similarity, link stability, capacity (`12`), and hysteresis.
   - Normalized CH suitability score: `0.30*NEIGHBOUR + 0.25*LINK_QUALITY + 0.25*MOBILITY_STABILITY + 0.20*TRUST_SCORE` with hysteresis and failure/departure re-election.
3. **Cluster-Restricted Dynamic Trust Management**
   - Direct Trust: `DT = 0.4*MC + 0.3*CR + 0.3*BC`
   - Indirect Trust: trustworthy intra-cluster weighted recommendation with safe zero-denominator fallback.
   - Dynamic Temporal Trust: `T(t) = 0.8*T(t-1) + 0.2*(0.7*DT + 0.3*IT)` bounded in `[0, 1]`.
   - **Trust Privacy Rule**: Cluster Heads maintain trust tables strictly for their own cluster members; `TRUST_FEEDBACK` is member-scoped; inter-cluster `VERIFIED_EVENT_ALERT` frames never carry private trust tables; dashboard queries redact trust scores for outside-cluster viewers.
4. **9-Category IEEE 802.11p Cluster Communication**
   - `MEMBER_REPORT`, `TRUST_FEEDBACK`, `EVENT_REPORT`, `EVENT_VERIFICATION`, `VERIFIED_EVENT_ALERT`, `CLUSTER_HEAD_ANNOUNCEMENT`, `CLUSTER_JOIN_REQUEST`, `CLUSTER_LEAVE_NOTIFICATION`, `CLUSTER_STATUS_UPDATE`.
5. **Physical SUMO + OMNeT++ Pothole & Accident Scenarios**
   - **Pothole** (`4319352#1`): slows entering vehicles in SUMO (`slowDown`/`setMaxSpeed`) and triggers `EVENT_REPORT` (`POTHOLE`) -> CH verification -> inter-cluster dissemination.
   - **Accident** (`30350450#1`): stops involved vehicle (`setSpeed(0)`) for configured duration, induces congestion/halting in SUMO, triggers `EVENT_REPORT` (`ACCIDENT`), verifies via corroboration, and reroutes approaching vehicles (`changeRoute`).
6. **Attack Injection & Leakage-Free ML Intrusion Detection**
   - Attacks: `FALSE_SPEED`, `ON_OFF`, `FALSE_ROAD_EVENT`, `FALSE_ACCIDENT`, `FALSE_POTHOLE`, `FALSE_TRAFFIC_REC`.
   - Models: **Random Forest**, **Logistic Regression**, **Isolation Forest** with strict vehicle-wise `GroupShuffleSplit` (0 vehicle overlap, zero label leakage).
   - Evaluates **A. Trust-Only**, **B. ML-Only**, and **C. Combined Trust + ML**.
7. **Tamper-Evident SHA-256 Audit Log**
   - Hash-chained local audit ledger (`prev_hash` -> `current_hash`) with live integrity verification and tamper detection (explicitly a hash chain, not a distributed blockchain).
8. **8-Page Dark SOC Streamlit Dashboard**
   - Command Centre, Live Vehicle Map (actual Erlangen road geometry, cluster colors, CH crown markers, communication links, hazards, privacy-enforced hover tooltips), Cluster Intelligence, Trust Intelligence, Road Events & Cybersecurity, Communication Analytics, ML & Research Results, and Audit & System Logs.

---

## Project Structure

- [simulation/src/](simulation/src/) — Custom C++ Veins modules (`SIOVMessage.msg`, `SIOVCoordinator`, `SIOVVehicleApp`, `SIOVRsuApp`)
- [simulation/scenarios/erlangen/](simulation/scenarios/erlangen/) — Erlangen network, `erlangen_60.rou.xml`, `SIOVErlangenScenario.ned`, `omnetpp.ini` (`exp01`..`exp10`)
- [simulation/run_sim.sh](simulation/run_sim.sh) — Simulation runner per experiment config
- [src/](src/) — Modular Python packages (`data_collection`, `clustering`, `trust`, `communication`, `events`, `attacks`, `ml`, `audit`, `run_pipeline.py`)
- [dashboard/](dashboard/) — 8-page Dark SOC Streamlit app ([dashboard/app.py](dashboard/app.py))
- [tests/](tests/) — Automated `pytest` validation suite ([tests/test_siov_framework.py](tests/test_siov_framework.py))
- [results/](results/) — Raw simulation runs (`results/runs/`), `experiment_summary.csv`, `ml_metrics.json`, `audit_verification.json`, `plots/`
- [data/processed/](data/processed/) — Clean run-tagged CSV datasets (`vehicles.csv`, `fcd.csv`, `messages.csv`, `clusters.csv`, `elections.csv`, `trust.csv`, `events.csv`, `attacks.csv`, `audit_log.csv`)
- [models/](models/) — Saved `.joblib` ML models

---

## Exact Run Commands

### 1. Compile Custom Veins Library (WSL2 `opp_env`)
```bash
wsl -d opp_env bash -c ". ~/.nix-profile/etc/profile.d/nix.sh && ~/.venv/bin/opp_env run --workspace ~/vanet-workspace -c 'cd /c/Users/dalav/siov-research/simulation/src && opp_makemake -f --deep --make-so -I . -o siov -O out -I/home/opp_env/vanet-workspace/veins-5.3.1/src -L/home/opp_env/vanet-workspace/veins-5.3.1/src -lveins && make -j4 MODE=release'"
```

### 2. Run a Simulation Experiment (e.g., `exp08_combined_scenario`)
```bash
wsl -d opp_env bash -c ". ~/.nix-profile/etc/profile.d/nix.sh && ~/.venv/bin/opp_env run --workspace ~/vanet-workspace -c '/c/Users/dalav/siov-research/simulation/run_sim.sh exp08_combined_scenario 9998'"
```

### 3. Run Data Export, ML Training, Audit Verification & Research Plots
```powershell
python src\run_pipeline.py
```

### 4. Run Automated Tests
```powershell
python -m pytest tests\test_siov_framework.py -v
```

### 5. Launch Interactive SOC Dashboard
```powershell
streamlit run dashboard\app.py
```
