# System Architecture — S-IoV Dynamic Trust, ML IDS & Verified Event Dissemination

```
+-----------------------------------------------------------------------------+
|                       COUPLED SIMULATION LAYER (WSL2)                       |
|  SUMO 1.22.0 (Erlangen, 60 vehicles) <=== TraCI ===> OMNeT++ 6.3 / Veins 5.3|
|   - erlangen.net.xml & erlangen_60.rou.xml            - 802.11p MAC/PHY     |
|   - Pothole speed restriction (4319352#1)             - SimpleObstacleShadow|
|   - Accident stoppage & rerouting (30350450#1)        - SIOVVehicleApp      |
|   - Exports: fcd.xml, summary.xml, tripinfo.xml       - SIOVCoordinator CSVs|
+--------------------------------------+--------------------------------------+
                                       |
                                       v (Per-run isolated artifacts)
+-----------------------------------------------------------------------------+
|                     PYTHON RESEARCH & ANALYTICS PIPELINE                    |
|  src/data_collection  -> Parse FCD/Summary/SCA + UTM32->WGS84 projection    |
|  src/clustering       -> Multi-factor mobility clustering & CH scoring      |
|  src/trust            -> DT/IT/Temporal trust + Cluster Privacy Guard       |
|  src/events           -> Unique-reporter corroboration (PROV/VER/REJECT)    |
|  src/ml               -> Vehicle-wise split RF / LR / IsolationForest       |
|  src/audit            -> SHA-256 prev_hash -> current_hash integrity chain  |
+--------------------------------------+--------------------------------------+
                                       |
                                       v
+-----------------------------------------------------------------------------+
|                  8-PAGE DARK SOC STREAMLIT DASHBOARD                        |
|  Command Centre | Live Vehicle Map (MapLibre + Erlangen Edges) | Clusters   |
|  Trust Intelligence (Privacy-Scoped) | Events & Cyber | Comm Analytics      |
|  ML & Research Results | SHA-256 Audit & System Logs                        |
+-----------------------------------------------------------------------------+
```

## Trust Privacy Architecture

- **Intra-Cluster Ownership**: Each `SIOVVehicleApp` instance operating in `CH` mode maintains `memberTrustTable` strictly for vehicles currently registered in `myMembers`.
- **Feedback Scoping**: `TRUST_FEEDBACK` packets set `receiverSumoId = memberId` and carry only that member's score.
- **Inter-Cluster Isolation**: `VERIFIED_EVENT_ALERT` packets broadcast to `ALL_CHS` carry `eventId`, `eventType`, `roadEdge`, coordinates, `severity`, `creationTime`, `expiryTime`, and `evidenceSummary`, with `trustFeedbackScore = -1.0`.
- **Dashboard & API Enforcement**: `apply_dashboard_trust_privacy()` enforces `Cluster Head` (own cluster only), `Cluster Member` (own vehicle only), and `Outside Observer` (all private trust fields redacted).

## Verified ML Anti-Leakage Design

- Features are strictly observable kinematic, communication, and intra-cluster trust indicators (`actual_speed`, `reported_speed`, `speed_deviation`, `message_consistency`, `comm_reliability`, `packet_delivery_ratio`, `direct_trust`, `indirect_trust`, `dynamic_trust`, `message_frequency`, `behaviour_change`, `event_report_consistency`).
- Ground-truth fields (`is_malicious`, `attack_type`, injection intervals) are excluded from `X` and validated via automated assertions.
- Train/test splitting uses `GroupShuffleSplit` grouped by `vehicle_id` (`vehicle_overlap == 0`).
