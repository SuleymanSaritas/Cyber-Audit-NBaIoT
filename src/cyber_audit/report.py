from pathlib import Path
import json
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .common import ROOT, CACHE, REPORTS, ARTIFACTS, CONFIG, read_json, save_json, digest, stamp, log
from .models import metrics


def results():
    return [read_json(p) for p in sorted((ARTIFACTS / "core").glob("device_*/seed_*/*/result.json"))]


def report():
    rows = results()
    if not rows:
        raise ValueError("No completed results")
    REPORTS.mkdir(exist_ok=True)
    fields = ["run_id", "device_id", "device_name", "model", "seed", "parameter",
              "n", "benign", "attack", "ap", "roc_auc", "pr_auc", "recall", "precision",
              "f1", "fpr", "fp_per_10000", "tn", "fp", "fn", "tp", "threshold",
              "calibration_fpr", "calibration_rows", "fitting_rows", "fit_seconds", "score_seconds"]
    frame = pd.DataFrame([{k: r.get(k) for k in fields} for r in rows])
    frame["accuracy"] = (frame["tp"] + frame["tn"]) / frame["n"]
    frame["attack_prevalence"] = frame["attack"] / frame["n"]
    frame.to_csv(REPORTS / "core_runs.csv", index=False)
    baseline = frame.groupby(["device_id", "device_name"])[["n", "benign", "attack"]].first().reset_index()
    baseline["no_skill_ap"] = baseline["attack"] / baseline["n"]
    baseline["always_benign_accuracy"] = baseline["benign"] / baseline["n"]
    baseline["always_benign_attack_recall"] = 0.0
    baseline["always_benign_fpr"] = 0.0
    baseline.to_csv(REPORTS / "baseline_reference.csv", index=False)
    measures = ["ap", "roc_auc", "pr_auc", "recall", "precision", "f1", "fpr",
                "fp_per_10000", "calibration_fpr", "fit_seconds", "score_seconds"]
    per_device = frame.groupby(["device_id", "device_name", "model"])[measures].mean().reset_index()
    per_device.to_csv(REPORTS / "core_device_means.csv", index=False)
    summary = per_device.groupby("model")[measures].mean()
    summary.to_csv(REPORTS / "core_summary.csv")
    paired = per_device.pivot(index=["device_id", "device_name"], columns="model", values="ap")
    if {"lr", "rf"} <= set(paired.columns):
        paired["rf_minus_lr_ap"] = paired["rf"] - paired["lr"]
        paired.to_csv(REPORTS / "h1_paired_device_ap.csv")
    subtype_rows = [{"run_id": r["run_id"], "device_id": r["device_id"], "model": r["model"],
                     "seed": r["seed"], "subtype": subtype, "recall": recall}
                    for r in rows for subtype, recall in r["subtype_recall"].items()]
    pd.DataFrame(subtype_rows).to_csv(REPORTS / "subtype_recall.csv", index=False)
    sensitivity = [{"device_id": r["device_id"], "seed": r["seed"], "model": r["model"],
                    "source_target_fpr": float(target), **m}
                   for r in rows for target, m in r["threshold_sensitivity"].items()]
    pd.DataFrame(sensitivity).to_csv(REPORTS / "threshold_sensitivity.csv", index=False)
    scenarios = []
    for row in per_device.to_dict("records"):
        for prevalence in [0.001, 0.01, 0.1]:
            tp = row["recall"] * prevalence
            fp = row["fpr"] * (1 - prevalence)
            scenarios.append(dict(device_id=row["device_id"], model=row["model"],
                hypothetical_attack_prevalence=prevalence,
                precision_if_conditional_rates_unchanged=tp / (tp + fp) if tp + fp else None))
    pd.DataFrame(scenarios).to_csv(REPORTS / "prevalence_scenarios.csv", index=False)
    figures = REPORTS / "figures"
    figures.mkdir(exist_ok=True)
    palette = {"lr": "#4c78a8", "rf": "#59a14f", "if": "#f28e2b"}
    short_names = {
        "Danmini_Doorbell": "1 Danmini", "Ecobee_Thermostat": "2 Ecobee",
        "Ennio_Doorbell": "3 Ennio", "Philips_B120N10_Baby_Monitor": "4 Philips",
        "Provision_PT_737E_Security_Camera": "5 Provision 737E",
        "Provision_PT_838_Security_Camera": "6 Provision 838",
        "Samsung_SNH_1011_N_Webcam": "7 Samsung",
        "SimpleHome_XCS7_1002_WHT_Security_Camera": "8 SimpleHome 1002",
        "SimpleHome_XCS7_1003_WHT_Security_Camera": "9 SimpleHome 1003"}
    for metric, title in [("ap", "Average precision on unseen devices"), ("fpr", "False positive rate on unseen devices"),
                           ("recall", "Attack recall on unseen devices")]:
        wide = per_device.pivot(index="device_name", columns="model", values=metric)
        wide.index = wide.index.map(lambda n: short_names.get(n, n))
        ax = wide.plot.bar(figsize=(12, 5), color=palette)
        ax.set_ylim(0, max(0.03, float(wide.max().max()) * 1.2) if metric == "fpr" else 1.05)
        ax.set_title(title + " (mean of three seeds)")
        ax.set_ylabel(metric.upper())
        if metric == "fpr":
            ax.axhline(0.01, color="black", linestyle="--", label="1% source target")
        handles, labels = ax.get_legend_handles_labels()
        ax.legend(handles, [label.upper() if label in palette else label for label in labels],
                  loc="upper center", ncol=4, fontsize=9)
        ax.set_xlabel("Held-out device")
        ax.tick_params(axis="x", labelrotation=25, labelsize=9)
        for tick in ax.get_xticklabels():
            tick.set_horizontalalignment("right")
        figure = ax.get_figure()
        figure.tight_layout()
        figure.savefig(figures / f"device_{metric}.png", dpi=160)
        plt.close(figure)
    fig, ax = plt.subplots(figsize=(7, 5))
    for model, group in per_device.groupby("model"):
        ax.scatter(group["fpr"], group["recall"], label=model.upper(), s=45, color=palette[model])
    ax.axvline(0.01, color="grey", linestyle="--")
    ax.set(xlabel="False positive rate", ylabel="Attack recall", xlim=(-.02, 1.02), ylim=(-.02, 1.02))
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "recall_fpr.png", dpi=160)
    plt.close(fig)
    cfg = read_json(CONFIG)
    inventory = read_json(CACHE / "complete.json")
    by_id = {d["device_id"]: d for d in inventory["devices"]}
    partition_rows = []
    for did in sorted(frame.device_id.unique()):
        r = next(r for r in rows if r["device_id"] == did and r["model"] == "lr")
        raw_fit = sum(by_id[i]["rows"] for i in r["fitting_devices"])
        eligible_fit = sum(q["eligible"] for q in r["quotas"])
        partition_rows.append(dict(test_device=did, calibration_device=r["calibration_device"],
            raw_fitting_rows=raw_fit, eligible_fitting_rows=eligible_fit,
            excluded_fit_overlap=raw_fit - eligible_fit,
            raw_calibration_benign=by_id[r["calibration_device"]]["benign"],
            eligible_calibration_benign=r["calibration_rows"],
            excluded_calibration_overlap=r["calibration_excluded_overlap"],
            unchanged_test_rows=by_id[int(did)]["rows"]))
    pd.DataFrame(partition_rows).to_csv(REPORTS / "partition_exclusions.csv", index=False)
    h1 = paired["rf_minus_lr_ap"] if "rf_minus_lr_ap" in paired else pd.Series(dtype=float)
    done = len(rows) == 81 and frame.groupby(["device_id", "model"]).size().eq(3).all()
    table = "\n".join(f"| {m.upper()} | {s.ap:.6f} | {s.recall:.6f} | {s.fpr:.6f} | {s.roc_auc:.6f} |"
                      for m, s in summary.iterrows())
    continuation = f"""# Proposal continuation — observed core experiment

Generated: {stamp()}

## Implementation and registered resource decision

The local Kaggle copy supplied by the researcher was accepted as the input dataset.
No independent comparison with the UCI archive was undertaken, following the researcher's instruction.
All {inventory['total_rows']:,} records were processed into analytical tables.
The recorded feature matrix has 115 numeric columns. Device identity, file identity, row ordinal,
attack subtype and labels are metadata and are excluded from predictors.

Across the full local copy, {inventory['unique_vectors']:,} distinct exact feature vectors were found;
{inventory['duplicate_rows']:,} rows repeat a vector already present elsewhere in the data.
The overlap policy changes fitting/calibration eligibility, while retaining all test records.
Per-fold excluded counts are recorded in reports/partition_exclusions.csv.

The main design uses nine outer unseen-device folds. Each fold has seven fitting devices,
one separate source calibration device and one test device. Devices are ordered by their
original names in the local device mapping. The next device in cyclic order calibrates the threshold.
Supervised candidates are selected by mean per-device AP in three inner device-group folds.
Inner validation uses at most 10,000 uniformly sampled eligible records per device;
all eligible benign calibration records and all test records are scored.

Before outer test performance was inspected, the fitting budget was set to {cfg['supervised_budget']:,}
rows for LR/RF and {cfg['if_benign_budget']:,} benign rows for IF to prioritise complete evaluation on the available laptop.
This is a documented reduction from the proposal's 100,000-row ceiling.
Seeds are {cfg['seeds']}. LR and RF use identical sampled rows within each fit.
RF uses 200 trees, minimum leaf size five and inner-selected depth 12 or 24.
LR selects C=0.1 or 1.0. IF uses 200 trees and max_samples=256 on benign-only fitting data.
Signed-log preserves negative covariance values; LR scaling is fitted only on the applicable training data.

Exact feature-vector overlaps are excluded from fitting against calibration/test and from calibration
against test, with test records unchanged. SHA-256 hashes are computed from ordered normalised
float64 vectors. Access to test-feature hashes is disclosed as mechanical overlap hygiene.
Thresholds use the conservative empirical 99th percentile of benign source calibration scores
(higher method) and the strict score > threshold rule. No target quantile or target label is used to tune thresholds.

## Chapter 4: Core findings

Completed evaluations: **{len(rows)}/81**. Full nine-device, three-model, three-seed coverage: **{done}**.
The primary aggregation averages seeds within device, then gives each of the nine devices equal weight.
IF has a benign-only information setting and is distinguished from the supervised models.

| Model | AP | Recall | FPR | ROC-AUC |
|---|---:|---:|---:|---:|
{table}

The nine-device RF-minus-LR AP difference has mean {h1.mean():.6f},
median {h1.median():.6f}, minimum {h1.min():.6f} and maximum {h1.max():.6f}.
The corresponding device table is saved separately. These are descriptive results across nine
transfer environments with overlapping fitting sets, not millions of independent experimental replications.
Random Forest's mean target-device FPR is {summary.loc['rf', 'fpr'] if 'rf' in summary.index else float('nan'):.6f},
to be interpreted alongside recall and the nominal 0.01 source target.

Per-run scores, confusion matrices, achieved calibration FPR, supports, source-row references,
model files, preprocessing and selected parameters are retained. AP is separated from
trapezoidal PR-AUC. Unsupported attack subtypes have missing recall rather than a fabricated zero.
The source calibration target sensitivity at 0.1% and 5% is calculated from the same saved scores.
Hypothetical prevalence scenarios assume unchanged conditional TPR/FPR and are not operational forecasts.

## Chapter 5: Interpretation and remaining work

The tables support a bounded assessment of device transfer and threshold portability in this laboratory benchmark.
A small source FPR is not a guarantee of a small FPR on another device.
AP must be interpreted with the benchmark attack prevalence, while recall and FPR expose different errors.
Negative or inconsistent transfer results are valid findings for an audit prototype.

The data were not collected from an employer or bank. No claim is made about current attacks,
zero-day detection, temporal drift, live traffic latency, banking security or regulatory certification.
Exact duplicate exclusion cannot remove related traffic-window dependence or shared collection artefacts.

This continuation records core results only. The random-row reference, alternative-device calibration,
100,000-row comparison, longest-decay ablation, overlap-retained reference, common-subtype analysis,
SHAP explanation stability and engineering comparisons remain separate follow-up work unless
their own observed output files are present. They are not claimed complete here.
The project deliverables are the continuation of the proposal and a project presentation;
no defence or defence-question package is required.

## Evidence files

- reports/core_runs.csv: per-run metrics and denominators.
- reports/core_device_means.csv and core_summary.csv: equal-device summaries.
- reports/h1_paired_device_ap.csv: paired RF–LR comparison.
- reports/subtype_recall.csv: attack coverage and recall.
- reports/baseline_reference.csv and partition_exclusions.csv: no-skill references and overlap denominators.
- reports/threshold_sensitivity.csv and prevalence_scenarios.csv: scenario calculations.
- artifacts/core/: models, matched fitting samples, inner selection, calibration scores and test predictions.
- config/protocol_v1.json: frozen configuration.
"""
    from .gpu_writeup import build_gpu_writeup
    gpu_findings, gpu_discussion = build_gpu_writeup()
    if gpu_findings:
        continuation = continuation.replace("## Chapter 5: Interpretation and remaining work",
            gpu_findings + "\n## Chapter 5: Interpretation and remaining work\n\n" + gpu_discussion)
        continuation = continuation.replace(
            "This continuation records core results only. The random-row reference, alternative-device calibration,\n"
            "100,000-row comparison, longest-decay ablation, overlap-retained reference, common-subtype analysis,\n"
            "SHAP explanation stability and engineering comparisons remain separate follow-up work unless\n"
            "their own observed output files are present. They are not claimed complete here.",
            "This continuation records the CPU core and the secondary GPU/budget experiment. "
            "The 25,000/100,000-row GPU comparison and bounded CPU/GPU fit measurements are complete. "
            "The random-row reference, alternative-device calibration, longest-decay ablation, "
            "overlap-retained reference, common-subtype analysis, SHAP explanation stability "
            "and full engineering workload comparisons remain separate follow-up work.")
    from .academic_writeup import strengthen_continuation
    continuation = strengthen_continuation(continuation)
    (ROOT / "docs" / "PROPOSAL_CONTINUATION.md").write_text(continuation, encoding="utf-8")
    save_json(REPORTS / "core_completion.json", dict(complete=bool(done), successful_runs=len(rows),
        expected_runs=81, test_rows_scored=int(frame["n"].sum()), config_sha256=digest(CONFIG),
        h1_mean_ap_difference=float(h1.mean()) if len(h1) else None, created_utc=stamp()))
    log(f"Reports generated: {len(rows)}/81 complete")


