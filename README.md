# Enhancing Vehicular Network Reliability Through Dynamic Trust Evaluation

**Cluster-Based Trust-Aware Internet of Vehicles (S-IoV) with ML Intrusion Detection and Verified Road Event Dissemination**

---

## Overview

This project implements a vehicular cybersecurity and road-event dissemination prototype using **OMNeT++ 6.3.0**, **Veins 5.3.1**, **INET 4.6.0**, and **SUMO 1.22.0** over the real **Erlangen, Germany** road network. It integrates Python-based analytics, machine-learning-based intrusion detection, SHA-256 hash-chain auditing, and an 8-page Streamlit Security Operations Centre (SOC) dashboard.

The simulation uses coupled OMNeT++/Veins IEEE 802.11p wireless communication and SUMO traffic mobility with **60 vehicles**. The original Veins environment at `~/vanet-workspace/veins-5.3.1/` remains unmodified.

---

## Key Capabilities

1. **60-Vehicle Erlangen Mobility and IEEE 802.11p Simulation**
   - Validated 60-vehicle Erlangen routes with zero collisions and zero teleports.
   - Custom Veins application library (`libsiov.so`) extending `DemoBaseApplLayer` and `BaseFrame1609_4`.

2. **Mobility-Aware Dynamic Clustering and Cluster-Head Election**
   - Multi-factor clustering based on proximity, packet delivery ratio, relative speed, heading similarity, link stability, capacity (12), and hysteresis.
   - Cluster-head suitability score:

   `0.30 × NEIGHBOUR + 0.25 × LINK_QUALITY + 0.25 × MOBILITY_STABILITY + 0.20 × TRUST_SCORE`

3. **Cluster-Restricted Dynamic Trust Management**
   - Direct Trust: `DT = 0.4 × MC + 0.3 × CR + 0.3 × BC`
   - Indirect Trust: Weighted recommendations from trustworthy members within the same cluster.
   - Dynamic Temporal Trust: `T(t) = 0.8 × T(t-1) + 0.2 × (0.7 × DT + 0.3 × IT)`
   - Trust scores are maintained within individual clusters. Private trust tables are not shared through inter-cluster event alerts.

4. **Nine-Category IEEE 802.11p Cluster Communication**

   `MEMBER_REPORT`, `TRUST_FEEDBACK`, `EVENT_REPORT`, `EVENT_VERIFICATION`, `VERIFIED_EVENT_ALERT`, `CLUSTER_HEAD_ANNOUNCEMENT`, `CLUSTER_JOIN_REQUEST`, `CLUSTER_LEAVE_NOTIFICATION`, and `CLUSTER_STATUS_UPDATE`.

5. **SUMO-Based Pothole and Accident Scenarios**
   - **Pothole (`4319352#1`):** Slows approaching vehicles and triggers event reporting, cluster-head verification, and inter-cluster dissemination.
   - **Accident (`30350450#1`):** Stops the involved vehicle, induces congestion, triggers event verification, and reroutes approaching vehicles.

6. **Attack Injection and Machine-Learning-Based Intrusion Detection**
   - Attacks: `FALSE_SPEED`, `ON_OFF`, `FALSE_ROAD_EVENT`, `FALSE_ACCIDENT`, `FALSE_POTHOLE`, and `FALSE_TRAFFIC_REC`.
   - Models: Random Forest, Logistic Regression, and Isolation Forest.
   - Vehicle-wise data splitting prevents vehicle overlap and label leakage.
   - Evaluates Trust-Only, ML-Only, and Combined Trust + ML approaches.

7. **Tamper-Evident SHA-256 Audit Logging**
   - Implements a local hash-chained audit ledger using `prev_hash` and `current_hash`.
   - Supports integrity verification and tamper detection.
   - This is a local hash chain, not a distributed blockchain.

8. **Eight-Page Streamlit SOC Dashboard**
   - Command Centre
   - Live Vehicle Map
   - Cluster Intelligence
   - Trust Intelligence
   - Road Events and Cybersecurity
   - Communication Analytics
   - ML and Research Results
   - Audit and System Logs

---

## Project Structure

```text
siov-research/
├── simulation/
│   ├── src/                  # Custom C++ Veins modules
│   ├── scenarios/
│   │   └── erlangen/         # Erlangen network and simulation configuration
│   └── run_sim.sh            # Simulation runner
├── src/
│   ├── data_collection/
│   ├── clustering/
│   ├── trust/
│   ├── communication/
│   ├── events/
│   ├── attacks/
│   ├── ml/
│   ├── audit/
│   └── run_pipeline.py
├── dashboard/                # Streamlit SOC dashboard
│   └── app.py
├── tests/                    # Automated tests
├── results/
│   ├── runs/
│   ├── plots/
│   ├── experiment_summary.csv
│   ├── ml_metrics.json
│   └── audit_verification.json
├── data/
│   └── processed/            # Processed simulation datasets
└── models/                   # Saved ML models
```

---

## Installation and Execution

### 1. Compile the Custom Veins Library (WSL2)

Run from Windows PowerShell:

```powershell
wsl -d opp_env bash -c '. ~/.nix-profile/etc/profile.d/nix.sh && ~/.venv/bin/opp_env run --workspace ~/vanet-workspace -c "cd /mnt/c/Users/dalav/siov-research/simulation/src && opp_makemake -f --deep --make-so -I . -o siov -O out -I/home/opp_env/vanet-workspace/veins-5.3.1/src -L/home/opp_env/vanet-workspace/veins-5.3.1/src -lveins && make -j4 MODE=release"'
```

### 2. Run a Simulation Experiment

Example: `exp08_combined_scenario`

```powershell
wsl -d opp_env bash -c '. ~/.nix-profile/etc/profile.d/nix.sh && ~/.venv/bin/opp_env run --workspace ~/vanet-workspace -c "/mnt/c/Users/dalav/siov-research/simulation/run_sim.sh exp08_combined_scenario 9998"'
```

### 3. Run Data Processing, ML Training, Audit Verification, and Research Plots

```powershell
python src\run_pipeline.py
```

### 4. Run Automated Tests

```powershell
python -m pytest tests\test_siov_framework.py -v
```

### 5. Launch the Streamlit SOC Dashboard

```powershell
python -m streamlit run dashboard\app.py
```

---

## Technologies Used

- **Simulation:** SUMO 1.22.0, OMNeT++ 6.3.0, Veins 5.3.1, INET 4.6.0
- **Communication:** IEEE 802.11p
- **Programming:** C++, Python
- **Machine Learning:** Scikit-learn
- **Dashboard:** Streamlit
- **Audit Integrity:** SHA-256 Hash Chaining
- **Mobility Network:** Erlangen, Germany
