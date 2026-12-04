"""Read-only data diagnostics and explanations of already fitted CPU reference models."""
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import shap
from cyber_audit.common import ROOT,CACHE,ARTIFACTS,REPORTS,save_json,digest
from cyber_audit.models import metrics

OUT=REPORTS/'robustness';OUT.mkdir(exist_ok=True)
inv=json.loads((CACHE/'complete.json').read_text())
ids=[d['device_id'] for d in inv['devices']]
a={d:{k:np.load(CACHE/str(d)/f'{k}.npy',mmap_mode='r') for k in ['hash','y','subtype','X']} for d in ids}
hashes=np.concatenate([a[d]['hash'] for d in ids]); ys=np.concatenate([a[d]['y'] for d in ids])
unique,inverse,counts=np.unique(hashes,return_inverse=True,return_counts=True)
low=np.ones(len(unique),dtype=np.int8);high=np.zeros(len(unique),dtype=np.int8)
np.minimum.at(low,inverse,ys);np.maximum.at(high,inverse,ys)
conflicts=int(np.sum(low!=high)); del low,high
rows=[];pairs=[];sets={}
for d in ids:
    sets[d]=np.unique(a[d]['hash'])
    for st in np.unique(a[d]['subtype']):
        ix=a[d]['subtype']==st; u=np.unique(a[d]['hash'][ix])
        rows.append({'device_id':d,'subtype':inv['subtypes'][int(st)],'rows':int(ix.sum()),'unique_vectors':len(u),'redundant_rows':int(ix.sum())-len(u)})
for d in ids:
    for e in ids:
        common=len(np.intersect1d(sets[d],sets[e],assume_unique=True))
        pairs.append({'device_a':d,'device_b':e,'shared_unique_vectors':common,'fraction_of_a_unique':common/len(sets[d]),'jaccard':common/(len(sets[d])+len(sets[e])-common)})
pd.DataFrame(rows).to_csv(OUT/'duplicates_by_subtype.csv',index=False)
pd.DataFrame(pairs).to_csv(OUT/'device_vector_overlap.csv',index=False)
save_json(OUT/'duplicate_audit.json',{'logical_rows':len(hashes),'unique_vectors':len(unique),'redundant_rows':int((counts-1).sum()),'binary_label_conflicting_vectors':conflicts,'source_inventory_sha256':digest(REPORTS/'data_inventory.json')})
print('DUPLICATES',conflicts,'binary-label conflicting vectors',flush=True)
del hashes,inverse,unique,counts,ys

