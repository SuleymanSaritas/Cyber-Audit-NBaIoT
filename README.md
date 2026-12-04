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

These counts have different units and must not be added as independent experiments. See each `reports/*/verification.json` for the historical checks and `PROJECT_STATUS.md` for current limitations.

The primary Random Forest device-macro AP is 0.9999937054, attack recall 99.9658%, and FPR 2.5269%. The nominal source calibration target was 1%. Strong within-benchmark ranking did not imply reliable external operation. Negative external and adaptation findings remain in the reports.

## Reports and presentation

The updated report and presentation are in `deliverables/2026-12-04/`:

- [Project report](deliverables/2026-12-04/PROJECT_REPORT_2026-12-04.docx). Experimental tables, figures and original styles are preserved. Word page layout and the refreshed table of contents have not been visually revalidated.
- [Project presentation](deliverables/2026-12-04/PROJECT_PRESENTATION_2026-12-04.pptx). Sixteen slides, editable charts and tables, and speaker notes. The presentation update preserves the original chart workbooks.

Research experiments retain their recorded October dates. 4 December is the document update date. Full RQ5 workload measurements and clean-environment reproduction remain open. Institutional approval is not asserted. Historical DOCX/PPTX reference files remain in the preserved local project and are not part of this GitHub upload.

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

Replace the example drive and parent path with your actual location. The retained local Kaggle input is accepted; this transfer does not download or re-match it. Raw data, large arrays, models and score files remain in the original local project. They are not silently implied to be in this source/evidence repository. Core model digests are in `reports/retained_model_manifest.json`.

Do not restart the historical CPU core to review results. New training follows the registered GPU-native workflow in `tools/colab/` and the separate profiles. CPU metadata validation is allowed; no silent CPU estimator fallback is permitted.

## Current independent integrity check

```powershell
python tools/verify_release_evidence.py --source 'D:\ProjectMaster\Cyber_Audit_Codex_Project\Cyber_Audit_Codex' --output reports/release_evidence_audit.json
python -m unittest discover -s tests -p test_portable_paths.py
```

The 4 December integrity check verified 81 model hashes, source labels for saved samples, 27 supervised sample pairs, device roles, calibration quantiles, confusion arithmetic and macro summaries. It did not rerun model inference, reconstruct AP from Parquet predictions or repeat training. Historical saved-score reconstruction is a separate retained record.

## Research limits

Only public laboratory data are used. Device/path/row identifiers never become predictors. Mechanical overlap hygiene accesses test-feature hashes and is disclosed. AP differs from trapezoidal PR-AUC. Devices, rather than millions of correlated rows, define the transfer environments. External labels are partial, external tests use one source fold, and later adaptations are exploratory. No bank deployment, zero-day, causal explanation or certification claim is made.

Third-party sources retain their original licences and attribution. This private repository does not grant additional redistribution rights.
