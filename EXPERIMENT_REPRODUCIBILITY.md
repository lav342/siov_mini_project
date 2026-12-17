# Experiment Reproducibility Specification

## 1. Verified Software Versions

- **Operating System (Host / Dashboard / Python ML)**: Windows 11 (`Windows-11-10.0.26300-SP0`)
- **Simulation Subsystem**: WSL2 (`opp_env` distro, Linux 6.6.90 x86_64)
- **OMNeT++**: `6.3.0` (`build: 251110-bb3d6a4731`)
- **Veins**: `5.3.1`
- **INET**: `4.6.0` (loaded via `opp_env` workspace)
- **SUMO**: `1.22.0`
- **Python**: `3.13.7`
- **Key Python Libraries**: `pandas 2.3.3`, `numpy 2.4.2`, `scikit-learn 1.9.1`, `streamlit 1.55.0`, `plotly 6.6.0`, `pyproj 3.8.0`, `joblib 1.6.0`, `matplotlib 3.10.8`, `pytest 9.2.0`

## 2. Configuration Files & Random Seeds

- **SUMO Network & Routes**:
  - [simulation/scenarios/erlangen/erlangen.net.xml](simulation/scenarios/erlangen/erlangen.net.xml)
  - [simulation/scenarios/erlangen/erlangen.poly.xml](simulation/scenarios/erlangen/erlangen.poly.xml)
  - [simulation/scenarios/erlangen/erlangen_60.rou.xml](simulation/scenarios/erlangen/erlangen_60.rou.xml) (generated with `randomTrips.py --seed 42 --begin 0 --end 60 --period 1.0 --min-distance 1200 --fringe-factor 2 --validate`)
- **OMNeT++ & Channel Config**:
  - [simulation/scenarios/erlangen/omnetpp.ini](simulation/scenarios/erlangen/omnetpp.ini)
  - [simulation/scenarios/erlangen/config.xml](simulation/scenarios/erlangen/config.xml)
  - [simulation/scenarios/erlangen/antenna.xml](simulation/scenarios/erlangen/antenna.xml)
- **Experiment Seeds (`omnetpp.ini`)**:
  - `exp01_normal_traffic`: `seed-set = 42`
  - `exp02_dynamic_clustering`: `seed-set = 43`
  - `exp03_pothole_event`: `seed-set = 44`
  - `exp04_accident_event`: `seed-set = 45`
  - `exp05_false_speed_attack`: `seed-set = 46`
  - `exp06_on_off_attack`: `seed-set = 47`
  - `exp07_false_event_attack`: `seed-set = 48`
  - `exp08_combined_scenario`: `seed-set = 49`
  - `exp09_ch_failure`: `seed-set = 50`
  - `exp10_trust_ml_benchmark`: `seed-set = 51`
- **ML Split Seed**: `GroupShuffleSplit(n_splits=1, test_size=0.30, random_state=42)`

## 3. Exact Verification Commands Executed

1. **Automated Test Suite**:
   ```powershell
   python -m pytest tests\test_siov_framework.py -v
   ```
   Observed output: `10 passed in 15.33s`.

2. **Reproducibility Re-Runs (`exp01_normal_traffic` and `exp08_combined_scenario`)**:
   Executed into isolated `results/audit_repro/` via WSL2 `opp_env`:
   ```bash
   wsl -d opp_env bash -c ". ~/.nix-profile/etc/profile.d/nix.sh && ~/.venv/bin/opp_env run --workspace ~/vanet-workspace -c '/c/Users/dalav/siov-research/simulation/run_sim.sh exp01_normal_traffic 9996'"
   wsl -d opp_env bash -c ". ~/.nix-profile/etc/profile.d/nix.sh && ~/.venv/bin/opp_env run --workspace ~/vanet-workspace -c '/c/Users/dalav/siov-research/simulation/run_sim.sh exp08_combined_scenario 9997'"
   ```

3. **Data Export, ML Training, Audit Chain & Plotting**:
   ```powershell
   python src\run_pipeline.py
   ```

4. **Dashboard Launch**:
   ```powershell
   streamlit run dashboard\app.py
   ```

## 4. Reproducibility Comparison Results (`results/runs/` vs `results/audit_repro/`)

| Experiment | Original SUMO (loaded/inserted) | Re-run SUMO (loaded/inserted) | Original `messages.csv` Rows | Re-run `messages.csv` Rows | Original `events.csv` Rows | Re-run `events.csv` Rows |
|---|---:|---:|---:|---:|---:|---:|
| `exp01_normal_traffic` | 60 / 60 | 60 / 60 | 119,474 | 119,474 | 0 | 0 |
| `exp08_combined_scenario` | 60 / 60 | 60 / 60 | 153,281 | 153,281 | 34 | 34 |

Both scenarios reproduced **row-for-row identically** under fixed `seed-set` and SUMO route configurations.
