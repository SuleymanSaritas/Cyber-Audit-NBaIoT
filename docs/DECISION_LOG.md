# Decision rationale
Reconstructed for migration from the proposal and existing handoff; not a verbatim conversation transcript.

## 28 October 2026 — external acquisition and academic strengthening authorised

User explicitly authorised research and download of suitable independent datasets and academic strengthening. This supersedes the earlier no-new-external-data scope for the prior robustness task, but does not authorise redownloading/source-matching the accepted N-BaIoT input. That input and the frozen primary protocol remain unchanged.

Selected complete bounded pilots before model scoring: two benign and three malware IoT-23 captures from official CTU v2; full Kitsune OS Scan and Fuzzing features/labels from the original author's public Kaggle publication after the UCI transfer path stalled. Manifests record 25 files and 3,685,743,661 bytes; acquisition SHA256/size and ZIP CRC checks passed. An oversized Somfy capture was excluded for repeated bounded-transfer timeouts, not scores. CICIoT2023 remains an assessed candidate because its normal official access presented a form/server error. No contact information was submitted or access gate bypassed.

Prepared native Parquet and metadata with row reconciliation: IoT-23 38,583 labeled flows plus 727,620 PCAP packets; Kitsune 3,941,990 rows with 115 numeric columns, label alignment and zero nonfinite values. Packet and flow counts are different units. Torii has only 16 malicious flows; capture identity is not a binary target. Target labels were inspected for inventory, not target-based estimator/threshold selection; model outcomes are unobserved.

Feature semantics remain a genuine gate: current Kitsune netStat source returns 100 statistics whereas the archived feature data have 115. Headerless external columns stay positional until order, units, variance/std and decay definitions are verified. IoT-23 native flow fields cannot recreate missing packet history; raw PCAP with compatible extraction and explicit packet–flow label alignment is required. external_pilot_draft_v1.json therefore forbids external inference for now. Download/preparation is not claimed as external validation. Kitsune's shared research/extractor lineage is disclosed; IoT-23 provides stronger collector independence, with its own device/class/annotation caveats.

Academic continuation now includes verified robustness findings and an RQ1–RQ5 evidence map, distinguishing score ranking, threshold portability and probability calibration. Closely related 2023/2024/2026 work rules out broad first-study claims. Direct access failures versus publisher-indexed methods/abstracts are explicitly recorded; this remains targeted research rather than a completed systematic review. MODEL_LIMITATIONS.md and interim final_validity_review.md record remaining gates. Original proposal and appendix scope are preserved; no new model training or external scoring was performed.

## 28 October 2026 — authorised existing-data robustness extension

User authorised completion of existing-data improvements on Colab and locally. New estimators use the isolated Colab T4 cuDF/CuPy/cuML environment; local work loads existing CPU reference models without fitting. No second dataset is added. config/robust_profile_v1.json specifies the secondary analyses before their own results, after core results were known; this is not retrospective preregistration of the main experiment.

Registered sensitivities cover longest-decay removal (92 remaining features), cyclic alternate calibration with new source-only three-fold parameter selection, retained exact overlaps as an explicitly labelled reference, the existing 25k/100k comparison, source threshold targets, and common attack subtypes. Exploratory family hold-outs use fixed C=0.1/depth=12 so held-out attack labels do not enter old model selection. Random-row starts with 60/20/20 row allocation and purges fitting/calibration exact overlaps while preserving test rows; its multi-device calibration and fixed settings are disclosed as additional differences, not a causal split-only estimate.

Local explanation specification: uniform 128 target rows per device/seed, independent of errors or favourable scores; fitting-only reference identities retained. Initial interventional RF TreeSHAP failed the 1e-5 reconstruction check (2.57e-4 device1/seed17) and was rejected. Path-dependent TreeSHAP, using implicit training leaf counts, reconstructed all 27 RF reference models within 6.67e-16; the explicit 64 source examples are audit context, not an interventional background for this method. LR contributions reconstruct attack logits; IF reports signed-log benign-reference deviations and is not called SHAP. Feature-family rank stability is descriptive, not causal.

