# Proposal continuation — observed core experiment

Generated: 2026-10-28T16:51:05.576746+00:00

## Implementation and registered resource decision

The local Kaggle copy supplied by the researcher was accepted as the input dataset.
No independent comparison with the UCI archive was undertaken, following the researcher's instruction.
All 7,062,606 records were processed into analytical tables.
The recorded feature matrix has 115 numeric columns. Device identity, file identity, row ordinal,
attack subtype and labels are metadata and are excluded from predictors.

Across the full local copy, 2,482,676 distinct exact feature vectors were found;
4,579,930 rows repeat a vector already present elsewhere in the data.
The overlap policy changes fitting/calibration eligibility, while retaining all test records.
Per-fold excluded counts are recorded in reports/partition_exclusions.csv.

The main design uses nine outer unseen-device folds. Each fold has seven fitting devices,
one separate source calibration device and one test device. Devices are ordered by their
original names in the local device mapping. The next device in cyclic order calibrates the threshold.
Supervised candidates are selected by mean per-device AP in three inner device-group folds.
Inner validation uses at most 10,000 uniformly sampled eligible records per device;
all eligible benign calibration records and all test records are scored.

Before outer test performance was inspected, the fitting budget was set to 25,000
rows for LR/RF and 25,000 benign rows for IF to prioritise complete evaluation on the available laptop.
This is a documented reduction from the proposal's 100,000-row ceiling.
Seeds are [17, 42, 2026]. LR and RF use identical sampled rows within each fit.
RF uses 200 trees, minimum leaf size five and inner-selected depth 12 or 24.
LR selects C=0.1 or 1.0. IF uses 200 trees and max_samples=256 on benign-only fitting data.
Signed-log preserves negative covariance values; LR scaling is fitted only on the applicable training data.

Exact feature-vector overlaps are excluded from fitting against calibration/test and from calibration
against test, with test records unchanged. SHA-256 hashes are computed from ordered normalised
float64 vectors. Access to test-feature hashes is disclosed as mechanical overlap hygiene.
Thresholds use the conservative empirical 99th percentile of benign source calibration scores
(higher method) and the strict score > threshold rule. No target quantile or target label is used to tune thresholds.

## Chapter 4: Core findings

Completed evaluations: **81/81**. Full nine-device, three-model, three-seed coverage: **True**.
The primary aggregation averages seeds within device, then gives each of the nine devices equal weight.
IF has a benign-only information setting and is distinguished from the supervised models.

| Model | AP | Recall | FPR | ROC-AUC |
|---|---:|---:|---:|---:|
| IF | 0.968532 | 0.301306 | 0.048298 | 0.845225 |
| LR | 0.999940 | 0.998275 | 0.029666 | 0.999565 |
| RF | 0.999994 | 0.999658 | 0.025269 | 0.999953 |

The nine-device RF-minus-LR AP difference has mean 0.000053,
median 0.000018, minimum 0.000001 and maximum 0.000352.
The corresponding device table is saved separately. These are descriptive results across nine
transfer environments with overlapping fitting sets, not millions of independent experimental replications.
Random Forest's mean target-device FPR is 0.025269,
to be interpreted alongside recall and the nominal 0.01 source target.

Per-run scores, confusion matrices, achieved calibration FPR, supports, source-row references,
model files, preprocessing and selected parameters are retained. AP is separated from
trapezoidal PR-AUC. Unsupported attack subtypes have missing recall rather than a fabricated zero.
The source calibration target sensitivity at 0.1% and 5% is calculated from the same saved scores.
Hypothetical prevalence scenarios assume unchanged conditional TPR/FPR and are not operational forecasts.

## 4.1 Secondary experiment on GPU execution and training budget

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
| 25,000 | IF | 0.967532 | 29.560% | 4.883% |
| 25,000 | LR | 0.999950 | 99.814% | 3.086% |
| 25,000 | RF | 0.999992 | 99.969% | 2.494% |
| 100,000 | IF | 0.966180 | 28.986% | 4.436% |
| 100,000 | LR | 0.999925 | 99.890% | 3.919% |
| 100,000 | RF | 0.999993 | 99.975% | 3.759% |