unique_metrics=[];importance=[];explain=[]
for d in ids:
    _,first=np.unique(a[d]['hash'],return_index=True)
    for seed in [17,42,2026]:
        for kind in ['lr','rf','if']:
            folder=ARTIFACTS/'core'/f'device_{d}'/f'seed_{seed}'/kind
            result=json.loads((folder/'result.json').read_text())
            pred=pd.read_parquet(folder/'predictions.parquet')
            m=metrics(pred.binary_target.to_numpy()[first],pred.score.to_numpy()[first],result['threshold'])
            unique_metrics.append({'device_id':d,'seed':seed,'model':kind,**m})
            b=joblib.load(folder/'model.joblib')
            fit=np.load(folder/'fit_sample.npz'); rng=np.random.default_rng(seed)
            bgpos=np.sort(rng.choice(len(fit['index']),min(64,len(fit['index'])),replace=False))
            bg=np.stack([a[int(fit['device'][j])]['X'][fit['index'][j]] for j in bgpos])
            ix=np.sort(rng.choice(len(a[d]['y']),128,replace=False)); xx=a[d]['X'][ix]
            dest=ARTIFACTS/'explanations'/f'device_{d}'/f'seed_{seed}'/kind; dest.mkdir(parents=True,exist_ok=True)
            if kind=='rf':
                # sklearn trees predict on float32; align the explanation inputs with that path.
                bg=bg.astype(np.float32);xx=xx.astype(np.float32)
                # Interventional variant failed 1e-5 reconstruction (2.57e-4 on device 1).
                # Path-dependent TreeSHAP uses training leaf counts, not a target background.
                ex=shap.TreeExplainer(b,feature_perturbation='tree_path_dependent',model_output='raw')
                sv=ex.shap_values(xx,check_additivity=True)
                vals=sv[:,:,1] if np.ndim(sv)==3 else sv[1]
                base=float(np.asarray(ex.expected_value)[1]); predicted=b.predict_proba(xx)[:,1]
                error=float(np.max(np.abs(base+vals.sum(axis=1)-predicted)))
                assert error<1e-5, ('RF reconstruction',d,seed,error)
                values=np.mean(np.abs(vals),axis=0)
                np.savez_compressed(dest/'local.npz',test_index=ix,values=vals,base=base,background_device=fit['device'][bgpos],background_index=fit['index'][bgpos])
                method='path-dependent TreeSHAP attack probability; background implicit training leaf counts'
            elif kind=='lr':
                tx=b[:-1].transform(xx);coef=b[-1].coef_[0]; vals=tx*coef
                predicted=b.decision_function(xx);error=float(np.max(np.abs(vals.sum(axis=1)+b[-1].intercept_[0]-predicted)))
                assert error<1e-8
                values=np.mean(np.abs(vals),axis=0);method='standardized feature contribution to attack logit'
                np.savez_compressed(dest/'local.npz',test_index=ix,values=vals,coefficients=coef,intercept=b[-1].intercept_)
            else:
                tx=b[0].transform(xx);tb=b[0].transform(bg)
                med=np.median(tb,axis=0);mad=np.median(np.abs(tb-med),axis=0);mad[mad==0]=1
                vals=(tx-med)/mad;values=np.mean(np.abs(vals),axis=0);error=None
                method='signed-log benign-reference robust deviation; not SHAP or model attribution'
                np.savez_compressed(dest/'local.npz',test_index=ix,deviations=vals,background_device=fit['device'][bgpos],background_index=fit['index'][bgpos])
            for name,v in zip(inv['features'],values):
                importance.append({'device_id':d,'seed':seed,'model':kind,'feature':name,'mean_absolute_contribution':v,'family':name.split('_L')[0],'method':method})
            explain.append({'device_id':d,'seed':seed,'model':kind,'reconstruction_max_error':error,'test_rows':128,'background_rows':64,'method':method})
        print('LOCAL_EXPLAIN_DONE',d,seed,flush=True)
pd.DataFrame(unique_metrics).to_csv(OUT/'unique_vector_metrics.csv',index=False)
frame=pd.DataFrame(importance);frame.to_csv(OUT/'feature_contributions.csv',index=False)
fam=frame.groupby(['device_id','seed','model','family']).mean_absolute_contribution.sum().reset_index()
fam['share']=fam.mean_absolute_contribution/fam.groupby(['device_id','seed','model']).mean_absolute_contribution.transform('sum')
fam.to_csv(OUT/'feature_family_contributions.csv',index=False)
stable=[]
for model in ['lr','rf','if']:
    pivot=fam[fam.model==model].pivot(index=['device_id','seed'],columns='family',values='share')
    corr=pivot.T.corr(method='spearman');upper=corr.to_numpy()[np.triu_indices(len(corr),1)]
    stable.append({'model':model,'mean_pairwise_family_rank_spearman':float(np.nanmean(upper)),'minimum':float(np.nanmin(upper))})
pd.DataFrame(stable).to_csv(OUT/'explanation_stability.csv',index=False)
save_json(OUT/'local_verification.json',{'status':'passed','unique_metric_records':len(unique_metrics),'explanation_records':len(explain),'explanations':explain,'new_estimator_fits':0,'shap_version':shap.__version__})
print('LOCAL_ANALYSIS_COMPLETE',flush=True)
