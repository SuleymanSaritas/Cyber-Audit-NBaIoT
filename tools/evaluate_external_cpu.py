import json,time
import numpy as np
import pandas as pd
import joblib
from cyber_audit.common import ROOT,REPORTS,ARTIFACTS,save_json,digest
from cyber_audit.models import scores,metrics
profile=ROOT/'config/external_eval_v1.json';ph=digest(profile)
assert json.loads((REPORTS/'external_data/alignment_verification.json').read_text())['status']=='passed'
records=[]
for folder in sorted((ROOT/'data/external_aligned').iterdir()):
    if not folder.is_dir():continue
    frame=pd.read_parquet(folder/'features.parquet');x=frame.to_numpy();meta=pd.read_parquet(folder/'metadata.parquet');y=meta.binary_target.to_numpy();known=y>=0
    assert len(x)==len(y) and x.shape[1]==115 and np.isfinite(x).all()
    for seed in [17,42,2026]:
        for kind in ['lr','rf','if']:
            source=ARTIFACTS/'core/device_1'/f'seed_{seed}'/kind
            sr=json.loads((source/'result.json').read_text());model=joblib.load(source/'model.joblib')
            out=ARTIFACTS/'external_cpu'/folder.name/f'seed_{seed}'/kind;out.mkdir(parents=True,exist_ok=True)
            if (out/'result.json').exists():
                r=json.loads((out/'result.json').read_text());assert r['profile_sha256']==ph;records.append(r);continue
            start=time.perf_counter();ss=np.concatenate([scores(model,kind,x[i:i+50000]) for i in range(0,len(x),50000)]);seconds=time.perf_counter()-start
            m=metrics(y[known],ss[known],sr['threshold']);m.update(backend='cpu',capture_id=folder.name,source_fold=1,seed=seed,model=kind,scored_rows=len(y),unknown_rows=int((~known).sum()),predict_seconds=seconds,profile_sha256=ph,source_model_sha256=digest(source/'model.joblib'),target_features_sha256=digest(folder/'features.parquet'))
            np.savez_compressed(out/'predictions.npz',score=ss,y=y)
            save_json(out/'result.json',m);records.append(m);print('CPU_EXTERNAL_DONE',folder.name,seed,kind,m['ap'],m['recall'],m['fpr'],flush=True)
    del x,frame
assert len(records)==63
save_json(REPORTS/'external_data/cpu_completion.json',{'complete':True,'records':63,'profile_sha256':ph,'new_estimator_fits':0})
print('CPU_EXTERNAL_COMPLETE',flush=True)
