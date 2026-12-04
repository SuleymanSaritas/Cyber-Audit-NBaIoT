"""Generate evidence-linked academic discussion without changing experiment results."""
import json,re
from .common import ROOT,REPORTS
import pandas as pd

def strengthen_continuation(text):
    folder=REPORTS/'robustness'
    if not (folder/'gpu_verification.json').exists(): return text
    verification=json.loads((folder/'gpu_verification.json').read_text())
    assert verification['status']=='passed' and verification['verified_records']==468
    # Idempotent blocks survive report regeneration through report.py.
    text=re.sub(r'<!-- ACADEMIC_[A-Z]+_BEGIN -->.*?<!-- ACADEMIC_[A-Z]+_END -->\n?', '',text,flags=re.S)
    f=pd.read_csv(folder/'comparison.csv')
    def val(variant,model,key):return float(f[(f.variant==variant)&(f.model==model)][key].iloc[0])
    lines=['<!-- ACADEMIC_FINDINGS_BEGIN -->','## 4.2 Robustness, attack coverage and operating-point transfer','',
    'A separate GPU extension produced 468 condition records after the primary results were known. Its configuration, model objects, fitting identities, calibration scores and test scores are retained. All records passed local metric reconstruction at tolerance 1e-12; 156 LR/RF pairs shared fitting, calibration and test identities. These secondary results do not replace the frozen CPU experiment.',
    '', '| GPU condition | Model | AP | Attack recall (%) | Benign FPR (%) |','|---|---|---:|---:|---:|']
    for variant in ['gpu_baseline','alternate_calibration','no_longest','holdout_gafgyt','holdout_mirai','random_row','retain_overlap']:
        for kind in ['lr','rf','if']:
            lines.append(f'| {variant} | {kind.upper()} | {val(variant,kind,"ap"):.6f} | {100*val(variant,kind,"recall"):.3f} | {100*val(variant,kind,"fpr"):.3f} |')
    lines+=['','Seeds are averaged within device before equal-device aggregation. The Mirai hold-out covers seven devices with Mirai records; Gafgyt covers nine. Family tests contain benign records and the withheld family, whereas random-row tests contain a preserved random subset of each device. These are different evaluation populations.',
    '', 'Family-held-out LR/RF use fixed C=0.1 and depth=12, excluding the held-out family from parameter selection. The reference uses previously source-selected settings; therefore, even matched-family comparisons do not isolate a causal family-removal effect. Alternate calibration changes the fitting-device set and uses new source-only inner selection, so its effect cannot be attributed to the threshold device alone.',
    '', 'The random-row reference begins with a seeded 60/20/20 allocation and removes fitting/calibration exact overlaps while preserving test rows. Its pooled benign calibration and fixed settings also differ from the unseen-device protocol. The nine per-device entries for a seed/model do not represent independent model replications.',
    '', '<!-- ACADEMIC_FINDINGS_END -->','']
    findings='\n'.join(lines)
    text=text.replace('## Chapter 5: Interpretation and remaining work',findings+'\n## Chapter 5: Interpretation and remaining work',1)
    stale=('The random-row reference, alternative-device calibration, longest-decay ablation, '
           'overlap-retained reference, common-subtype analysis, SHAP explanation stability '
           'and full engineering workload comparisons remain separate follow-up work.')
    text=text.replace(stale,'The random-row reference, alternative-device calibration, longest-decay ablation, overlap-retained reference, common-subtype analysis and explanation-stability analyses now have verified secondary outputs. Full engineering workload scaling (RQ5), independent-domain evaluation and final document/presentation completion remain separate work.')
    rf7=pd.read_csv(folder/'gpu_device_means.csv')
    worst=rf7[(rf7.variant=='alternate_calibration')&(rf7.model=='rf')].sort_values('fpr').iloc[-1]
    samsung=rf7[(rf7.variant=='holdout_gafgyt')&(rf7.model=='rf')&(rf7.device_id==7)].iloc[0]
    synthesis=f'''<!-- ACADEMIC_DISCUSSION_BEGIN -->
## Scholarly interpretation and research-question synthesis

### Ranking quality and operating-point validity are separate findings

The central result is that ranking discrimination can remain high while a source-calibrated decision rule transfers poorly. In the Gafgyt-held-out Samsung condition, RF AP was {samsung.ap:.6f}, yet attack recall was only {100*samsung.recall:.2f}%. This combination is consistent with poor portability of the chosen operating point; it must not be described solely as failure to rank unfamiliar attacks. AP does not assess probability calibration and does not guarantee recall or FPR at the selected threshold. The term “calibration” in this project refers to empirical threshold selection from benign scores, not probability recalibration.

Average errors also conceal concentration: alternate-calibration RF mean FPR was {100*val('alternate_calibration','rf','fpr'):.2f}%, but device {int(worst.device_id)} reached {100*worst.fpr:.2f}%. Thus per-device tables and worst-device errors are necessary complements to the macro mean. Source-quantile sensitivity remains descriptive; no threshold is selected from the test results.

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

External datasets have been selected for a separate pilot, but downloading or converting them is not external validation. Before model scoring, the feature definition, ordering, units, decay implementation, capture-state resets and packet-label alignment must pass a schema gate. Existing source preprocessing, models and thresholds remain fixed for the primary external test. Any use of target data for fitting, alignment or threshold selection creates a separate adaptation condition. Unknown/ambiguous labels remain explicit rather than being silently converted to benign. The independent-domain outcomes are currently unobserved.

### References and access scope

1. Catillo, Pecchia & Villano (2023), *A Deep Learning Method for Lightweight and Cross-Device IoT Botnet Detection*. DOI: [10.3390/app13020837](https://doi.org/10.3390/app13020837). Publisher-indexed methods inspected; direct full-text retrieval returned 429.
2. Cantone, Marrocco & Bria (2024), *Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study*. DOI: [10.1109/ACCESS.2024.3472907](https://doi.org/10.1109/ACCESS.2024.3472907). [Author preprint](https://arxiv.org/html/2402.10974v1) methods/results inspected; preprint wording is not assumed identical to the final publication.
3. Yue, Lu & Xie (2026), *Detecting Unseen IoT Attacks with Calibrated Dual Evidence Under Low False-Positive Budget*. DOI: [10.3390/e28091026](https://doi.org/10.3390/e28091026). Publisher-indexed design/calibration sections inspected; direct full-text returned 429. No independent reproduction of its results.
4. *A rule-based label harmonization framework for cross-dataset IoT intrusion detection* (2026). DOI: [10.1016/j.iot.2026.102030](https://doi.org/10.1016/j.iot.2026.102030). Publisher abstract/method overview only; direct full text returned 403.
5. Arp et al. (2022), *Dos and Don'ts of Machine Learning in Computer Security*. [USENIX proceedings](https://www.usenix.org/conference/usenixsecurity22/presentation/arp), pp. 3971–3988. Relevant primary-paper methods inspected.
6. Saito & Rehmsmeier (2015), *The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets*. DOI: [10.1371/journal.pone.0118432](https://doi.org/10.1371/journal.pone.0118432). Publisher theoretical/evaluation sections inspected.

This is a targeted literature update, not a completed systematic review. The original proposal and removed Appendix D remain unchanged.
<!-- ACADEMIC_DISCUSSION_END -->
'''
    text=text.rstrip()+'\n\n'+synthesis
    external=REPORTS/'external_eval'
    if (external/'verification.json').exists():
        v=json.loads((external/'verification.json').read_text())
        assert v['status']=='passed' and v['records']==126
        e=pd.read_csv(external/'capture_means.csv')
        text=text.replace('Full engineering workload scaling (RQ5), independent-domain evaluation and final document/presentation completion remain separate work.',
                          'A bounded independent-domain pilot now has verified outputs. Full engineering workload scaling (RQ5) and final document/presentation completion remain separate work.')
        start='External datasets have been selected for a separate pilot, but downloading or converting them is not external validation.'
        end='The independent-domain outcomes are currently unobserved.'
        a=text.find(start);b=text.find(end,a)
        if a>=0 and b>=0:
            text=text[:a]+('The external pilot is now complete for one preselected source fold, three seeds and three frozen models on seven complete captures (63 CPU and 63 GPU records). '
                'Feature alignment used the original paired Kitsune packet/feature data: 1,000 development packets and 20,000 subsequent held-out packets; all 115 features passed rtol/atol 1e-5. '
                'This supports the selected legacy measurement contract, not universal protocol coverage or independent reconstruction of the original N-BaIoT PCAP. '
                'No target-fitted transformation, model selection or threshold tuning was performed. Additional flow-support checks after preliminary CPU inference found ambiguous packet labels; '
                'all labels in oversubscribed flows were quarantined without using predictions. CPU metrics were reconstructed using final labels; GPU inference used final labels from its first run. '
                'Final metrics are conditional on the supported known-label subset, especially for Torii (45.89% coverage) and Mirai (68.77%). See EXTERNAL_EVALUATION_RESULTS.md for provenance and full tables.')+text[b+len(end):]
        lines=['<!-- ACADEMIC_EXTERNAL_BEGIN -->','## 4.3 Frozen-model external-domain pilot','',
               'Models from source fold device_1 were fixed before external scores were observed. The following RF values average three seeds within each capture; seeds are not independent networks. CPU and GPU use different frozen sklearn/cuML fits, so differences do not isolate hardware effects.','',
               '| Backend | Capture | AP | Attack recall (%) | Benign FPR (%) | Label coverage (%) |',
               '|---|---|---:|---:|---:|---:|']
        for r in e[e.model=='rf'].itertuples():
            ap='NA' if pd.isna(r.ap) else f'{r.ap:.4f}'
            rec='NA' if pd.isna(r.recall) else f'{100*r.recall:.2f}'
            lines.append(f'| {r.backend} | {r.capture_id} | {ap} | {rec} | {100*r.fpr:.2f} | {100*r.label_coverage:.2f} |')
        lines+=['', 'High attack recall accompanied by near-total benign false alarms is a failed transferred operating point. The external pilot therefore limits the scope of the near-saturated internal benchmark findings. '
                'It does not identify a single causal explanation: collection environment, attack/prevalence differences, legacy feature-state artefacts, source model and packet-label coverage all differ. '
                'The legacy zero-origin jitter definition can encode capture-epoch transients; this was reproduced for compatibility and disclosed rather than changed after scores were seen.', '',
                'Exact float64 vector comparison found zero target/source matches across all 4,669,610 target records. This does not rule out near duplicates, related extraction lineage or other dependence. '
                'All target records remain scored; unknown labels are excluded only from metric denominators. New estimator fits: zero. Evidence: reports/external_eval/verification.json and capture_means.csv.',
                '<!-- ACADEMIC_EXTERNAL_END -->','']
        text=text.replace('## Chapter 5: Interpretation and remaining work','\n'.join(lines)+'\n## Chapter 5: Interpretation and remaining work',1)
    from .threshold_writeup import insert_threshold_findings
    text=insert_threshold_findings(text)
    return re.sub(r'\n{3,}', '\n\n', text).rstrip()+'\n'

if __name__=='__main__':
    p=ROOT/'docs/PROPOSAL_CONTINUATION.md'
    p.write_text(strengthen_continuation(p.read_text(encoding='utf-8')),encoding='utf-8')
    print('ACADEMIC_CONTINUATION_UPDATED')
