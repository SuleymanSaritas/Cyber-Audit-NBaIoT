# Current resume prompt

Read `../../DEVAM.md` and the applicable AGENTS.md. Open only the next ready task card in `../../PROJE_PLANI.md`, use its role/model/reasoning recommendation where available, and complete the task within the user's requested scope. Read only required inputs, run its acceptance checks, and update DEVAM.md with actual results and the next step. The initial full review is already complete; implementation has not started.

# Historical initial implementation prompt

The text below is preserved as context for the first implementation milestone. It is not an instruction to begin work without a current user request or to repeat the full initial review.

Please continue this existing BAU non-thesis master's project rather than restarting topic selection.

Read AGENTS.md, README.md, docs/Proposal_Extracted_Text.txt, docs/Claude_Project_Handoff_EN.md, docs/STATUS_AND_BACKLOG.md, docs/DECISION_LOG.md, sources/SOURCES.md and config/protocol_draft.json. The original DOCX is the authoritative proposal. Separate existing documents from newly prepared migration plans and distinguish completed checks from proposed experiments.

First explain briefly in Turkish the objective, final product, current state and any material protocol ambiguity. Then implement the first milestone in this folder: a small Python project with reproducible dependency management, configuration, official public-data acquisition, safe ZIP/RAR inventory/extraction, streaming schema and numeric validation, source hashes and stable row provenance, device/class coverage, and a machine-readable acquisition/quality report. Preserve originals. Record every exclusion. Validate the official source structure rather than guessing labels.

Start with a bounded feasibility check; make full download an explicit command and document storage/network needs. Never substitute synthetic data as if it were the real dataset. If network or RAR support is unavailable, leave clear instructions and report exactly what remains unverified.

Do not train final models until acquisition checks and device/fold manifests are established and unresolved protocol choices are registered. Do not optimise on test-device results. Preserve the seven-fit/one-calibration/one-test protocol, training-only transformations and metadata exclusion. Keep optional models and Spark out of the initial milestone.

Run meaningful tests for the implemented checks, report actual commands/results and explain code at a level I can defend in an academic presentation. Update the status document with completed versus pending work. Proceed with routine reversible implementation decisions, documenting assumptions without silently changing the research scope.
