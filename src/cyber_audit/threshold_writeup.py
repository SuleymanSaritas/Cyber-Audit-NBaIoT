"""Verified threshold-only adaptation discussion; preserve the source-only experiment."""
import json
import pandas as pd
from .common import REPORTS
def insert_threshold_findings(text):
    folder=REPORTS/'threshold_adaptation'
    if not (folder/'verification.json').exists():return text
    v=json.loads((folder/'verification.json').read_text());assert v['status']=='passed' and v['paired_conditions']==216
    f=pd.read_csv(folder/'descriptive_macro.csv')
    lines=['<!-- ACADEMIC_THRESHOLD_BEGIN -->','## 4.4 Exploratory adaptation using separate benign captures','',
    'After observing the original external results, we specified two threshold-only adaptation scenarios: Hue-only benign calibration and Echo-only benign calibration. Each was evaluated on the other six full captures; a calibration capture never served as test in its own scenario. The original source models, transforms and scores stayed fixed. No new model training or inference was performed. There were 36 thresholds and 216 paired conditions, independently checked by sorted quantiles and confusion matrices.',
    '', 'The empirical higher 99th percentile and strict greater-than rule were retained. Known benign calibration labels were used, making this an explicitly labelled adaptation setting rather than the original source-only experiment. Unknown labels were excluded. This is cross-capture/device adaptation: calibration normality need not represent an evaluation device. Captures/seeds are dependent, and the already observed data do not constitute a new blind external test.',
    '', '| Benign calibration | Backend | Model | Baseline recall (%) | Adapted recall (%) | Baseline FPR (%) | Adapted FPR (%) |','|---|---|---|---:|---:|---:|---:|']
    for r in f.itertuples():
        cal='Hue' if r.calibration_capture.endswith('4-1') else 'Echo'
        lines.append(f'| {cal} | {r.backend} | {r.model.upper()} | {100*r.baseline_recall:.2f} | {100*r.adapted_recall:.2f} | {100*r.baseline_fpr:.2f} | {100*r.adapted_fpr:.2f} |')
    lines+=['', 'Values are descriptive equal-capture means: FPR over six captures and recall over the five containing known attacks. The two calibration scenarios omit different benign tests, so their means are different panels. AP and ROC ranking are unchanged by threshold adjustment. A reduced FPR accompanied by lost attack recall is not a solved detector. Bounded scores and ties can put the conservative percentile at the score ceiling, suppressing all strict-greater-than alerts.',
    '', 'Packet-label coverage and feature-contract limitations from section 4.3 still apply. Neither normal-capture threshold alone guarantees portability; multi-dataset retraining remains separate, unexecuted work. Full per-capture findings are in THRESHOLD_ADAPTATION_RESULTS.md and reports/threshold_adaptation/capture_means.csv.', '<!-- ACADEMIC_THRESHOLD_END -->','']
    return text.replace('## Chapter 5: Interpretation and remaining work','\n'.join(lines)+'\n## Chapter 5: Interpretation and remaining work',1)
