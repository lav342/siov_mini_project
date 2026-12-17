# Known Limitations & Honest Gaps

1. **Recorded-Run Replay vs Live Socket Streaming (`MINOR`)**:
   - The Streamlit SOC dashboard ([dashboard/app.py](dashboard/app.py)) replays completed, persisted simulation runs (`data/processed/<run_id>/`) using a `Simulation Time (s)` slider. It does not stream live frames from an active `opp_run` process over a network socket.

2. **Dashboard Trust Privacy Architecture (`MAJOR` Nuance)**:
   - While `SIOVVehicleApp.cc` and `ClusterTrustManager` ([src/trust/engine.py](src/trust/engine.py)) strictly isolate trust tables per cluster, `SIOVCoordinator` acts as an experiment-wide telemetry recorder emitting a unified `trust_decisions.csv` on disk, and `load_run_bundle()` ([dashboard/components/data_loader.py](dashboard/components/data_loader.py)) loads `trust.csv` in-process before `apply_dashboard_trust_privacy()` redacts unauthorized records. Production deployment would require an authenticated per-cluster data store/API instead of client-side DataFrame filtering.

3. **`FALSE_TRAFFIC_REC` Detection Blind Spot (`MAJOR`)**:
   - In `SIOVVehicleApp.cc`, `FALSE_TRAFFIC_REC` attackers transmit honest speeds (`speed_deviation = 0`) while injecting poisoned indirect trust recommendations (`recDirectTrust = 0.05`). Because CHs do not yet score/penalize recommendation disagreement against peer consensus, neither `Random Forest` (`119/130` FN) nor `Logistic Regression` (`130/130` FN) reliably detects `FALSE_TRAFFIC_REC` in the current 12-feature vector.

4. **Combined Trust+ML Fusion Calibration (`MAJOR`)**:
   - `C_Combined_Trust_ML` ([src/ml/detector.py#L260](src/ml/detector.py#L260)) uses `(trust_pred == 1) | (rf_prob >= 0.50)`. Because `RandomForestClassifier(..., class_weight="balanced")` generates `760` false positives at threshold `0.50`, Combined detection (`F1 = 0.6193`, `FPR = 0.0269`) underperforms `Logistic Regression` (`F1 = 0.8522`, `FPR = 0.0025`), even though Combined achieves the highest `ROC-AUC = 0.9581`.

5. **Single Mobility Route File Across Scenarios & Attack Split Skew (`MINOR`)**:
   - All 10 experiments use [erlangen_60.rou.xml](simulation/scenarios/erlangen/erlangen_60.rou.xml) (`seed=42`). Unperturbed benign vehicles follow identical trajectories across runs (`8,986` identical benign feature rows across `ml_dataset.csv`), though `GroupShuffleSplit(groups=vehicle_id)` guarantees zero vehicle overlap between train and test. Additionally, `FALSE_ROAD_EVENT` (`255` rows) fell entirely into the training vehicles under `random_state=42` (`0` test samples).

6. **Default Prior Fills for Un-Evaluated Cluster Heads (`MINOR`)**:
   - Cluster Heads do not evaluate themselves in `memberTrustTable`. Consequently, `build_ml_feature_dataset()` ([src/ml/detector.py#L150](src/ml/detector.py#L150)) and `_enrich_snapshot_privacy()` ([dashboard/pages_impl.py#L79-L80](dashboard/pages_impl.py#L79-L80)) fill missing CH/first-tick trust entries with a fixed prior (`0.78` / `"Trusted"`).

7. **RSU Relay TX Logging & MAC Broadcast Loss Ratio (`MINOR`)**:
   - `SIOVRsuApp::onWSM()` ([simulation/src/SIOVRsuApp.cc#L15](simulation/src/SIOVRsuApp.cc#L15)) forwards `1`–`2` `VERIFIED_EVENT_ALERT` frames in `exp03`/`exp04`/`exp08`/`exp10` without calling `coordinator->logMessage(..., "TX")`.
   - `summarize_mac_scalars()` ([src/data_collection/pipeline.py#L158](src/data_collection/pipeline.py#L158)) reports PHY/MAC broadcast airframe loss (`total_lost / (receivedWSMs + total_lost)`) across the `2600m` interference range rather than unicast application PDR.

8. **Physical Road Damage Scope (`MINOR`)**:
   - Potholes physically alter SUMO vehicle speeds (`slowDown` / `setMaxSpeed(4.5)`) and trigger `POTHOLE` reports, without modeling tyre, suspension, or mechanical vehicle damage.
