# Status and implementation backlog

## Executed update — 28 October 2026

The core experiment completed: 81/81 final evaluations, all saved-score metrics reconstructed,
81 inner-fold separation checks passed. See MAIN_EXPERIMENT_RESULT.md and ../../../DEVAM.md.
Python/VS Code setup, full local parsing, Parquet/DuckDB, registered core configuration,
models, predictions, core tables, figures and a basic local result dashboard now exist.
The fitting budget was reduced to 25k before outer test scores. Kaggle source accepted at user direction.
English core-results continuation is PROPOSAL_CONTINUATION.md. Presentation and complete final report
remain later deliverables; no defence package. Remaining secondary experiments/SHAP are not claimed complete.
The migration text below describes the earlier state and is historical.
Prepared 28 October 2026 for migration; not an experiment report.

## Live planning update — 28 October 2026

The initial review and task/model/effort plan are complete. Current task status is maintained only in `../../../DEVAM.md`; task definitions are in `../../../PROJE_PLANI.md`. See `INCELEME_NOTLARI.md` for verified inspection evidence. The parent workspace contains 89 traffic and 3 metadata CSVs; full source verification, independent row counts and numeric validation remain pending. No implementation or experiments started. The milestone list below remains the historical migration backlog, not a second live tracker.

## Existing work
- Selected cyber-audit topic and public-data-only boundary.
- Final accessible English proposal: 30 pages; Appendix D removed, B shortened, A/C retained.
- English handoff documents rationale, design and open questions.
- Proposal records partial source-access/schema checks dated 17 October 2026. These do not verify the full dataset.

## Not established
Advisor approval, ethics/exemption requirements, exact January deadline, actual hardware, full acquisition/integrity/counts, all device labels, model code/training, quantitative results and dashboard.

## Milestones
1. Acquisition/inventory: official files and licence, SHA-256, safe archive members and RAR support; reconcile full schema, counts, labels and device support. Output: manifests/quality report.
2. Analytical pipeline: bounded CSV-to-Parquet, DuckDB quality queries, explicit feature allowlist and metadata separation. Output: reproducible analytical tables.
3. Protocol registration: device order, inner folds, seeds, quotas, overlap rules, transforms, quantiles/ties, random-row reference splits, robustness matrix. Output: versioned registered config and assertions.
4. Bounded pilot on fitting data: runtime/memory and dependency feasibility, LR/RF/IF implementations, training-only transforms. Changes before final evaluation must be documented.
5. Core experiment: inner selection, refit, benign source calibration, held-out scoring for nine devices and registered seeds. Save scores and denominators.
6. Reporting: AP/FPR/recall by device/subtype, paired RF–LR differences, bounded uncertainty and robustness; no row-level pseudo-replication.
7. SHAP and simpler explanation references, reconstruction checks and feature-family stability.
8. Engineering comparisons, local Streamlit evidence dashboard, clean rerun, limitations card, final report and presentation.

## Acceptance checks to implement, not yet passed
- Fit/calibration/test devices disjoint; target and provenance fields absent from predictor matrix.
- Source/output row counts reconcile and exclusions have reasons.
- Learned transformations fitted only inside relevant training folds.
- No test-label/model-performance access for selection or calibration.
- Saved predictions reproduce metrics and link to exact source/model/threshold.
- Failed/undefined results remain visible; absent attack subtypes marked unavailable.
- Clean rerun reproduces metrics within declared numerical tolerance.

## Decisions still open
Actual seed integers; exact numerical/transform policy; unsupported class/fold handling; hash normalisation; quantile method; SHAP sample/background and tolerance; timing repetitions/batches; precise random-row reference protocol. No outcome-based choices after inspecting final held-out results.
