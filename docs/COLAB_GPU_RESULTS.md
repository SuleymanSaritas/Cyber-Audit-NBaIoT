# Colab GPU test results

The GPU extension completed 162 effective evaluations:
two fitting budgets, nine unseen test devices, three seeds and three models.
The final set contains 54 newly executed numerical-revision
runs and 108 unchanged GPU runs retained with their source-profile hashes.
All models are GPU-native cuML classes. There is no CPU estimator fallback.

## Data and GPU architecture

The same 7,062,606 logical records and the original source-row identifiers are preserved.
The public transfer package stores each original exact vector once and retains every row through an index map.
Its size is 736,962,560 bytes. Features are stored as float32 for GPU transport.
Original float64 SHA-256 identities continue to define overlap hygiene.
The unique GPU matrix contains 2,482,676 vectors and occupies 1,142,030,960 bytes.
cuDF reads Parquet on GPU; CuPy performs feature gathering, signed-log, training-only LR scaling,
threshold quantiles and ranking/confusion metrics. cuML performs fitting and prediction.
Host CPU operations are limited to metadata, file writing, verification and six bounded benchmark fits.

LR uses float64 GPU computation and tolerance 1e-4 after an initial float32 line-search warning.
RF/IF use float32 GPU computation. The final LR log has 0 line-search warnings.
This numerical revision was driven by solver diagnostics, not selection of favourable test results.
The original local 81-run CPU protocol and results are unchanged.
The GPU extension reuses the source-only C/depth selected by each original inner search;
it does not claim a newly tuned nested GPU experiment.

## Equal-device results

Seeds are averaged within device before the nine devices receive equal weight.

| Training budget | Model | AP | Attack recall | FPR |
|---|---|---:|---:|---:|
| 25,000 | IF | 0.967532 | 29.560% | 4.883% |
| 25,000 | LR | 0.999950 | 99.814% | 3.086% |
| 25,000 | RF | 0.999992 | 99.969% | 2.494% |
| 100,000 | IF | 0.966180 | 28.986% | 4.436% |
| 100,000 | LR | 0.999925 | 99.890% | 3.919% |
| 100,000 | RF | 0.999993 | 99.975% | 3.759% |

## Measured CPU/GPU workflow comparison

These are bounded measurements on Colab device-1/seed-17 samples.
RF/IF comparisons use matched float32 inputs; LR computation uses float64 in both backends.
CPU uses two threads. Each input/selected setting is matched, but cuML and sklearn estimators differ:
GPU RF uses quantile-based splits, and LR solvers/numerical details are different.
Ratios compare these workflows on this hardware; they do not isolate a pure hardware-only effect.
Fit timings exclude the initial data upload and environment installation.

| Training budget | Model | CPU fit seconds | GPU fit seconds | CPU/GPU time ratio |
|---|---|---:|---:|---:|
| 25,000 | IF | 0.5486 | 0.0306 | 17.91 |
| 25,000 | LR | 0.3542 | 0.0758 | 4.67 |
| 25,000 | RF | 7.2312 | 2.3741 | 3.05 |
| 100,000 | IF | 0.6813 | 0.0391 | 17.45 |
| 100,000 | LR | 1.9557 | 0.1792 | 10.91 |
| 100,000 | RF | 41.2535 | 3.4422 | 11.98 |

Ratios above 1 indicate a faster measured GPU fit; ratios below 1 indicate a faster CPU fit.
No universal speedup is claimed.

## Verification and scope

All 162 saved-prediction metric reconstructions passed within 1e-12.
All original test rows, labels and source references were checked.
Fit/calibration/test device and hash separation, matched LR/RF samples and benign-only IF were checked.
The 81 GPU 25k samples match the original local CPU sample identities.
Observed peak GPU utilisation: 99%.
Observed peak GPU memory: 2899 MiB.
Saved GPU models were checked with matching inference batch size; initial batch-size-dependent
float32 differences motivated the numerical review. Initial Treelite compatibility warnings are
retained in logs; representative model reloads reproduced saved scores at the controlled batch size.
This is single-GPU computation, not a multi-node Spark/Hadoop cluster.
The remaining random-row reference, other robustness experiments and SHAP stability work remain separate.