Global duplicate audit found zero conflicting binary-label vector identities. Only 157,779 rows (2.234%) are redundant within devices; most of the 4,579,930 global redundant rows reflect cross-device commonality. This internal property does not trigger a source-authenticity investigation or make hardware-equivalence claims. Frozen primary scores and threshold remain unchanged.

The binary-label follow-up partitions the shared identities: only 3 benign versus 1,871,050 attack unique vectors appear on multiple devices. Additional cross-device redundant rows are 3 benign versus 4,422,148 attack. This strongly localises exact commonality to attack records; it does not establish a causal explanation or prove similarity of normal hardware behaviour. Reports distinguish logical rows, distinct vectors and within-device redundancy.

### Observed completion and scientific interpretation

All 468 extension records passed local saved-score metric reconstruction (1e-12), sample/label/device/hash checks and disclosed exceptions; 156 supervised LR/RF pairs share fitting, calibration and test identities. Eighteen representative saved GPU models reproduced scores at matching 50k inference batches. The 736,379,347-byte archive was downloaded and SHA256-verified before the runtime was stopped (0 active assignments, 0.00 units/hour). Six research-boundary tests and the final populated seven-tab dashboard AppTest passed. Original main scores and thresholds were not replaced.

GPU RF baseline recall/FPR = 99.9691%/2.4940%; alternate calibration and newly source-selected settings yield 99.9808%/5.2376%. Longest-decay removal yields 99.9449%/3.0463%, no observed improvement for this RF configuration. Family-held-out RF recall = 83.1079% on Gafgyt and 97.3165% on Mirai; LR Mirai recall = 55.0548%. On matching family test rows, the original RF recalls are 99.9554% and 99.9995%. Family-held-out models use fixed settings while the reference uses source-selected settings, so the gap is not attributed solely to family removal. Neither attack-family hold-out nor random-row differences are called zero-day or causal leakage evidence.

The GPU baseline source-target 0.1% threshold gives recall 99.9461% and target FPR 0.5553%, still above its source target; it is reported as sensitivity and does not overwrite the primary threshold. High represented-attack performance coexists with weak threshold portability and weaker withheld-family transfer. This motivates independent-domain evaluation as the next scope, not test-based model or threshold selection.

## 28 October 2026 — critical interpretation of near-ceiling results

At the user's request, reviewed existing metrics, overlap controls and targeted primary literature. Added CRITICAL_RESULTS_REVIEW.md and a partial LITERATURE_MATRIX.md; no new fits or frozen-protocol changes. High unseen-device AP is interpreted as within-benchmark transfer of represented attack behaviours, not unseen-family or independent-network validation. Exact hash separation is verified but cannot eliminate near-duplicate/window dependence or shared collection artefacts. Existing inventory shows 64.8476% redundant rows; 75.3644% of distinct vectors occur on multiple devices (different denominators).

Threshold portability is a priority for investigation: CPU RF mean FPR is 2.5269%, worst device mean 9.5986%; registered 0.1% source-target sensitivity yields about 0.64% target FPR and 99.95% recall. This post-result observation does not authorise replacing the primary threshold using test performance. T06 remains partial, T15 remains the next registered technical experiment; suggested vendor/family hold-outs require separate exploratory protocols and GPU-native estimators. No external dataset reacquisition or local-source authenticity check was performed.

| Decision | Rationale/status |
|---|---|
| Cyber-audit direction | User selected option 3 for relevance/distinctiveness to workplace audit team |
| Earlier alternatives not selected | Regulatory-to-Control RAG copilot and explainable AML prioritisation; their local-Qwen/RAG stack is not part of this project |
| N-BaIoT | Public, device-labelled structure and substantial numeric-data workload; age/lab setting limits external validity |
| Unseen-device experiment | Challenges transfer rather than only recognising familiar-device records |
| Independent calibration device | Makes threshold portability measurable without target-driven adjustment |
| LR + RF + IF | Linear supervised baseline, nonlinear supervised comparison and distinct benign-only information setting |
| Parquet + DuckDB + batches | Demonstrates substantive data engineering and bounded memory; cluster necessity must be measured, not assumed |
| Per-device AP/FPR/recall | Avoid largest files dominating conclusions and expose legitimate-traffic errors |
| Traceable dashboard | Inspectable evidence chain, not merely a headline accuracy chart |
| SHAP interpreted cautiously | Correlated network statistics; explanation is model behaviour, not causal proof |
| Optional LOF/AE/Spark | Protect feasible minimum scope |
| No bank data | Explicit user constraint; bank relevance is audit discipline, not operational validation |
| A/B/C only | User removed D and requested a short B; preserve this editorial decision |

