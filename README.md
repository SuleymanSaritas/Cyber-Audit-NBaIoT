# Auditable intrusion detection on unseen IoT devices

Süleyman Sarıtaş · Bahçeşehir University · Big Data Analytics and Management

This repository contains the implemented research project and retained evidence summaries. It is no longer the original proposal-only scaffold. The study compares Logistic Regression, Random Forest and benign-only Isolation Forest using nine N-BaIoT devices, separate fitting/calibration/test roles and source-calibrated thresholds.

## Current evidence

| Experiment | Retained scope |
|---|---|
| Primary CPU evaluation | 81 conditions: 9 devices × 3 seeds × 3 models |
| GPU budget comparison | 162 conditions, 25k and 100k training budgets |
| Robustness | 468 evaluation records |
| Explanations | 81 retained explanation records |
| External transfer | 126 conditions across 7 captures and 2 backends |
| Threshold adaptation | 36 thresholds and 216 paired conditions |
| Separate mixed training | 18 GPU fits and 216 conditions |

These counts have different units and must not be added as independent experiments. The evidence index below distinguishes repository files from paths inside the historical ZIP. The December 4 project status records the scope at that date.

The primary Random Forest device-macro AP is 0.9999937054, attack recall 99.9658%, and FPR 2.5269%. The nominal source calibration target was 1%. Strong within-benchmark ranking did not imply reliable external operation. Negative external and adaptation findings remain in the reports.

## Reports and presentation

The current BAU manuscript is available as [editable Word](deliverables/2026-12-07/BAU_Project_Report_Suleyman_Saritas_v3.docx) and [PDF](deliverables/2026-12-07/BAU_Project_Report_Suleyman_Saritas_v3.pdf). The revised RQ5 covers the observed CPU and GPU fitting times and the recall and false-positive rates at GPU training budgets of 25,000 and 100,000 rows. This is a retrospective scope change. The original protocol and results are preserved.

The [December 4 report](deliverables/2026-12-04/PROJECT_REPORT_2026-12-04.docx) and [presentation](deliverables/2026-12-04/IOT_INTRUSION_DETECTION_PRESENTATION_2026-12-04.pptx) remain available.

### Evidence index

The directly tracked integrity record is [reports/release_evidence_audit_2026-12-04.json](reports/release_evidence_audit_2026-12-04.json). Download the [experiment evidence archive](deliverables/2026-12-04/experiment-evidence.zip) for the following internal paths. Its 1,403 entries retain their original names.

| Evidence | Path inside the ZIP |
|---|---|
| Primary model scores | `reports/verification.json` |
| GPU training budgets | `reports/colab_gpu/verification.json` |
| Robustness | `reports/robustness/gpu_verification.json` |
| Model explanations | `reports/robustness/local_verification.json` |
| Frozen external transfer | `reports/external_eval/verification.json` |
| Threshold adaptation | `reports/threshold_adaptation/verification.json` |
| Mixed training | `reports/mixed_experiment_v1/verification.json` |
| Device inventory and row counts | `reports/data_inventory.json` |
| Device-level means for Figure 2 | `reports/core_device_means.csv` |
| External inventory | `reports/external_data/inventory.csv` |
| External feature alignment | `reports/external_data/alignment_verification.json` |
| Core model digests | `reports/retained_model_manifest.json` |

## Installation and result review

Use Python 3.11 and the recorded dependency lock. Package availability and clean installation must be verified in the target environment.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
.venv\Scripts\python.exe -m pip install --no-deps -e .
.venv\Scripts\python.exe -m pytest
.venv\Scripts\python.exe -m streamlit run src/cyber_audit/dashboard.py
```

The dashboard can display retained summaries without the large prediction files. To inspect individual scores or execute data-dependent commands, point these variables at the existing complete local project:

```powershell
$env:CYBER_AUDIT_DATA_DIR = 'D:\ProjectMaster\archive\dataset'
$env:CYBER_AUDIT_CACHE_DIR = 'D:\ProjectMaster\Cyber_Audit_Codex_Project\Cyber_Audit_Codex\data\processed'
$env:CYBER_AUDIT_ARTIFACTS_DIR = 'D:\ProjectMaster\Cyber_Audit_Codex_Project\Cyber_Audit_Codex\artifacts'
```

Replace the example drive and parent path with your actual location. The retained local Kaggle input is accepted; this transfer does not download or re-match it. Raw data, large arrays, models and score files remain in the original local project. They are not silently implied to be in this source/evidence repository. The evidence index identifies the archived core model manifest.

Do not restart the historical CPU core to review results. New training follows the registered GPU-native workflow in `tools/colab/` and the separate profiles. CPU metadata validation is allowed; no silent CPU estimator fallback is permitted.

## Current independent integrity check

```powershell
python tools/verify_release_evidence.py --source 'D:\ProjectMaster\Cyber_Audit_Codex_Project\Cyber_Audit_Codex' --output "$env:TEMP/cyber-audit-integrity-check.json"
python -m unittest discover -s tests -p test_portable_paths.py
```

The 4 December integrity check verified 81 model hashes, source labels for saved samples, 27 supervised sample pairs, device roles, calibration quantiles, confusion arithmetic and macro summaries. It did not rerun model inference, reconstruct AP from Parquet predictions or repeat training. Historical saved-score reconstruction is a separate retained record.

## Research limits

Only public laboratory data are used. Device/path/row identifiers never become predictors. Mechanical overlap hygiene accesses test-feature hashes and is disclosed. AP differs from trapezoidal PR-AUC. Devices, rather than millions of correlated rows, define the transfer environments. External labels are partial, external tests use one source fold, and later adaptations are exploratory. No bank deployment, zero-day, causal explanation or certification claim is made.

This repository is public. Third-party datasets and other source materials retain their original licenses and attribution requirements. Public access to this repository grants no additional redistribution rights.