def verify():
    rows = results()
    cfg = read_json(CONFIG)
    all_checks = []
    for result in rows:
        folder = ARTIFACTS / "core" / f"device_{result['device_id']}" / f"seed_{result['seed']}" / result["model"]
        table = pq.read_table(folder / "predictions.parquet").to_pandas()
        did = result["device_id"]
        for saved, cache in [("source_id", "source"), ("source_row", "row"),
                             ("binary_target", "y"), ("subtype", "subtype")]:
            np.testing.assert_array_equal(table[saved].to_numpy(),
                np.load(CACHE / str(did) / f"{cache}.npy", mmap_mode="r"))
        rebuilt = metrics(table["binary_target"].to_numpy(), table["score"].to_numpy(), result["threshold"])
        for key, value in rebuilt.items():
            if isinstance(value, (int, float)):
                if not np.isclose(value, result[key], rtol=0, atol=cfg["numerical_tolerances"]["metric_reconstruction"]):
                    raise AssertionError((result["run_id"], key, value, result[key]))
        np.testing.assert_array_equal(table["prediction"].to_numpy(), table["score"].to_numpy() > result["threshold"])
        with np.load(folder / "fit_sample.npz") as fit:
            for did in np.unique(fit["device"]):
                ix = fit["index"][fit["device"] == did]
                presence = np.load(CACHE / str(did) / "presence.npy", mmap_mode="r")
                blocked = (1 << (result["device_id"] - 1)) | (1 << (result["calibration_device"] - 1))
                assert not np.any(presence[ix] & blocked)
                assert len(np.unique(ix)) == len(ix)
            assert len(fit["index"]) <= cfg["supervised_budget"]
            if result["model"] == "if":
                assert np.all(fit["y"] == 0)
            else:
                other = folder.parent / ("rf" if result["model"] == "lr" else "lr") / "fit_sample.npz"
                with np.load(other) as matched:
                    np.testing.assert_array_equal(fit["device"], matched["device"])
                    np.testing.assert_array_equal(fit["index"], matched["index"])
        assert digest(folder / "model.joblib") == result["model_sha256"]
        assert result["config_sha256"] == digest(CONFIG)
        calibration = np.load(folder / "calibration.npz")
        presence = np.load(CACHE / str(result["calibration_device"]) / "presence.npy", mmap_mode="r")
        assert not np.any(presence[calibration["index"]] & (1 << (did - 1)))
        all_checks.append(result["run_id"])
    # Every inner fitting sample is disjoint from its validation device groups,
    # not merely from the outer calibration/test pair.
    inner_count = 0
    for selection in (ARTIFACTS / "core").glob("device_*/seed_*/inner_selection.json"):
        test = int(selection.parent.parent.name.split("_")[-1])
        ids = cfg["device_order"]
        cal = ids[(ids.index(test) + 1) % 9]
        fit_ids = [i for i in ids if i not in (test, cal)]
        for fold in range(3):
            validation_devices = fit_ids[fold::3]
            blocked = sum(1 << (i - 1) for i in [test, cal] + validation_devices)
            with np.load(selection.parent / f"inner_{fold}_sample.npz") as sample:
                assert not set(sample["device"]) & set(validation_devices + [test, cal])
                for source_device in np.unique(sample["device"]):
                    ix = sample["index"][sample["device"] == source_device]
                    presence = np.load(CACHE / str(source_device) / "presence.npy", mmap_mode="r")
                    assert not np.any(presence[ix] & blocked)
            inner_count += 1
    save_json(REPORTS / "verification.json", dict(verified_runs=len(all_checks), expected_runs=81,
        status="passed" if len(all_checks) == 81 else "partial",
        verified_inner_folds=inner_count,
        checks=["saved-score metric reconstruction", "strict threshold predictions",
                "outer device/hash separation", "matched supervised samples", "benign-only IF",
                "unique sample indices", "sample budgets", "model/config integrity",
                "full test row/label preservation", "calibration/test hash separation",
                "inner fitting/validation device and hash separation"],
        created_utc=stamp()))
    log(f"Verified saved predictions and fitting boundaries: {len(all_checks)} runs")
