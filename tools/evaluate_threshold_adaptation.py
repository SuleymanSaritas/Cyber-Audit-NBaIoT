"""Frozen-score threshold adaptation. No estimator loading, inference or fitting."""
import json
import numpy as np
import pandas as pd
from cyber_audit.common import ROOT,REPORTS,ARTIFACTS,digest,save_json
from cyber_audit.models import threshold

profile=ROOT/'config/external_threshold_adaptation_v1.json'
cfg=json.loads(profile.read_text());ph=digest(profile)
assert json.loads((REPORTS/'external_eval/verification.json').read_text())['status']=='passed'
out=ARTIFACTS/'threshold_adaptation';out.mkdir(exist_ok=True)
rows=[];cuts=[];inputs={}
def operating(y,s,c):
    pred=s>c
    tn=int(np.sum((y==0)&~pred));fp=int(np.sum((y==0)&pred))
    fn=int(np.sum((y==1)&~pred));tp=int(np.sum((y==1)&pred))
    return dict(tn=tn,fp=fp,fn=fn,tp=tp,recall=tp/(tp+fn) if tp+fn else None,fpr=fp/(fp+tn) if fp+tn else None)
for backend,base in [('cpu',ARTIFACTS/'external_cpu_v2'),('gpu',ARTIFACTS/'external_gpu')]:
    for seed in cfg['seeds']:
        for kind in cfg['models']:
            data={}
            for path in sorted(base.glob(f'*/seed_{seed}/{kind}/result.json')):
                r=json.loads(path.read_text());capture=r['capture_id'];pred=path.parent/'predictions.npz'
                with np.load(pred) as p:y=p['y'];s=p['score']
                meta=ROOT/'data/external_aligned'/capture/'metadata.parquet'
                assert np.array_equal(y,pd.read_parquet(meta,columns=['binary_target']).binary_target.to_numpy())
                assert np.isfinite(s).all() and len(s)==len(y)
                inputs[str(pred.relative_to(ROOT))]=digest(pred)
                data[capture]=(r,y,s,pred)
            assert len(data)==7
            for cal in cfg['calibration_captures']:
                cr,cy,cs,cp=data[cal];assert not np.any(cy==1)
                accepted=cy==0;cut=threshold(cs[accepted],cfg['quantile'])
                record=dict(backend=backend,seed=seed,model=kind,calibration_capture=cal,threshold=cut,source_threshold=cr['threshold'],calibration_rows=int(accepted.sum()),unknown_calibration_rows=int((cy<0).sum()),calibration_fpr=float(np.mean(cs[accepted]>cut)),calibration_max_score=float(np.max(cs[accepted])),ties_at_cut=int(np.sum(cs[accepted]==cut)),profile_sha256=ph,score_reference=str(cp.relative_to(ROOT)))
                cuts.append(record)
                for cap,(r,y,s,pred) in data.items():
                    if cap==cal:continue
                    known=y>=0;yy=y[known];ss=s[known]
                    old=operating(yy,ss,r['threshold']);new=operating(yy,ss,cut)
                    for key,v in old.items():
                        assert (v is None and r[key] is None) or abs(v-r[key])<1e-12
                    item=dict(backend=backend,seed=seed,model=kind,calibration_capture=cal,evaluation_capture=cap,known_rows=len(yy),unknown_rows=int((~known).sum()),scored_rows=len(y),label_coverage=float(known.mean()),ap=r['ap'],source_threshold=r['threshold'],adapted_threshold=cut,score_reference=str(pred.relative_to(ROOT)),profile_sha256=ph)
                    item.update({f'baseline_{k}':v for k,v in old.items()});item.update({f'adapted_{k}':v for k,v in new.items()})
                    rows.append(item)
            print('THRESHOLD_ADAPTATION_DONE',backend,seed,kind,flush=True)
assert len(rows)==216 and len(cuts)==36
save_json(out/'thresholds.json',cuts);save_json(out/'conditions.json',rows)
save_json(out/'input_manifest.json',{'profile_sha256':ph,'score_files':inputs})
print('THRESHOLD_ADAPTATION_COMPLETE',len(rows))