For Random Forest, increasing the fitting budget from 25,000 to 100,000 rows changed
AP from 0.999992 to 0.999993 and recall from 99.969% to 99.975%.
The recall increase was only 0.0057 percentage points.
FPR increased from 2.494% to 3.759%, a difference of
1.2645 percentage points. Rescaled to 10,000 benign benchmark records,
these rates correspond to approximately 249.4 and 375.9
false flags, respectively. This is a rate illustration based on equal-device averages,
not pooled observed counts, independent incidents or alerts per day.

### Table 4.2 Bounded CPU and GPU fitting-time comparison

The following measurements used the 100,000-row device-1/seed-17 fitting samples in
the same Colab environment. The CPU reference used two threads; the GPU was a Tesla T4.
RF/IF used matched float32 inputs and LR used float64 computation in both backends.

| Model | CPU fit seconds | GPU fit seconds | CPU/GPU time ratio |
|---|---:|---:|---:|
| IF | 0.6813 | 0.0391 | 17.45 |
| LR | 1.9557 | 0.1792 | 10.91 |
| RF | 41.2535 | 3.4422 | 11.98 |

Each entry is a bounded measured fit, not an average over the complete device/seed experiment
or a repeated timing study with confidence intervals. Data transfer, package installation and
initial environment setup are excluded. cuML and scikit-learn differ in implementation;
in particular, cuML RF uses quantile-based splits and LR solver details differ.
The ratios compare these implementations and hardware configurations, rather than isolating
a hardware-only causal effect or establishing a universal speedup.
Peak sampled GPU utilisation was 99%,
supporting actual accelerator use rather than merely allocation of a GPU runtime.

Evidence: [GPU quality table](../reports/colab_gpu/gpu_summary.csv),
[timing records](../reports/colab_gpu/cpu_gpu_comparison.json),
[derived budget differences](../reports/colab_gpu/training_budget_changes.csv),
[verification](../reports/colab_gpu/verification.json).

<!-- ACADEMIC_FINDINGS_BEGIN -->
## 4.2 Robustness, attack coverage and operating-point transfer

A separate GPU extension produced 468 condition records after the primary results were known. Its configuration, model objects, fitting identities, calibration scores and test scores are retained. All records passed local metric reconstruction at tolerance 1e-12; 156 LR/RF pairs shared fitting, calibration and test identities. These secondary results do not replace the frozen CPU experiment.

| GPU condition | Model | AP | Attack recall (%) | Benign FPR (%) |
|---|---|---:|---:|---:|
| gpu_baseline | LR | 0.999950 | 99.814 | 3.086 |
| gpu_baseline | RF | 0.999992 | 99.969 | 2.494 |
| gpu_baseline | IF | 0.967532 | 29.560 | 4.883 |
| alternate_calibration | LR | 0.999941 | 97.547 | 2.911 |
| alternate_calibration | RF | 0.999989 | 99.981 | 5.238 |
| alternate_calibration | IF | 0.973830 | 26.458 | 3.073 |
| no_longest | LR | 0.999919 | 99.747 | 2.440 |
| no_longest | RF | 0.999990 | 99.945 | 3.046 |
| no_longest | IF | 0.963913 | 29.056 | 4.354 |
| holdout_gafgyt | LR | 0.997921 | 82.587 | 2.317 |
| holdout_gafgyt | RF | 0.998426 | 83.108 | 1.837 |
| holdout_gafgyt | IF | 0.924033 | 14.843 | 4.883 |
| holdout_mirai | LR | 0.962614 | 55.055 | 2.282 |
| holdout_mirai | RF | 0.999584 | 97.316 | 5.792 |
| holdout_mirai | IF | 0.974181 | 49.074 | 6.276 |
| random_row | LR | 0.999984 | 99.973 | 1.377 |
| random_row | RF | 0.999996 | 99.992 | 1.153 |
| random_row | IF | 0.983546 | 6.714 | 0.849 |
| retain_overlap | LR | 0.999952 | 99.907 | 1.766 |
| retain_overlap | RF | 0.999997 | 99.983 | 2.816 |
| retain_overlap | IF | 0.967401 | 29.264 | 4.606 |

