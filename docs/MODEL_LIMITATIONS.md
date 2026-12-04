# Model and evidence limitations

Updated 29 October 2026. This applies to the verified CPU core, GPU budget extension, 468-record robustness extension and 126-record external pilot. It is not a deployment approval.

## Internal and construct validity

- AP measures ranking under the specified class composition. It neither verifies calibrated probabilities nor guarantees recall/FPR at a transferred source threshold. “Calibration” here means benign-score threshold estimation.
- Source empirical quantiles control observed calibration behaviour, not arbitrary future or target-device distributions. Per-device errors can be much worse than macro means.
- Exact feature-vector exclusion is implemented and disclosed, including test-feature hash access. It is not literal zero feature inspection and does not eliminate near duplicates, shared extraction artefacts or correlated windows.
- IF receives benign-only training information. Comparing its score directly with supervised LR/RF does not isolate algorithmic superiority under equal labels.
- RF SHAP is path-dependent with implicit training leaf counts. Reconstruction checks establish numerical consistency, not causal correctness. A rejected interventional calculation is retained in the method history. Uniform 128-row explanations do not characterise every failure mode.

## Statistical validity

- Nine devices from one collection framework and overlapping source training sets are the main evidence units. Millions of records and hundreds of condition records do not create independent environments.
- Three seeds assess some training variability, not network diversity. Random-row per-device records share samples/settings and are not independent training replications.
- Findings are descriptive. No row-wise significance tests or universal RF advantage is claimed. Source-selected versus fixed-setting family comparisons are not a pure causal ablation.

## External validity

- A later threshold-only adaptation pilot reuses frozen scores with separate Hue-only and Echo-only benign calibration. Its36 thresholds/216 paired conditions do not replace the source-only results. It accesses external benign labels after previous results were observed and tests different captures/devices. FPR reductions can accompany severe attack-recall loss. No same-device calibration guarantee or new blind external validation is established; see THRESHOLD_ADAPTATION_RESULTS.md.

- Device transfer, withheld-family transfer and independently collected-network transfer are different claims. Family hold-out is not evidence of prospective zero-day detection.
- Attack vectors are highly shared across devices in the accepted local data; only three benign unique vectors are shared. This does not establish the source of the commonality or hardware equivalence.
- The external pilot covers one preselected source fold, three seeds and seven complete captures, using frozen CPU/GPU models. It does not cover all nine source folds. Kitsune shares research/extractor lineage; IoT-23 offers stronger collector independence but has capture/device/class and label-granularity limitations. Very high external FPR limits any deployment claim.
- Compatibility was checked with 20,000 held-out paired packets and all 115 features after a 1,000-packet development fixture. This reconstructs a legacy measurement definition, not every protocol or the unavailable original N-BaIoT PCAP. Zero-origin jitter can retain capture-epoch transients.
- IoT-23 metrics use only flow-support-checked known labels; all packets remain in feature history and scores. Torii coverage is 45.89%, Mirai 68.77%. Quarantine of oversubscribed flows occurred after preliminary CPU inference; final CPU metrics were reconstructed and GPU used final labels from its first inference. Predictions did not determine label corrections.
- No employer/bank data, live monitoring, temporal-drift study, alerts/day, deployment robustness or regulatory certification is evidenced.

## Computational validity

- GPU/CPU estimators are different implementations. Single-hardware workflow ratios do not isolate pure hardware speedup.
- Eighteen representative GPU model reload checks use matching 50k batches; other batch sizes/models are not all independently reloaded. Treelite compatibility warnings remain in logs.
- A fresh-machine complete reproduction and full RQ5 engineering workload remain outstanding. Original source documents and primary protocol are preserved.
