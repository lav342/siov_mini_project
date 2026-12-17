# Updated Experiment Reproducibility (`exp11`–`exp25`)

## 1. Preserved Original Baseline
- `exp01_normal_traffic` through `exp10_trust_ml_benchmark` (`results/runs/exp01..exp10/` and `data/processed/exp01..exp10/`) and `results/ml_metrics.json` were preserved untouched.

## 2. Route Configurations & Seeds

| Route File | SUMO Seed | Vehicles | Scope | Experiments |
|---|---:|---:|---|---|
| [erlangen_60.rou.xml](simulation/scenarios/erlangen/erlangen_60.rou.xml) | 42 | 60 | Erlangen baseline & V2 suite | `exp01`–`exp10`, `exp11`–`exp16` |
| [erlangen_60_s101.rou.xml](simulation/scenarios/erlangen/erlangen_60_s101.rou.xml) | 101 | 60 | Multi-seed generalization (note: 1 collision/teleport at 0.1s) | `exp17`–`exp19` |
| [erlangen_60_s203.rou.xml](simulation/scenarios/erlangen/erlangen_60_s203.rou.xml) | 203 | 60 | Multi-seed generalization (`0` collisions/teleports) | `exp20`–`exp22` |
| [erlangen_60_s303.rou.xml](simulation/scenarios/erlangen/erlangen_60_s303.rou.xml) | 303 | 60 | Multi-seed generalization (`0` collisions/teleports) | `exp23`–`exp25` |

## 3. Exact Execution Commands

### Compile Updated C++ Library (`libsiov.so`)
```bash
wsl -d opp_env bash -c ". ~/.nix-profile/etc/profile.d/nix.sh && ~/.venv/bin/opp_env run --workspace ~/vanet-workspace -c 'cd /c/Users/dalav/siov-research/simulation/src && make -j4 MODE=release'"
```

### Execute Any V2 / Multi-Seed Experiment
```bash
wsl -d opp_env bash -c ". ~/.nix-profile/etc/profile.d/nix.sh && ~/.venv/bin/opp_env run --workspace ~/vanet-workspace -c '/c/Users/dalav/siov-research/simulation/run_sim.sh exp14_v2_false_traffic_rec 9994 erlangen_60.rou.xml'"
wsl -d opp_env bash -c ". ~/.nix-profile/etc/profile.d/nix.sh && ~/.venv/bin/opp_env run --workspace ~/vanet-workspace -c '/c/Users/dalav/siov-research/simulation/run_sim.sh exp21_s203_combined 9991 erlangen_60_s203.rou.xml'"
```

### Run Improved Export, Calibration Benchmark, Audit Verification & Plots
```powershell
python src\run_improved_pipeline.py
```

### Run Automated Verification Suite
```powershell
python -m pytest tests\test_siov_framework.py -v
```

## 4. Generated Outputs & Plots
- [IMPROVED_ML_COMPARISON.csv](IMPROVED_ML_COMPARISON.csv) / [results/IMPROVED_ML_COMPARISON.csv](results/IMPROVED_ML_COMPARISON.csv)
- [MULTI_SEED_RESULTS.csv](MULTI_SEED_RESULTS.csv) / [results/MULTI_SEED_RESULTS.csv](results/MULTI_SEED_RESULTS.csv)
- [ATTACK_WISE_DETECTION.csv](ATTACK_WISE_DETECTION.csv) / [results/ATTACK_WISE_DETECTION.csv](results/ATTACK_WISE_DETECTION.csv)
- [results/v2_experiment_summary.csv](results/v2_experiment_summary.csv)
- [results/improved_ml_comparison.json](results/improved_ml_comparison.json)
- Plots: [improved_ml_comparison.png](results/plots/improved_ml_comparison.png), [improved_confusion_matrices.png](results/plots/improved_confusion_matrices.png), [attack_wise_detection.png](results/plots/attack_wise_detection.png), [multi_seed_stability.png](results/plots/multi_seed_stability.png)