Seeds are averaged within device before equal-device aggregation. The Mirai hold-out covers seven devices with Mirai records; Gafgyt covers nine. Family tests contain benign records and the withheld family, whereas random-row tests contain a preserved random subset of each device. These are different evaluation populations.

Family-held-out LR/RF use fixed C=0.1 and depth=12, excluding the held-out family from parameter selection. The reference uses previously source-selected settings; therefore, even matched-family comparisons do not isolate a causal family-removal effect. Alternate calibration changes the fitting-device set and uses new source-only inner selection, so its effect cannot be attributed to the threshold device alone.

The random-row reference begins with a seeded 60/20/20 allocation and removes fitting/calibration exact overlaps while preserving test rows. Its pooled benign calibration and fixed settings also differ from the unseen-device protocol. The nine per-device entries for a seed/model do not represent independent model replications.

<!-- ACADEMIC_FINDINGS_END -->

<!-- ACADEMIC_EXTERNAL_BEGIN -->
## 4.3 Frozen-model external-domain pilot

Models from source fold device_1 were fixed before external scores were observed. The following RF values average three seeds within each capture; seeds are not independent networks. CPU and GPU use different frozen sklearn/cuML fits, so differences do not isolate hardware effects.

| Backend | Capture | AP | Attack recall (%) | Benign FPR (%) | Label coverage (%) |
|---|---|---:|---:|---:|---:|
| cpu | iot23_CTU-Honeypot-Capture-4-1 | NA | NA | 9.90 | 77.30 |
| cpu | iot23_CTU-Honeypot-Capture-5-1 | NA | NA | 96.47 | 99.58 |
| cpu | iot23_CTU-IoT-Malware-Capture-20-1 | 0.8715 | 52.48 | 15.27 | 45.89 |
| cpu | iot23_CTU-IoT-Malware-Capture-34-1 | 0.8813 | 74.33 | 86.19 | 68.77 |
| cpu | iot23_CTU-IoT-Malware-Capture-8-1 | 0.9775 | 81.88 | 7.00 | 70.60 |
| cpu | kitsune_fuzzing | 0.2924 | 99.98 | 100.00 | 100.00 |
| cpu | kitsune_os_scan | 0.5807 | 99.93 | 99.99 | 100.00 |
| gpu | iot23_CTU-Honeypot-Capture-4-1 | NA | NA | 8.28 | 77.30 |
| gpu | iot23_CTU-Honeypot-Capture-5-1 | NA | NA | 96.70 | 99.58 |
| gpu | iot23_CTU-IoT-Malware-Capture-20-1 | 0.8507 | 31.04 | 10.91 | 45.89 |
| gpu | iot23_CTU-IoT-Malware-Capture-34-1 | 0.8826 | 73.95 | 86.30 | 68.77 |
| gpu | iot23_CTU-IoT-Malware-Capture-8-1 | 0.9926 | 73.53 | 0.98 | 70.60 |
| gpu | kitsune_fuzzing | 0.3119 | 100.00 | 100.00 | 100.00 |
| gpu | kitsune_os_scan | 0.5004 | 99.93 | 100.00 | 100.00 |

High attack recall accompanied by near-total benign false alarms is a failed transferred operating point. The external pilot therefore limits the scope of the near-saturated internal benchmark findings. It does not identify a single causal explanation: collection environment, attack/prevalence differences, legacy feature-state artefacts, source model and packet-label coverage all differ. The legacy zero-origin jitter definition can encode capture-epoch transients; this was reproduced for compatibility and disclosed rather than changed after scores were seen.

Exact float64 vector comparison found zero target/source matches across all 4,669,610 target records. This does not rule out near duplicates, related extraction lineage or other dependence. All target records remain scored; unknown labels are excluded only from metric denominators. New estimator fits: zero. Evidence: reports/external_eval/verification.json and capture_means.csv.
<!-- ACADEMIC_EXTERNAL_END -->

