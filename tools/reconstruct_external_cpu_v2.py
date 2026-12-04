import json
import numpy as np
import pandas as pd
from cyber_audit.common import ROOT,ARTIFACTS,REPORTS,save_json,digest
from cyber_audit.models import metrics
assert json.loads((REPORTS/'external_data/alignment_independent_checks.json').read_text())['status']=='passed'
ph=digest(ROOT/'config/external_eval_v2.json');n=0
for p in sorted((ARTIFACTS/'external_cpu').glob('*/seed_*/*/result.json')):
    r=json.loads(p.read_text());folder=ROOT/'data/external_aligned'/r['capture_id'];meta=pd.read_parquet(folder/'metadata.parquet');y=meta.binary_target.to_numpy();known=y>=0
    with np.load(p.parent/'predictions.npz') as pred:ss=pred['score']
    m=metrics(y[known],ss[known],r['threshold']);r.update(m,profile_sha256=ph,unknown_rows=int((~known).sum()),label_revision='support-checked v2; original inference scores unchanged')
    out=ARTIFACTS/'external_cpu_v2'/p.parent.relative_to(ARTIFACTS/'external_cpu');out.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(out/'predictions.npz',score=ss,y=y);save_json(out/'result.json',r);n+=1
assert n==63;save_json(REPORTS/'external_data/cpu_v2_completion.json',{'complete':True,'records':n,'profile_sha256':ph,'new_estimator_fits':0,'new_model_predictions_for_label_revision':0});print('CPU_V2_COMPLETE',n)