Success is a reproducible, defensible answer, including negative/inconclusive findings. No model is required to win or achieve a predetermined score.

## 28 October 2026 — implementation authorised

- User instructed development in Visual Studio Code, installation of needed libraries, and completion of the main experiment today without the previous calendar constraint.
- Local Kaggle data are accepted on the user's assurance; external source matching and reacquisition are skipped. Parsing, row reconciliation and hash overlap hygiene remain implementation operations, not a source-authenticity investigation.
- Deliverables are a continuation of the proposal and a project presentation. No defence/Q&A package.
- Fixed choices before outer scores: seeds 17/42/2026; signed log = sign(x)*log1p(abs(x)); IF uses the same fixed transform without learned scaling; conservative quantile method higher and strict >.
- A resource-only fitting pilot compares 25k/100k budgets on fitting devices. The executable configuration will record the final resource budget before any outer test score is inspected.
- Inner validation is bounded to 10,000 uniform eligible records per fitting-domain validation device, without balancing its prevalence. Calibration and final test use all eligible rows. No target quantile adaptation.

### Registered budget and observed completion

The fitting budget was fixed at 25,000 rows (including up to 25,000 benign rows for IF) before outer test scores. The resource pilot measured RF fitting at about 2.0 seconds for 25k and 10.7 seconds for 100k on the available machine. All nine devices, three seeds and full eligible calibration/test records were retained. This is a documented reduction from the proposal's maximum, not a test-performance choice. The 100k comparison remains a separate follow-up sensitivity analysis.

All 81 final evaluations completed on 28 October 2026. All 81 saved-score metric reconstructions and 81 inner-fold device/hash separation checks passed. Nine final models for device 1 were independently refitted from saved samples; the maximum observed score difference was 3.33e-16. This was an existing-environment refit, not a claim of a fresh-machine rerun.

### Colab CLI connection verified

At the user's request, installed official google-colab-cli 0.7.5 in a separate Ubuntu-24.04 WSL environment.
User completed Google OAuth. A short T4 runtime executed the local hardware probe; results and a replayable notebook were downloaded, then the runtime was stopped. No project data or core model training were transferred during this connection test. Future cloud/GPU comparisons require their own environment/profile and must preserve the frozen local baseline.

### GPU-native extension and credential check

User requested confirmation that the Google password was not held/saved and a GPU-focused Colab project test.
Password was not supplied to the assistant. OAuth credentials remain with the local CLI; only permissions (600) were checked, not credential values. A scoped 54-file pattern scan found no candidate password assignments or Google token shapes; browser storage is outside this check.

Registered GPU extension: 25k/100k budgets, nine devices, three seeds and LR/RF/IF via direct cuML (162 effective conditions). Original CPU baseline retained. Reuse original source-only C/depth selection; no GPU test-driven retuning. Native cuML RF quantile splits differ from sklearn; workflow timing comparisons do not isolate hardware alone.

Public transfer stores 2,482,676 original vector identities with full logical-row maps; 7,062,606 test records remain represented. GPU transport values are float32; original float64 SHA256 membership defines overlap exclusion.

Initial GPU float32 LR emitted line-search warnings and showed about 5e-7 batch-size-dependent score differences. Matching-batch reload tests reproduced exact scores. A separate v2 numerical revision uses float64 GPU LR and tolerance 1e-4, demonstrated without line-search warnings on source fitting probes. Unchanged RF/IF GPU records are reused with source-profile hashes; LR is rerun (54 revised + 108 unchanged records). This is numerical correction, not performance-driven selection.

Completed GPU extension: all 162 effective records passed local saved-score reconstruction and row/split/sample checks. Peak sampled GPU use was 99%, memory 2899 MiB. Final v2 LR log had zero line-search warnings. Three representative GPU model reloads at the controlled batch size reproduced exact saved scores. GPU runtime was stopped after all outputs/environment records were downloaded. Detailed timing/quality comparisons and limitations are in COLAB_GPU_RESULTS.md.

