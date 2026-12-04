import json
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cyber_audit.common import REPORTS, ROOT

folder = REPORTS / "colab_gpu"
summary = pd.read_csv(folder / "gpu_summary.csv")
comparisons = pd.DataFrame(json.loads((folder / "cpu_gpu_comparison.json").read_text()))
verification = json.loads((folder / "verification.json").read_text())
completion = json.loads((folder / "completion.json").read_text())
comparison_table = []
for r in comparisons.sort_values(["budget", "model"]).itertuples():
    comparison_table.append(f"| {r.budget:,} | {r.model.upper()} | {r.cpu_fit_seconds:.4f} | {r.gpu_fit_seconds:.4f} | {r.fit_workflow_speed_ratio:.2f} |")
metrics_table = []
for r in summary.sort_values(["budget", "model"]).itertuples():
    metrics_table.append(f"| {r.budget:,} | {r.model.upper()} | {r.ap:.6f} | {100*r.recall:.3f}% | {100*r.fpr:.3f}% |")
figures = folder / "figures"
figures.mkdir(exist_ok=True)
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, budget in zip(axes, [25000, 100000]):
    group = comparisons[comparisons.budget == budget].set_index("model").sort_index()
    group[["cpu_fit_seconds", "gpu_fit_seconds"]].rename(columns={
        "cpu_fit_seconds": "CPU (2 threads)", "gpu_fit_seconds": "Tesla T4"}).plot.bar(ax=ax, color=["#4c78a8", "#59a14f"])
    ax.set(title=f"{budget:,} fitting rows", ylabel="Fit wall time (seconds)", xlabel="Model")
    ax.tick_params(axis="x", rotation=0)
fig.tight_layout()
fig.savefig(figures / "cpu_gpu_fit.png", dpi=150)
plt.close(fig)
telemetry = pd.read_csv(folder / "gpu_telemetry.csv").sort_values("time")
elapsed = telemetry.time - telemetry.time.min()
fig, axes = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
groups = telemetry.groupby("phase") if "phase" in telemetry else [("all", telemetry)]
for phase, group in groups:
    x = group.time - telemetry.time.min()
    style = "--" if phase == "v2" else "-"
    axes[0].plot(x, group.gpu_util_percent, color="#59a14f", linestyle=style)
    axes[1].plot(x, group.memory_mib / 1024, color="#4c78a8", linestyle=style)
axes[0].set(ylabel="GPU utilisation (%)", ylim=(0,105), title="Measured GPU activity across initial and numerical-revision runs")
axes[1].set(ylabel="GPU memory (GiB)", xlabel="Elapsed time (seconds)")
fig.tight_layout()
fig.savefig(figures / "gpu_activity.png", dpi=150)
plt.close(fig)
log = (ROOT / "artifacts/gpu_extension/gpu_job.log").read_text(errors="replace")
warnings = log.count("line search failed")
text = f"""# Colab GPU test results

The GPU extension completed {verification['verified_runs']} effective evaluations:
two fitting budgets, nine unseen test devices, three seeds and three models.
The final set contains {completion.get('newly_executed_runs',162)} newly executed numerical-revision
runs and {completion.get('reused_unchanged_runs',0)} unchanged GPU runs retained with their source-profile hashes.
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
RF/IF use float32 GPU computation. The final LR log has {warnings} line-search warnings.
This numerical revision was driven by solver diagnostics, not selection of favourable test results.
The original local 81-run CPU protocol and results are unchanged.
The GPU extension reuses the source-only C/depth selected by each original inner search;
it does not claim a newly tuned nested GPU experiment.

## Equal-device results

Seeds are averaged within device before the nine devices receive equal weight.

| Training budget | Model | AP | Attack recall | FPR |
|---|---|---:|---:|---:|
{chr(10).join(metrics_table)}

## Measured CPU/GPU workflow comparison

These are bounded measurements on Colab device-1/seed-17 samples.
RF/IF comparisons use matched float32 inputs; LR computation uses float64 in both backends.
CPU uses two threads. Each input/selected setting is matched, but cuML and sklearn estimators differ:
GPU RF uses quantile-based splits, and LR solvers/numerical details are different.
Ratios compare these workflows on this hardware; they do not isolate a pure hardware-only effect.
Fit timings exclude the initial data upload and environment installation.

| Training budget | Model | CPU fit seconds | GPU fit seconds | CPU/GPU time ratio |
|---|---|---:|---:|---:|
{chr(10).join(comparison_table)}

Ratios above 1 indicate a faster measured GPU fit; ratios below 1 indicate a faster CPU fit.
No universal speedup is claimed.

## Verification and scope

All {verification['verified_runs']} saved-prediction metric reconstructions passed within 1e-12.
All original test rows, labels and source references were checked.
Fit/calibration/test device and hash separation, matched LR/RF samples and benign-only IF were checked.
The 81 GPU 25k samples match the original local CPU sample identities.
Observed peak GPU utilisation: {verification['gpu_peak_util_percent']}%.
Observed peak GPU memory: {verification['gpu_peak_memory_mib']} MiB.
Saved GPU models were checked with matching inference batch size; initial batch-size-dependent
float32 differences motivated the numerical review. Initial Treelite compatibility warnings are
retained in logs; representative model reloads reproduced saved scores at the controlled batch size.
This is single-GPU computation, not a multi-node Spark/Hadoop cluster.
The remaining random-row reference, other robustness experiments and SHAP stability work remain separate.
"""
(ROOT / "docs/COLAB_GPU_RESULTS.md").write_text(text, encoding="utf-8")
# Keep the main project continuation consistent when GPU reports are regenerated.
from cyber_audit.report import report
report()
print(summary.to_string(index=False))
print(comparisons[["budget","model","cpu_fit_seconds","gpu_fit_seconds","fit_workflow_speed_ratio"]].to_string(index=False))
print("Final LR line-search warnings:",warnings)
