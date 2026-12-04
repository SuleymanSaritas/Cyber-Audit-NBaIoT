import json,shutil,tarfile
import numpy as np
import pandas as pd
from cyber_audit.common import ROOT,REPORTS,ARTIFACTS,save_json,digest
gatefile=REPORTS/'external_data/alignment_verification.json';gate=json.loads(gatefile.read_text());corrections=[]
assert not (REPORTS/'external_data/label_support_corrections.json').exists(), 'One-time v2 migration already recorded. Preserve original backups; use a new version for further changes.'
for r in gate['records']:
    if not r['capture_id'].startswith('iot23_'):continue
    folder=ROOT/'data/external_aligned'/r['capture_id'];capture=r['capture_id'][6:]
    p=folder/'metadata.parquet';meta=pd.read_parquet(p)
    native=pd.read_parquet(ROOT/'data/external/iot23_v2'/capture/'native_features.parquet')
    count=meta[meta.unique_flow_id>=0].groupby('unique_flow_id').size();expected=(native.orig_pkts+native.resp_pkts).fillna(0).to_numpy()
    bad=count.index[count.to_numpy()>expected[count.index.to_numpy()]]
    quarantine=meta.unique_flow_id.isin(bad)
    shutil.copy2(p,folder/'metadata_before_support_check.parquet')
    meta['candidate_flow_id']=meta.unique_flow_id;meta.loc[quarantine,['binary_target','unique_flow_id']]=-1;meta.to_parquet(p,index=False)
    corrections.append({'capture':capture,'oversubscribed_flows':len(bad),'quarantined_packets':int(quarantine.sum()),'reason':'all packets in oversubscribed flow intervals removed from metric labels, feature history preserved; not prediction-driven'})
    r['known']=int((meta.binary_target>=0).sum());r['unknown']=int((meta.binary_target<0).sum());r['label_support_quarantined_packets']=int(quarantine.sum());r['labels']={str(k):int(v) for k,v in meta.binary_target.value_counts().items()}
gate['label_support_corrections']=corrections;save_json(gatefile,gate)
old=ROOT/'config/external_eval_v1.json';profile=json.loads(old.read_text());profile.update(version=2,status='label_support_correction_after_preliminary_cpu_inference_before_final_evaluation',previous_profile_sha256=digest(old),label_support_policy='entire oversubscribed flow intervals become unknown; predictions/features untouched; final metrics reconstructed')
save_json(ROOT/'config/external_eval_v2.json',profile)
base=ARTIFACTS/'external_transfer'
with tarfile.open(base/'label_patch.tar','w') as tar:
    tar.add(ROOT/'config/external_eval_v2.json',arcname='profile.json');tar.add(gatefile,arcname='alignment_verification.json')
    for r in gate['records']:
        tar.add(ROOT/'data/external_aligned'/r['capture_id']/'metadata.parquet',arcname='data/'+r['capture_id']+'/metadata.parquet')
manifest=json.loads((base/'manifest.json').read_text());manifest['label_patch_sha256']=digest(base/'label_patch.tar');save_json(base/'manifest_v2.json',manifest)
save_json(REPORTS/'external_data/label_support_corrections.json',{'corrections':corrections,'feature_files_unchanged':True,'predictions_not_used_for_correction':True})
print(corrections)