<!-- ACADEMIC_THRESHOLD_BEGIN -->
## 4.4 Exploratory adaptation using separate benign captures

After observing the original external results, we specified two threshold-only adaptation scenarios: Hue-only benign calibration and Echo-only benign calibration. Each was evaluated on the other six full captures; a calibration capture never served as test in its own scenario. The original source models, transforms and scores stayed fixed. No new model training or inference was performed. There were 36 thresholds and 216 paired conditions, independently checked by sorted quantiles and confusion matrices.

The empirical higher 99th percentile and strict greater-than rule were retained. Known benign calibration labels were used, making this an explicitly labelled adaptation setting rather than the original source-only experiment. Unknown labels were excluded. This is cross-capture/device adaptation: calibration normality need not represent an evaluation device. Captures/seeds are dependent, and the already observed data do not constitute a new blind external test.

| Benign calibration | Backend | Model | Baseline recall (%) | Adapted recall (%) | Baseline FPR (%) | Adapted FPR (%) |
|---|---|---|---:|---:|---:|---:|
| Hue | cpu | IF | 42.62 | 29.17 | 63.52 | 57.07 |
| Hue | cpu | LR | 49.09 | 52.20 | 53.89 | 54.73 |
| Hue | cpu | RF | 81.72 | 59.04 | 67.49 | 63.16 |
| Echo | cpu | IF | 42.62 | 0.94 | 47.61 | 1.64 |
| Echo | cpu | LR | 49.09 | 10.70 | 38.96 | 0.33 |
| Echo | cpu | RF | 81.72 | 30.30 | 53.06 | 9.54 |
| Hue | gpu | IF | 41.42 | 28.03 | 63.46 | 57.67 |
| Hue | gpu | LR | 47.60 | 51.33 | 52.59 | 53.87 |
| Hue | gpu | RF | 75.69 | 55.66 | 65.82 | 62.65 |
| Echo | gpu | IF | 41.42 | 0.36 | 47.56 | 0.07 |
| Echo | gpu | LR | 47.60 | 10.68 | 37.68 | 0.33 |
| Echo | gpu | RF | 75.69 | 34.11 | 51.08 | 13.74 |

Values are descriptive equal-capture means: FPR over six captures and recall over the five containing known attacks. The two calibration scenarios omit different benign tests, so their means are different panels. AP and ROC ranking are unchanged by threshold adjustment. A reduced FPR accompanied by lost attack recall is not a solved detector. Bounded scores and ties can put the conservative percentile at the score ceiling, suppressing all strict-greater-than alerts.

Packet-label coverage and feature-contract limitations from section 4.3 still apply. Neither normal-capture threshold alone guarantees portability; multi-dataset retraining remains separate, unexecuted work. Full per-capture findings are in THRESHOLD_ADAPTATION_RESULTS.md and reports/threshold_adaptation/capture_means.csv.
<!-- ACADEMIC_THRESHOLD_END -->

## Chapter 5: Interpretation and remaining work

### GPU extension and the distinction between speed and detection quality

The secondary experiment separates computational efficiency from detection quality.
GPU execution reduced the measured fitting time in the bounded comparisons, while the
Random Forest AP and recall changed only slightly between fitting budgets.
The larger budget was accompanied by higher target-device FPR in this setting.
These observations do not establish that more training data generally worsens performance
or that GPU execution causes false alarms. They show that faster computation and a larger
fitting sample do not by themselves establish better threshold portability.

For an audit-oriented assessment, the small recall change of 0.0057 percentage points
must be considered alongside the FPR increase of 1.2645 percentage points.
This supports reporting ranking metrics, fixed-threshold detection and false-positive rates
together. The original CPU H1/H2 results remain separately identifiable.
No significance claim is made from these descriptive differences.

The tables support a bounded assessment of device transfer and threshold portability in this laboratory benchmark.
A small source FPR is not a guarantee of a small FPR on another device.
AP must be interpreted with the benchmark attack prevalence, while recall and FPR expose different errors.
Negative or inconsistent transfer results are valid findings for an audit prototype.

