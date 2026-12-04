"""Generate the experimental report section from verified saved GPU results."""
import json
import pandas as pd
from .common import REPORTS


def build_gpu_writeup():
    folder = REPORTS / "colab_gpu"
    if not (folder / "verification.json").exists():
        return "", ""
    verification = json.loads((folder / "verification.json").read_text())
    if verification.get("status") != "passed" or verification.get("verified_runs") != 162:
        return "", ""
    summary = pd.read_csv(folder / "gpu_summary.csv")
    timings = pd.DataFrame(json.loads((folder / "cpu_gpu_comparison.json").read_text()))
    low = summary[summary.budget == 25000].set_index("model")
    high = summary[summary.budget == 100000].set_index("model")
    changes = []
    for model in ["lr", "rf", "if"]:
        a, b = low.loc[model], high.loc[model]
        changes.append(dict(model=model, ap_25000=a.ap, ap_100000=b.ap,
            delta_ap=b.ap-a.ap, recall_25000=a.recall, recall_100000=b.recall,
            delta_recall_percentage_points=100*(b.recall-a.recall),
            fpr_25000=a.fpr, fpr_100000=b.fpr,
            delta_fpr_percentage_points=100*(b.fpr-a.fpr),
            fp_per_10000_benign_25000=10000*a.fpr,
            fp_per_10000_benign_100000=10000*b.fpr))
    pd.DataFrame(changes).to_csv(folder / "training_budget_changes.csv", index=False)
    quality_rows = "\n".join(
        f"| {int(r.budget):,} | {r.model.upper()} | {r.ap:.6f} | {100*r.recall:.3f}% | {100*r.fpr:.3f}% |"
        for r in summary.sort_values(["budget", "model"]).itertuples())
    timing_rows = "\n".join(
        f"| {r.model.upper()} | {r.cpu_fit_seconds:.4f} | {r.gpu_fit_seconds:.4f} | {r.fit_workflow_speed_ratio:.2f} |"
        for r in timings[timings.budget == 100000].sort_values("model").itertuples())
    a, b = low.loc["rf"], high.loc["rf"]
    delta_recall, delta_fpr = 100*(b.recall-a.recall), 100*(b.fpr-a.fpr)
    findings = f"""## 4.1 Secondary experiment on GPU execution and training budget

After the CPU core experiment, a secondary extension evaluated GPU execution and fitting
budgets of 25,000 and 100,000 rows. The extension profiles were recorded before their respective
GPU runs; this was not an independent preregistration preceding the CPU results.
The experiment retained nine outer test devices, three seeds, separate source calibration,
the original hash exclusions and all test records. LR/RF shared sampled fitting records;
IF remained benign-only. Seeds were averaged within device, followed by equal weighting of
the nine devices. The final set contains 162 GPU evaluation conditions.

The same source-only C/depth choices from the CPU inner searches were reused at both budgets.
This is a fixed-setting budget comparison, not a new budget-specific nested hyperparameter search.
The pipeline used cuDF for Parquet input, CuPy for numerical transformations and metrics,
and direct cuML estimators for GPU fitting and prediction on a Tesla T4.
Transport features used float32. After numerical diagnostics, LR used float64 GPU computation
and tolerance 1e-4; RF/IF remained float32. The final set combines 54 revised LR runs with
108 unchanged RF/IF GPU runs, retaining their source-profile provenance.
All 162 saved-score reconstructions and row/separation checks passed.

### Table 4.1 GPU model quality by fitting budget

| Fitting rows | Model | AP | Attack recall | FPR |
|---|---|---:|---:|---:|
{quality_rows}

For Random Forest, increasing the fitting budget from 25,000 to 100,000 rows changed
AP from {a.ap:.6f} to {b.ap:.6f} and recall from {100*a.recall:.3f}% to {100*b.recall:.3f}%.
The recall increase was only {delta_recall:.4f} percentage points.
FPR increased from {100*a.fpr:.3f}% to {100*b.fpr:.3f}%, a difference of
{delta_fpr:.4f} percentage points. Rescaled to 10,000 benign benchmark records,
these rates correspond to approximately {10000*a.fpr:.1f} and {10000*b.fpr:.1f}
false flags, respectively. This is a rate illustration based on equal-device averages,
not pooled observed counts, independent incidents or alerts per day.

### Table 4.2 Bounded CPU and GPU fitting-time comparison

The following measurements used the 100,000-row device-1/seed-17 fitting samples in
the same Colab environment. The CPU reference used two threads; the GPU was a Tesla T4.
RF/IF used matched float32 inputs and LR used float64 computation in both backends.

| Model | CPU fit seconds | GPU fit seconds | CPU/GPU time ratio |
|---|---:|---:|---:|
{timing_rows}

Each entry is a bounded measured fit, not an average over the complete device/seed experiment
or a repeated timing study with confidence intervals. Data transfer, package installation and
initial environment setup are excluded. cuML and scikit-learn differ in implementation;
in particular, cuML RF uses quantile-based splits and LR solver details differ.
The ratios compare these implementations and hardware configurations, rather than isolating
a hardware-only causal effect or establishing a universal speedup.
Peak sampled GPU utilisation was {verification['gpu_peak_util_percent']}%,
supporting actual accelerator use rather than merely allocation of a GPU runtime.

Evidence: [GPU quality table](../reports/colab_gpu/gpu_summary.csv),
[timing records](../reports/colab_gpu/cpu_gpu_comparison.json),
[derived budget differences](../reports/colab_gpu/training_budget_changes.csv),
[verification](../reports/colab_gpu/verification.json).
"""
    discussion = f"""### GPU extension and the distinction between speed and detection quality

The secondary experiment separates computational efficiency from detection quality.
GPU execution reduced the measured fitting time in the bounded comparisons, while the
Random Forest AP and recall changed only slightly between fitting budgets.
The larger budget was accompanied by higher target-device FPR in this setting.
These observations do not establish that more training data generally worsens performance
or that GPU execution causes false alarms. They show that faster computation and a larger
fitting sample do not by themselves establish better threshold portability.

For an audit-oriented assessment, the small recall change of {delta_recall:.4f} percentage points
must be considered alongside the FPR increase of {delta_fpr:.4f} percentage points.
This supports reporting ranking metrics, fixed-threshold detection and false-positive rates
together. The original CPU H1/H2 results remain separately identifiable.
No significance claim is made from these descriptive differences.
"""
    return findings, discussion