### Incorporation into the academic continuation

At the user's request, incorporated the GPU execution and 25k/100k budget comparison into PROPOSAL_CONTINUATION.md as secondary experimental findings and discussion. The section is generated from verified quality/timing records, with derived differences saved as training_budget_changes.csv.
RF recall changed by +0.00573297 percentage points while FPR changed by +1.26453312 percentage points. Scaled false-positive counts are illustrative equal-device rates, not pooled observations or alerts/day.
The report distinguishes computational speed from detection quality and discloses fixed source-selected settings, numerical revision, single device/seed timing scope, sklearn/cuML differences and excluded setup/transfer time. No universal speedup, causal GPU effect or significance claim is made. The original DOCX proposal is preserved.

## 29 October 2026 — aligned external CPU/Colab pilot completed

User authorised mapping new external data to the existing test contract before CPU and Colab tests. Seven full captures and 4,669,610 rows were retained. The legacy 115-feature adapter was reconstructed with the author's paired OS Scan packet/features: first 1,000 packets for development, next 20,000 held out; zero mismatches at rtol/atol 1e-5. Pinned AfterImage primitives, commit and licence are retained. Scalar H, channel/socket pair scopes, standard deviation, magnitude/radius order, original frame size and zero-origin jitter were reconciled. This is a bounded numerical contract check, not universal protocol validation or a reconstruction of the original N-BaIoT PCAP. Zero-origin jitter may encode capture-epoch transients; it was disclosed rather than changed after scores.

Before external scores, selected the first lexicographic source fold device_1, three seeds and LR/RF/IF, reusing nine frozen models per backend. Seven targets give 63 CPU + 63 GPU conditions, not all nine source folds. No estimator fitting, target scaling, model selection or threshold recalibration. CPU uses native float64; GPU transport is float32 with the original LR bundle's float64 computation. Different sklearn/cuML source fits preclude a pure causal hardware comparison.

Packet labels were aligned with bidirectional tuple/time intervals. Additional flow packet-support QA after preliminary CPU inference found oversubscription; all labels in affected flows were made unknown without consulting predictions (Hue32, Torii18,190, Mirai15,131 packets). Original labels/scores remain archived; CPU final metrics were reconstructed from unchanged scores and GPU used final labels from its first run. This chronology and the conditional denominators are explicit. Torii 45.89% and Mirai 68.77% label coverage particularly limit whole-capture inference. Unknown labels are never silently benign; all rows remain in state history and saved scores.

All126 final records passed independent saved-score metric reconstruction at1e-12, original threshold/label/row checks and native GPU module/output checks. All63 GPU first matching batches reproduced saved scores after model reload with maximum error0. Treelite version warnings remain recorded. Original float64 exact-vector comparison found zero source matches among4,669,610 target rows; no target deletion or source refit. Near duplicates and extraction lineage are not ruled out. Source-model/feature/metadata/prediction hashes and transfer archive checks are sealed in reports/external_eval/evidence_manifest.json.

RF benign Echo FPR CPU96.47%/GPU96.70%, Kitsune Fuzzing/OS Scan FPR approximately100%, and Mirai FPR86.19%/86.30% show poor transfer of the frozen operating point. Hakai RF is comparatively better (CPU recall81.88%/FPR7.00%; GPU73.53%/0.98%), so no uniform failure mechanism or universal winner is claimed. Mirai high attack prevalence and incomplete labels constrain AP interpretation. High recall with near-total false alarms is not useful detection. Outcomes narrow internal benchmark claims and support external-validity discussion; they do not prove physical device similarity, a unique leakage cause or operational readiness.

EXTERNAL_EVALUATION_RESULTS.md, academic continuation section4.3, limitations, interim validity review and the eighth dashboard tab are updated. Academic regeneration is idempotent, populated dashboard AppTest passed, six existing research tests passed. Final academic formatting/presentation and full RQ5 engineering remain open. All scores/logs were downloaded and SHA-verified before cyber-audit-external was stopped; active assignments0, usage0.00/hr. Credentials remained private.

Further tuning would treat these now-observed captures as development evidence and require an unused external test for a new blind claim. Extending the frozen evaluation to the other eight source folds is a separate next scope; it was not silently claimed complete here.


