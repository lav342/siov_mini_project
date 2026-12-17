# Final S-IoV Research Improvement & Validation Report

**Date**: 2026-12-08  
**Scope**: Continuation & publication-rigor improvements (`exp11`–`exp25`) preserving original `exp01`–`exp10` outputs completely untouched.

---

## 1. Summary of Implemented Improvements

1. **Recommendation-Integrity Evaluation (`FALSE_TRAFFIC_REC` Defense)**:
   - Implemented in C++ ([SIOVVehicleApp.cc](simulation/src/SIOVVehicleApp.cc), [SIOVCoordinator.cc](simulation/src/SIOVCoordinator.cc)) and mirrored in Python (`RecommendationIntegrityEvaluator`, [src/trust/engine.py](src/trust/engine.py)).
   - All cluster members routinely attach peer kinematic observations (`recTargetId`, `recDirectTrust`) on `MEMBER_REPORT` frames; Cluster Heads evaluate each recommendation against their own `directTrust(j)` and peer median (`>= 3` recommendations), track `recCredibility` and `recDeviation`, exclude uncorroborated single extreme mismatches (`> 0.35`) from indirect trust `IT`, and penalize persistent extreme inconsistency (`inconsistentRecCount >= 2` and `recCredibility < 0.70`) in `BC`.
   - **Observed Simulation Proof (`exp14_v2_false_traffic_rec`)**: Benign vehicles maintained `rec_deviation = 0.015` (mean trust `0.942`, min `0.740`), whereas `FALSE_TRAFFIC_REC` attackers averaged `rec_deviation = 0.731` (max `0.950`, trust down to `0.636`).
   - **Held-Out Detection Impact**: `FALSE_TRAFFIC_REC` recall on unseen held-out test vehicles improved from **`0.0%` (`0/130`, Logistic Regression)** / **`8.5%` (`11/130`, Random Forest)** in `exp01`–`exp10` to **`53.46%` (`224/419`, `E_Calibrated_LR_Trust_Fusion`)** and **`50.36%` (`211/419`, `D_Calibrated_RF_Trust_Fusion`)**.

2. **Calibrated Trust + ML Fusion (Validation-Only Tuning)**:
   - Implemented in [src/ml/improved_detector.py](src/ml/improved_detector.py) using a strict **3-way vehicle-wise split** (`Train`: 36 vehicles / `87,119` rows; `Validation`: 12 vehicles / `30,420` rows; `Test`: 12 vehicles / `28,161` rows; **`0` vehicle overlap** across all three sets).
   - Probabilities are calibrated via 3-fold CV strictly inside `Train` (`isotonic` for Random Forest, `sigmoid` for Logistic Regression), and fusion weights + thresholds are tuned strictly on `Validation` using a documented criterion (**maximize Validation F1 subject to Validation FPR <= 0.015**).

| Method | Precision | Recall | F1-Score | F1 95% CI | FPR | ROC-AUC | PR-AUC | Latency (s) | CM `[[TN,FP],[FN,TP]]` |
|---|---:|---:|---:|---|---:|---:|---:|---:|---|
| **A. Trust-Only** (`tau=0.23`) | 0.6656 | 0.1955 | 0.3022 | `[0.1576, 0.4309]` | 0.0039 | 0.6867 | 0.2060 | 34.750 | `[[26987,105],[860,209]]` |
| **B. LR ML-Only** (no trust cols) | 0.9072 | 0.4481 | 0.5999 | `[0.2965, 0.8009]` | 0.0018 | 0.8524 | 0.6402 | 19.000 | `[[27043,49],[590,479]]` |
| **B2. LR Full Features** | 0.8538 | 0.4808 | 0.6152 | `[0.3430, 0.7974]` | 0.0032 | 0.8873 | 0.6361 | 20.375 | `[[27004,88],[555,514]]` |
| **C. Random Forest Base** | **0.9653** | 0.4949 | 0.6543 | `[0.4294, 0.8236]` | **0.0007** | 0.8759 | 0.6600 | 19.625 | `[[27073,19],[540,529]]` |
| **Original OR Fusion** (`Trust<0.62 \| BalRF>=0.5`) | 0.5973 | 0.5716 | 0.5841 | `[0.4088, 0.7310]` | 0.0152 | 0.8568 | 0.5443 | 19.222 | `[[26680,412],[458,611]]` |
| **D. Calibrated RF + Trust** (`0.95*P_RF + 0.05*(1-T) >= 0.31`) | 0.8136 | 0.5837 | **0.6797** | `[0.4959, 0.8102]` | 0.0053 | 0.8912 | 0.6499 | 18.000 | `[[26949,143],[445,624]]` |
| **E. Calibrated LR + Trust** (`0.85*P_LR + 0.15*(1-T) >= 0.09`) | 0.5965 | **0.6445** | 0.6196 | `[0.4527, 0.7742]` | 0.0172 | 0.8900 | 0.6245 | **17.875** | `[[26626,466],[380,689]]` |
| **F. Validation-Tuned Fusion** (`0.70*P_RF + 0.15*P_LR + 0.15*(1-T) >= 0.31`) | 0.8202 | 0.5762 | 0.6769 | `[0.4907, 0.8094]` | 0.0050 | **0.8953** | **0.6749** | 18.000 | `[[26957,135],[453,616]]` |

- **Key Trade-off Finding**: Calibrated RF + Trust (`D`) achieves the highest held-out F1 (`0.6797`), cutting false positives by **65.3%** compared to `Original_OR_Fusion` (`143` vs `412` FPs) while increasing recall (`0.5837` vs `0.5716`) and reducing detection latency (`18.0s` vs `19.22s`). Validation-Tuned Fusion (`F`) achieves the best ranking metrics (`ROC-AUC = 0.8953`, `PR-AUC = 0.6749`, `FPR = 0.0050`).

3. **Multi-Seed Generalization (`exp11`–`exp25`)**:
   - Executed 15 new coupled OMNeT++/Veins + SUMO experiments across **4 independent Erlangen route seeds** (`42`, `101`, `203`, `303`), verifying `60/60` loaded & inserted vehicles and valid SHA-256 audit chains across all 15 runs (`results/v2_experiment_summary.csv`).
   - All 6 attack types (`FALSE_ACCIDENT`, `FALSE_POTHOLE`, `FALSE_ROAD_EVENT`, `FALSE_SPEED`, `FALSE_TRAFFIC_REC`, `ON_OFF`) are present in the held-out test split (`ATTACK_WISE_DETECTION.csv`).
   - Seed `101` exhibited `1` SUMO collision/teleport (`exp17`–`exp19`) and had `0` malicious vehicles in its 12-vehicle random test partition; seeds `42`, `203`, and `303` had `0` collisions/teleports and held-out test F1 for `D_Calibrated_RF_Trust_Fusion` of `0.7208` (seed `42`), `0.7119` (seed `203`), and `0.4471` (seed `303`).

4. **Remaining Honest Limitations**:
   - `FALSE_POTHOLE` recall on held-out test vehicles (`130` samples) remained `0.0%` because fake pothole reports without sufficient rejected CH logs looked identical to benign traffic in the 14-feature vector.
   - `seed=101` experienced 1 SUMO micro-collision at `0.1s` step length (`exp17`–`exp19`).
   - Multi-seed generalization covers 4 route seeds on the **Erlangen** network; cross-city transfer (e.g., Luxembourg/Manhattan maps) was not tested.
