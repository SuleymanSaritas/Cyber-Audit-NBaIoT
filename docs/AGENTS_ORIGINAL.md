# Instructions for Codex

## Purpose and reading order
Build a reproducible cyber-audit research prototype for evaluating intrusion detection on unseen IoT devices. Student: Süleyman Sarıtaş; BAU non-thesis master's project; advisor Assist. Prof. Md Imran Hosen; expected submission January 2027 (exact deadline unconfirmed).

## Resume after the completed initial review (28 October 2026)

The initial full review is complete. Read `../../DEVAM.md` first, then only the active task card in `../../PROJE_PLANI.md` and its required inputs. `docs/INCELEME_NOTLARI.md` records inspected evidence and limitations. Keep the research constraints below in effect. Do not reread all historical documents on every task; use their relevant sections when a task or inconsistency requires them. The original DOCX remains the scope authority. The current progress authority is DEVAM.md; the old startup prompt does not itself authorize implementation.

Historical full-review reading order (only when needed):
1. README.md
2. docs/Proposal_Extracted_Text.txt (original DOCX is authoritative if formatting or extraction is ambiguous)
3. docs/Claude_Project_Handoff_EN.md
4. docs/STATUS_AND_BACKLOG.md and docs/DECISION_LOG.md
5. sources/SOURCES.md and config/protocol_draft.json

The original proposal defines scope; the handoff supplies rationale and caveats. The JSON is a newly prepared draft, not a frozen preregistration. Resolve inconsistencies explicitly. Preserve original documents.

## Research constraints
- Public data only. No bank, employer, customer, PII, confidential audit records or employer-system access.
- N-BaIoT laboratory data does not represent Kuveyt Türk or any bank's security posture.
- Core: Logistic Regression, Random Forest, Isolation Forest; nine outer test-device folds, seven fitting devices and a separate calibration device.
- Fixed lexicographic directory-name order; cyclic next device calibrates. Three inner device-group folds; preprocessing and selection within fitting data.
- Device/path/row identifiers, attack subtype and target are metadata, never predictors.
- Supervised rows matched between LR and RF; at most 100,000 per fit; IF benign-only; three seeds still to register.
- Calibrate with benign source-device scores at conservative empirical 99th percentile; flag strictly above threshold. No target-label or target-quantile threshold tuning.
- Explicitly disclose test-feature hash access for overlap hygiene. Remove fitting overlaps with calibration/test and calibration overlaps with test, preserving test rows; this is not literal zero inspection of test features. No test-driven optimisation.
- AP is primary, distinguish it from trapezoidal PR-AUC. Per-device equal-weight reporting; always show recall with FPR. Rows are correlated, not independent experimental units.
- Random-row reference is descriptive; do not label its entire performance gap causal leakage.
- No unsupported zero-day, live monitoring, temporal drift, alerts/day, causal SHAP, regulatory certification or deployment claims.
- Optional LOF, autoencoder and Spark follow core completion; no mandatory cluster/GPU or LLM.
- Appendix D was removed by the user; Appendix B was deliberately shortened. Do not silently restore/expand them.

## Current status
28 October executed update: the local Kaggle data are accepted on the user's assurance; do not re-investigate source authenticity or download again. Implementation and all 81 core evaluations now exist. Follow ../../DEVAM.md and docs/MAIN_EXPERIMENT_RESULT.md for completed evidence and pending work. The budget is 25k as registered before outer scores. Deliverables are proposal continuation and project presentation; no defence package. Earlier status paragraphs below are historical migration context.

The parent workspace now contains `../../archive/dataset/`: 89 traffic CSVs and three metadata CSVs. Headers and a small structural sample were checked during planning, but full provenance, row counts, numeric quality and integrity remain unverified. See the review notes and DEVAM.md for current evidence.

No full archive verification, implementation, trained models, results or working dashboard are supplied. Do not fabricate these. Partial source checks in Appendix A are historical records, not checks performed today. Do not assume advisor approval or ethics clearance.

## Work style
Explain substantive code and design choices so the student can defend them. Keep experiments resource-bounded and manifests explicit. Use a staged implementation, starting with acquisition/inventory and quality checks. Register unresolved protocol choices before test results. Save configurations, exclusions, fitted preprocessing, scores, metrics and source provenance. Test actual failure modes such as metadata leakage, device overlap, training-only transforms, count reconciliation and saved-prediction metric reconstruction.

No execution is possible from protocol_draft.json alone. First establish the Python project and dependency versions, then implement the first milestone. Do not represent planned acceptance checks as passed tests.
