# Trust Privacy Validation Report

## 1. Architecture Change: Pre-Retrieval Authorization

In the prior architecture, `dashboard/components/data_loader.py` loaded the entire `trust.csv` into memory inside `load_run_bundle()` before `apply_dashboard_trust_privacy()` masked unauthorized rows in `pages_impl.py`.

Now, [src/trust/engine.py](src/trust/engine.py) introduces `TrustAccessContext` and `TrustDataAccessService`, and [dashboard/components/data_loader.py](dashboard/components/data_loader.py) enforces authorization **before** trust data leaves the data-access boundary:

- **`load_run_bundle(run_id)`**: Does **not** load or return `trust.csv` (`"trust" not in bundle` verified by `test_dashboard_data_loading`).
- **`TrustDataAccessService.query_authorized_trust(run_id, ctx)`**: Applies `_authorization_mask(df, ctx)` inside the backend query and returns **only** authorized rows (`df.loc[mask]`). Unauthorized rows are absent from the returned DataFrame.
- **`TrustDataAccessService.query_authorized_vehicle_trust_map(run_id, sim_time, ctx)`**: Returns latest trust up to `sim_time` strictly for authorized vehicles.
- **`TrustDataAccessService.query_authorized_aggregate_metrics(run_id, ctx)`**: Exposes only non-identifying cluster/system aggregate metrics (`mean_temporal_trust`, `min_temporal_trust`, `category_counts`, `record_count`) without individual vehicle IDs or scores.

## 2. Role & Scope Matrix Verified

| Role (`TrustAccessContext.viewer_role`) | Returned `query_authorized_trust` Scope | Inter-Cluster `VERIFIED_EVENT_ALERT` | Automated Test Evidence |
|---|---|---|---|
| **Cluster Head** | Own cluster members only (`cluster_id == viewer_cluster_id`) | Zero private trust scores (`trustFeedbackScore = -1.0`) | `test_pre_retrieval_trust_privacy_enforcement` |
| **Cluster Member** | Own vehicle record only (`cluster_id == viewer_cluster_id` & `vehicle_id == viewer_vehicle_id`) | Zero private trust scores | `test_pre_retrieval_trust_privacy_enforcement` |
| **Outside Observer** | **`0` rows** (physically absent from returned DataFrame); aggregate summary only | Zero private trust scores | `test_pre_retrieval_trust_privacy_enforcement`, `AppTest` Page 4 |

## 3. Remaining Caveat

`SIOVCoordinator` ([simulation/src/SIOVCoordinator.cc](simulation/src/SIOVCoordinator.cc)) continues to write a simulation-observer `trust_decisions.csv` per run on disk for offline research benchmarking and ML feature construction (`detector.py` / `improved_detector.py`). Within C++ (`SIOVVehicleApp.cc`), Python (`ClusterTrustManager`, `TrustDataAccessService`), and the Streamlit dashboard (`data_loader.py`, `pages_impl.py`), cross-cluster private trust leakage is strictly blocked.
