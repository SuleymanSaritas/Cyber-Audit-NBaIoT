# Project status on 4 December 2026

The original local project contains completed core, GPU, robustness, explanation, external-transfer, threshold-adaptation and mixed-training experiments. `PROJECT_HISTORY.md` preserves their chronology. Historical verification records are not presented as tests performed today.

## Completed in this session

- Located the full ProjectMaster implementation and accepted local datasets.
- Copied source, configurations, documentation, result summaries and prior deliverables into a separate transfer workspace. Original experiments and documents remain unchanged.
- Independently checked all 81 core model SHA256 digests; 27 LR/RF matched sample pairs; sample labels against retained arrays; benign-only IF samples; device roles; source quantiles; strict threshold calibration; confusion arithmetic; and device/seed macro summaries. The check passed with zero confusion-metric difference.
- Made external data/cache/artifact paths configurable and made the dashboard's row preview handle omitted prediction files explicitly.
- Replaced obsolete proposal-only README statements with the implemented scope and transfer requirements.

## Not complete

| Requirement | Actual status |
|---|---|
| Full RQ5 engineering matrix | Open: 10/50/100% ingestion, equivalent CSV/Parquet queries, batch size, memory and cache-state comparisons |
| Clean-environment reproduction | Open: historical one-device refit exists, but is not a fresh-machine replication |
| Updated project report | Created as `deliverables/2026-12-04/PROJECT_REPORT_2026-12-04.docx`; factual and structural checks complete, Word page layout/TOC visual verification still open |
| Updated project presentation | Updated 16-slide English deck, with original charts/workbooks preserved and all rendered slides reviewed; native PowerPoint execution not repeated |
| Independent unused normal target | Future external-validation extension; no new blind claim from already observed captures |
| Advisor/ethics/programme approval | Unconfirmed; not inferred from technical completion |

## Execution constraints observed today

The installed project Python 3.11 launcher could not start in this session. WSL returned E_ACCESSDENIED. Word COM rendering returned E_ACCESSDENIED. The bundled Python 3.12 can perform the independent NumPy/standard-library audit, but lacks the project's compiled ML/Parquet stack. Local download attempts returned DNS failures. No security settings were changed to work around these limits.

## Delivery continuation

Code, configurations, evidence summaries and figures are uploaded to the private `SuleymanSaritas/Cyber-Audit-NBaIoT` repository on `delivery/2026-12-04`. The default branch was not changed. Historical proposal and reference-document binaries were excluded from the upload. The dated report and presentation state the uncompleted objectives explicitly.

The presentation's initial export lost workbook relationships. The release preserves the original chart and workbook bytes, with two updated slide texts and their speaker notes. Its cover image was compressed as JPEG at unchanged dimensions for reliable transfer. All slides were rendered again; slides 2–16 match the reviewed renders exactly, and the compressed cover was visually rechecked. Document and presentation checks are recorded in `reports/delivery_validation_2026-12-04.json` and `reports/presentation_validation_2026-12-04.json`.

Next scientific step: run the registered RQ5 matrix and controlled reproduction in a working authorised environment. Before formal submission, render the revised DOCX in Word, update its fields and check every page. Do not repeat the full core or retune test thresholds merely to produce a new report.