## 29 October 2026 — external benign threshold adaptation registered

User authorised only the first proposed step tonight; mixed-data estimator training is deferred. Before calculating adapted outcomes, config/external_threshold_adaptation_v1.json records two separate benign calibration scenarios: Hue-only and Echo-only. Evaluate each on the other six complete captures, never on its own calibration capture. Reuse fixed source-fold1 CPU/GPU scores; higher99th percentile and strict >, no fit or inference. Both scenarios are reported without choosing the winner. Original external results are already known, so this is exploratory labelled adaptation, not a blind independent test. Other-capture/device calibration need not represent the target device. Preserve baseline models, thresholds, scores and labels. Expected36 thresholds and216 paired conditions. No GPU allocation is needed for score-based metrics.

### 29 October 2026 — threshold adaptation observed completion

All36 thresholds and216 paired conditions passed sorted higher99th-percentile reconstruction, capture exclusion, independent confusion/recall/FPR checks and126 input score SHA-256 checks. No model fit/inference or Colab allocation occurred. Original source-only conditions remain unchanged. Higher99 and strict > were not adjusted after these outcomes. Both Hue and Echo scenarios are retained; no winner selection.

Echo-only calibration reduced RF equal-capture mean FPR CPU53.06%→9.54% and GPU51.08%→13.74%, while attack-bearing-capture mean recall fell CPU81.72%→30.30% and GPU75.69%→34.11%. Hakai/Torii recall became0% for both; Fuzzing recall became approximately0.03%/0.12%. Hue-only calibration gave smaller RF FPR changes (CPU67.49%→63.16%, GPU65.82%→62.65%) with recall losses (81.72%→59.04%,75.69%→55.66%). The two scenarios omit different benign tests; their macro panels are not identical. Recall averages five attack-bearing captures, FPR six captures. All per-capture/model/seed outputs are retained, including label-coverage limits.

Threshold-only transfer did not achieve balanced external detection in this bounded cross-device/capture pilot. This does not prove every same-device normal calibration fails or identify a unique causal source. AP/ROC ranking cannot change with threshold-only adaptation. Report THRESHOLD_ADAPTATION_RESULTS.md and academic section4.4 distinguish labelled exploratory adaptation from the original frozen source-only test. Dashboard updated, academic regeneration idempotent and eight-tab AppTest passed; existing six research-boundary tests passed. Mixed-data GPU-native training is explicitly deferred per the user's instruction; next work is a grouped split/equal-budget protocol, with unused external data needed for a new blind claim.

## 29 October 2026 — independent mixed-data GPU experiment registered

User explicitly authorised beginning mixed-data training now and preserving all old trained states as an independent experimental study. Registered config/mixed_experiment_v1.json before new fits/outcomes. New directories artifacts/mixed_experiment_v1 and reports/mixed_experiment_v1 only; SHA256 snapshot of every existing file in core/gpu_extension/robustness/external CPU/GPU/threshold artifacts recorded before preparation. Original documents, models and thresholds are not training outputs.

Bounded pilot: source fold1, seeds17/42/2026, LR/RF/IF;18 new GPU fits in two fixed capture-disjoint scenarios. Total25k fitting rows/model, dataset-family quotas8334 N-BaIoT/8333 IoT-23/8333 Kitsune. LR/RF same rows and approximately balanced classes within family; IF all benign. Source original C/depth reused without new tuning. A fits Hue/Hakai/Fuzzing, calibrates Echo, tests Torii/Mirai/OS Scan. B fits Echo/Mirai/OS Scan, calibrates Hue, tests Hakai/Torii/Fuzzing. Both also test held-out original device1; source device2 is normal calibration, devices3..9 fit. Calibration only uses separate source normal or equal-count source+external normal; both reported without test-driven choice. Calibration capped10k/domain, equal counts. Fixed uniform up-to100k test sample/capture seed2701, unknown rows retained then excluded only from metric denominators. Subset limitation and partial labels disclosed.

Compare each mixed fit with the unchanged nine frozen25k GPU source models on the identical test subsets. Two threshold policies for mixed fits distinguish source calibration from additional normal-domain access;216 total condition records expected. Original float64 hashes block fitting matches to full calibration/test captures and source devices1/2; calibration matches to full tests excluded; test subset rows preserved. No claim of blind independent external validation: earlier scores/domains were already observed. Device/capture grouping and artefact/label dependence remain limitations. No CPU estimator fallback. New isolated Colab session cyber-audit-mixed-v1; stop after all outputs secured and verify old artifact hashes unchanged.