The data were not collected from an employer or bank. No claim is made about current attacks,
zero-day detection, temporal drift, live traffic latency, banking security or regulatory certification.
Exact duplicate exclusion cannot remove related traffic-window dependence or shared collection artefacts.

This continuation records the CPU core and the secondary GPU/budget experiment. The 25,000/100,000-row GPU comparison and bounded CPU/GPU fit measurements are complete. The random-row reference, alternative-device calibration, longest-decay ablation, overlap-retained reference, common-subtype analysis and explanation-stability analyses now have verified secondary outputs. A bounded independent-domain pilot now has verified outputs. Full engineering workload scaling (RQ5) and final document/presentation completion remain separate work.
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

<!-- ACADEMIC_DISCUSSION_BEGIN -->
## Scholarly interpretation and research-question synthesis

### Ranking quality and operating-point validity are separate findings

The central result is that ranking discrimination can remain high while a source-calibrated decision rule transfers poorly. In the Gafgyt-held-out Samsung condition, RF AP was 0.998634, yet attack recall was only 33.16%. This combination is consistent with poor portability of the chosen operating point; it must not be described solely as failure to rank unfamiliar attacks. AP does not assess probability calibration and does not guarantee recall or FPR at the selected threshold. The term “calibration” in this project refers to empirical threshold selection from benign scores, not probability recalibration.

Average errors also conceal concentration: alternate-calibration RF mean FPR was 5.24%, but device 7 reached 26.55%. Thus per-device tables and worst-device errors are necessary complements to the macro mean. Source-quantile sensitivity remains descriptive; no threshold is selected from the test results.

### Data redundancy and the scope of device transfer

The internal audit found 3 benign and 1,871,050 attack distinct vectors occurring on multiple devices. Exact commonality is therefore concentrated in attack traffic. This supports a restricted interpretation of “unseen device”: the device role changes while the collection framework and substantial attack-pattern structure remain shared. It does not demonstrate hardware equivalence or establish why those vectors occur. The original local Kaggle input remains accepted; this is not an external source-authenticity investigation.

Cross-role exact copies were already excluded from primary fitting/calibration eligibility, with test records preserved. The audit therefore does not prove direct training-test duplicate leakage in the evaluated fits. Near duplicates, correlated windows and common collection effects remain possible explanations requiring separate investigation. Reweighting within-device distinct vectors left CPU RF recall near 99.96%, while FPR changed from 2.53% to 1.83%; frequent test duplicates alone do not explain the high recall.

### Relation to prior work and contribution boundary

Prior research already studies cross-device IoT detection [1], cross-dataset generalization [2], unseen attack families with low-FPR calibration [3], and interoperable feature/label representations [4]. These concepts are not claimed as first introduced here. Our contribution is a bounded, inspectable comparison of LR, RF and benign-only IF with device-disjoint selection, a separate source calibration device, disclosed overlap hygiene, equal-device errors and reusable evidence records. We do not claim superiority over published detectors under unmatched splits.

Cantone et al. [2] motivate evaluation across independently collected networks; their CIC/LycoS experiments are not the same task as our within-N-BaIoT device transfer. Yue et al. [3] are particularly close in their family-hold-out and FPR focus; their fusion method and calibration assumptions differ from our fixed baselines. That work prevents a broad novelty claim about combining family hold-out and benign calibration. Feature/label interoperability [4] also requires semantics, not matching column names. General security-ML evaluation pitfalls [5] and class-distribution-sensitive precision–recall interpretation [6] motivate our restricted claims.

### Answers to the original research questions

