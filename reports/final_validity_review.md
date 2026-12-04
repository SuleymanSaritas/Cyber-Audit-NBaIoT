# Scientific validity review — interim, not final submission clearance

29 October 2026 update. Reviewed recorded protocols, observed core/robustness summaries, local explanation checks, the external pilot and current literature positioning. No new estimator training or model selection was performed for this review.

## Supported claims

1. The CPU core has 81 verified conditions; the later robustness extension has 468 verified records, 156 matched supervised pairs and 18 representative reload checks.
2. Within-benchmark represented-attack ranking is high; threshold portability is uneven. RF Gafgyt-held-out Samsung AP≈0.9986 with recall≈33.16% demonstrates why ranking and an operating point must be discussed separately.
3. Exact cross-device commonality is concentrated in attack vectors. This is a property of the accepted local input, not proof of causal leakage in already hash-separated fits.
4. The academic continuation now identifies post-core exploratory decisions and maps observed evidence to RQ1–RQ5, retaining incomplete RQ5 work.

## Closed or bounded reporting issues

- Stale wording that described completed random-row/SHAP/ablation work as future work is replaced in the continuation generator.
- Closely related cross-device, family-hold-out/calibration and harmonisation studies are identified. “First” and universal-superiority claims are not justified.
- Calibration-device changes also change fitting devices/model selection; family comparisons use different selection policies. These confounders are disclosed rather than assigned causal effects.
- RF explanation reconstruction is checked, but source background semantics and noncausal limits are explicit. IF deviations are not called SHAP.

## Open gates before external claims or final academic closure

| Gate | Status | Required evidence |
|---|---|---|
| 115-feature semantic mapping | Passed for bounded legacy contract | 20,000 held-out paired packets × 115 features within rtol/atol 1e-5; not universal protocol coverage |
| IoT-23 packet-to-flow label mapping | Bounded, conditional labels | Tuple/time and packet-support checks passed; Torii/Mirai coverage loss disclosed; not manual packet ground truth |
| Independent-domain model results | 126 records verified | One preselected source fold × three seeds × three models × seven captures × two backends; fixed source thresholds, saved-score reconstruction 1e-12 |
| Closest-work full-text access | Partial | Publisher methods excerpts available for several 2023/2026 studies; direct 429/403 recorded |
| Full RQ5 workload and fresh-machine run | Open | Engineering matrix and controlled reproduction |
| Institutional final report requirements | Unconfirmed | User/institution format; not treated as a blocker to current research |

The external pilot is complete within the stated scope. Its high FPR results restrict the interpretation of internal benchmark success; they do not establish the cause of the domain gap. Final academic submission and operational deployment readiness remain unestablished. See docs/EXTERNAL_EVALUATION_RESULTS.md, docs/MODEL_LIMITATIONS.md and docs/EXTERNAL_DATASET_PLAN.md.