### Mixed v1 observed completion and preservation

All18 new GPU fits,216 condition metric reconstructions at1e-12 and18 matching-batch model reload checks passed (maximum score error0). Independent original-row label/uniform sample/group role/full-capture exact-hash checks passed. All3,271 previously recorded artifact files remain byte/SHA-identical. New models are only under artifacts/mixed_experiment_v1/gpu; old trained states and original main academic results are retained. First new fit was initially blocked by a missing seed argument, corrected without changing scientific settings; original error log preserved. Final log has no LR convergence/line-search/Traceback matches, while reference Treelite compatibility warnings remain. Existing six method tests passed.

External RF recall/FPR panel A: reference68.35%/65.77%, mixed source-only59.04%/47.37%, mixed pooled34.24%/6.59%. Panel B:68.19%/37.30%,29.46%/4.63%,16.01%/3.52%. RF external AP declined0.74448→0.63609(A),0.71780→0.67596(B). LR AP improved but fixed-threshold utility did not automatically improve. RF retained near99.99%/99.98% recall on the original-device1 sampled test under source-only calibration, FPR0.47%/0.86%, compared with frozen reference near100%/0.52%. No nine-device retention claim. Mixed total budget25k reduces original-family share to8334; different normal calibration size and reused source-selected parameters preclude a pure causal training-composition claim. The two benign-only external captures serve fit/cal roles; unseen benign-only-device transfer is untested. Existing partial-label/legacy-feature and previously observed-domain limits remain. No result-driven model/settings/threshold selection after v1.

Separate results/readme, full tables, plot and importable local Colab notebook prepared. Notebook was not automatically saved to Drive. All42,846,853byte results downloaded and SHA-verified before runtime stopped; server has0 active assignments and0.00 units/hour. New v1 remains experimental. Further changes require a fresh grouped development/test design; these observed panels cannot become a new blind external test.

## 29 October 2026 — evidence-linked reporting and academic claim boundary

At the user's request, consolidate all completed experiment families into a separate revised proposal, a Turkish general report and a visual project presentation. Preserve the original proposal and every trained state; this is reporting only, with no new fit or inference. Keep E1 primary CPU results distinct from post-core GPU/robustness, frozen external evaluation, labelled threshold adaptation and isolated mixed-data training. Do not aggregate condition records as independent replications or fitted models.

Use one numbered 15-source bibliography across outputs. A targeted primary-source search strengthens device/group-disjoint evaluation, cross-dataset transfer, calibration adaptation, multi-source learning, metric interpretation, XAI consistency and audit evidence lineage. Explicitly separate full-text inspection, indexed methods and abstract/metadata access. Do not claim a systematic review, first method, cross-paper numerical superiority, causal explanation, prospective zero-day performance or financial-institution effectiveness. NIST RMF is conceptual vocabulary, not certification. Author preprint/final metadata and IoT-23 citation/local-version distinctions remain disclosed.

Represent the observed RF–LR AP difference descriptively, without row-wise p-values. Preserve negative external and adaptation/mixed operating-point findings: fewer false alarms accompanied lower attack recall. Source-selected versus alternate calibration/fit composition, different normal calibration sizes, finite external label support and previously observed targets constrain causal and blind-test claims. Full RQ5 workload, a clean reproduction and fresh unused-domain evidence remain open.

Delivery: deliverables/2026-10-29 contains two DOCX documents (11 and16 pages) and a14-slide PPTX. All27 Word-rendered pages and14 native PowerPoint-rendered slides were visually reviewed. PPTX has9 editable native charts,4 native tables,14 speaker notes and9 literal embedded data workbooks. Original proposal SHA256 remains3a062906beb0cb8e70ee606381a3000c7fd2d832548a551a788b39656cf58d27. Structural/reference/hash checks and presentation package/layout/chart-data/import checks passed; records are in reports/research_delivery. Institutional formatting/advisor/ethics or exemption confirmation is not asserted by this reporting completion.