| Question | Evidence-supported answer | Remaining boundary |
|---|---|---|
| RQ1: model comparison on held-out devices | LR/RF approach saturation for represented attacks; IF has a different benign-only information setting and much lower fixed-threshold recall. Family hold-outs expose differences hidden by primary AP. | One dataset and nine devices; no universal model winner. |
| RQ2: source threshold portability | The nominal source FPR is not retained uniformly; alternate calibration and worst-device errors expose concentration. | Alternate calibration also changes fitting devices and source selection; no isolated causal effect. |
| RQ3: random-row reference | Random-row and unseen-device results answer different questions; near-saturated AP can hide meaningful operating-point differences. | Different test populations, pooled calibration and settings prevent a causal leakage estimate. |
| RQ4: explanation stability | RF path-dependent TreeSHAP reconstructs attack probability; LR reconstructs logits; IF reports benign-reference deviations. RF family-rank mean Spearman is about 0.747. | Explanations use 128 uniform target records per device/seed; correlated features and unequal group sizes limit causal interpretation. |
| RQ5: engineering cost | Bounded CPU/GPU fit and training-budget measurements exist with implementation differences disclosed. | Full ingestion/representation/batch-size scaling workload is not yet complete. |

### Threats to validity and external evaluation

The effective evidence units are devices/captures and their dependencies, not millions of rows or hundreds of condition records. Fitting sets overlap, three seeds do not create three independent networks, and no row-level significance claim is made. Secondary variants were specified after core results; exploratory findings are not retrospective preregistration. A held-out family is not a prospective zero-day threat, and a correct SHAP reconstruction is not proof that the model uses causal attack mechanisms.

The external pilot is now complete for one preselected source fold, three seeds and three frozen models on seven complete captures (63 CPU and 63 GPU records). Feature alignment used the original paired Kitsune packet/feature data: 1,000 development packets and 20,000 subsequent held-out packets; all 115 features passed rtol/atol 1e-5. This supports the selected legacy measurement contract, not universal protocol coverage or independent reconstruction of the original N-BaIoT PCAP. No target-fitted transformation, model selection or threshold tuning was performed. Additional flow-support checks after preliminary CPU inference found ambiguous packet labels; all labels in oversubscribed flows were quarantined without using predictions. CPU metrics were reconstructed using final labels; GPU inference used final labels from its first run. Final metrics are conditional on the supported known-label subset, especially for Torii (45.89% coverage) and Mirai (68.77%). See EXTERNAL_EVALUATION_RESULTS.md for provenance and full tables.

### References and access scope

1. Catillo, Pecchia & Villano (2023), *A Deep Learning Method for Lightweight and Cross-Device IoT Botnet Detection*. DOI: [10.3390/app13020837](https://doi.org/10.3390/app13020837). Publisher-indexed methods inspected; direct full-text retrieval returned 429.
2. Cantone, Marrocco & Bria (2024), *Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study*. DOI: [10.1109/ACCESS.2024.3472907](https://doi.org/10.1109/ACCESS.2024.3472907). [Author preprint](https://arxiv.org/html/2402.10974v1) methods/results inspected; preprint wording is not assumed identical to the final publication.
3. Yue, Lu & Xie (2026), *Detecting Unseen IoT Attacks with Calibrated Dual Evidence Under Low False-Positive Budget*. DOI: [10.3390/e28091026](https://doi.org/10.3390/e28091026). Publisher-indexed design/calibration sections inspected; direct full-text returned 429. No independent reproduction of its results.
4. *A rule-based label harmonization framework for cross-dataset IoT intrusion detection* (2026). DOI: [10.1016/j.iot.2026.102030](https://doi.org/10.1016/j.iot.2026.102030). Publisher abstract/method overview only; direct full text returned 403.
5. Arp et al. (2022), *Dos and Don'ts of Machine Learning in Computer Security*. [USENIX proceedings](https://www.usenix.org/conference/usenixsecurity22/presentation/arp), pp. 3971–3988. Relevant primary-paper methods inspected.
6. Saito & Rehmsmeier (2015), *The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets*. DOI: [10.1371/journal.pone.0118432](https://doi.org/10.1371/journal.pone.0118432). Publisher theoretical/evaluation sections inspected.

This is a targeted literature update, not a completed systematic review. The original proposal and removed Appendix D remain unchanged.
<!-- ACADEMIC_DISCUSSION_END -->
