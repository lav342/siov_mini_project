# Updated Research Methodology (V2 & Multi-Seed Evaluation)

## 1. Recommendation-Integrity Evaluation

To counter `FALSE_TRAFFIC_REC` (honest speed + poisoned `0.05` peer recommendations), Cluster Heads in [SIOVVehicleApp.cc](simulation/src/SIOVVehicleApp.cc) execute a 3-step evaluation each tick:
1. **Direct Trust (`DT`)**: `DT = 0.4*MC + 0.3*CR + 0.3*BC`, keeping direct kinematic/reliability observations distinct from indirect recommendations. When `inconsistentRecCount >= 2` and `recCredibility < 0.70`, `BC` is scaled by `recCredibility`.
2. **Recommendation Deviation & Credibility**: Each intra-cluster recommendation `(k -> j)` is compared against `ref = 0.5*DT(j) + 0.5*median(peer_recs(j))` (or `DT(j)` when `< 3` peer observations exist). Deviations `> 0.30` decay recommender credibility (`0.65*cred + 0.35*(1 - dev)`), while honest recommendations (`<= 0.30`) reinforce credibility (`0.85*cred + 0.15`).
3. **Poisoning-Resistant Indirect Trust (`IT`)**: `IT(CH, j)` excludes recommenders with `T < 0.60` or `recCredibility < 0.55` and rejects uncorroborated single extreme mismatches (`|rec - DT(j)| > 0.35` when `< 2` recommenders agree), weighting remaining inputs by `T(CH, k) * recCredibility(k)`.

## 2. Observable ML Features (`ML_V2_FEATURE_COLUMNS`)

Fourteen observable detection-time features are used ([src/ml/improved_detector.py](src/ml/improved_detector.py)):
- Kinematics & Reporting: `actual_speed`, `reported_speed`, `speed_deviation`
- Wireless & Message Behavior: `packet_delivery_ratio`, `message_frequency`, `behaviour_change`, `event_report_consistency`
- Intra-Cluster Trust & Integrity: `message_consistency`, `comm_reliability`, `direct_trust`, `indirect_trust`, `dynamic_trust`, `rec_credibility`, `rec_deviation`

Ground-truth metadata (`is_malicious`, `attack_type`, injection intervals) is strictly excluded from `X`.

## 3. Calibration & Validation-Only Fusion Criterion

- **Split**: 3-way vehicle-wise `GroupShuffleSplit` (`36` Train / `12` Validation / `12` Test vehicles; `0` overlap across all splits; all 6 attack categories verified present in Test).
- **Calibration**: 3-fold `CalibratedClassifierCV` inside `Train` only (`isotonic` for Random Forest, `sigmoid` for Logistic Regression).
- **Threshold & Weight Tuning**: Grid search on `Validation` vehicles only, maximizing `Validation F1` subject to `Validation FPR <= 0.015`.
- **Selected Fusion (`D_Calibrated_RF_Trust_Fusion`)**: `0.95 * P_RF_cal + 0.05 * (1 - dynamic_trust) >= 0.31` (Validation `F1 = 0.7798`, Held-Out Test `F1 = 0.6797`, `FPR = 0.0053`, `ROC-AUC = 0.8912`).

## 4. Multi-Seed Scope

Generalization was tested across **4 deterministic Erlangen route seeds** (`42`, `101`, `203`, `303`, 60 vehicles each, 200s duration) across 15 new coupled simulations (`exp11`–`exp25`). Multi-seed testing evaluates route-variability robustness within Erlangen, Germany; it does not claim transferability to arbitrary unseen city geometries without further map validation.
