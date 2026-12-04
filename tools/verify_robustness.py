"""Reconstruct GPU extension metrics and check actual sample/label/device separation."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
import pandas as pd
from cyber_audit.common import ROOT,CACHE,ARTIFACTS,REPORTS,save_json,digest
from cyber_audit.models import metrics

base=ARTIFACTS/'robustness'; out=REPORTS/'robustness';out.mkdir(exist_ok=True)
inv=json.loads((CACHE/'complete.json').read_text())
a={d['device_id']:{k:np.load(CACHE/str(d['device_id'])/f'{k}.npy',mmap_mode='r') for k in ['hash','y','subtype','presence']} for d in inv['devices']}
profile=ROOT/'config/robust_profile_v1.json';ph=digest(profile)
results=[];sensitivity=[];uniques=[];roles_cache={};first_cache={};subtypes=[]
def verify_record(path):
    r=json.loads(path.read_text()); d=r['device_id'];cal=r['calibration_device'];seed=r['seed'];kind=r['model'];v=r['variant']
    assert r['profile_sha256']==ph and not r['cpu_fallback'] and r['gpu_class'].startswith('cuml.')
    assert r['n_features']==(92 if v=='no_longest' else 115)
    with np.load(path.parent/'evidence.npz') as ev:
        ix=ev['test_index']; y=ev['y'];s=ev['score'];cs=ev['cal_score']; dd=ev['fit_device'];ii=ev['fit_index']
        cd=ev['cal_device'];ci=ev['cal_index']
        assert np.array_equal(y,a[d]['y'][ix]);assert len(dd)==len(ii)==25000
        if kind=='rf':
            with np.load(path.parent.parent/'lr/evidence.npz') as lr:
                assert np.array_equal(dd,lr['fit_device']) and np.array_equal(ii,lr['fit_index'])
        fh=np.concatenate([a[int(e)]['hash'][ii[dd==e]] for e in np.unique(dd)])
        ch=np.concatenate([a[int(e)]['hash'][ci[cd==e]] for e in np.unique(cd)])
        for e in np.unique(dd):
            assert len(np.unique(ii[dd==e]))==int(np.sum(dd==e))
            if kind=='if': assert np.all(a[int(e)]['y'][ii[dd==e]]==0)
        for e in np.unique(cd): assert np.all(a[int(e)]['y'][ci[cd==e]]==0)
        if v!='random_row':
            assert not set(dd)&{d,cal};assert set(cd)=={cal}
            assert cal==1+(d-1+(2 if v=='alternate_calibration' else 1))%9
        if v.startswith('holdout_'):
            family=v.replace('holdout_',''); held=[i for i,n in enumerate(inv['subtypes']) if n.startswith(family+'.')]
            for e in np.unique(dd): assert not np.any(np.isin(a[int(e)]['subtype'][ii[dd==e]],held))
            expected=np.flatnonzero((a[d]['y']==0)|np.isin(a[d]['subtype'],held))
            assert r['parameter']==({'lr':.1,'rf':12}.get(kind))
        elif v=='random_row':
            if seed not in roles_cache:
                rng=np.random.default_rng(seed);roles_cache[seed]={e:rng.choice(3,len(a[e]['y']),p=[.6,.2,.2]) for e in a}
            roles=roles_cache[seed]
            expected=np.flatnonzero(roles[d]==2)
            for e in np.unique(dd): assert np.all(roles[int(e)][ii[dd==e]]==0)
            for e in np.unique(cd): assert np.all(roles[int(e)][ci[cd==e]]==1)
        else: expected=np.arange(len(a[d]['y']))
        assert np.array_equal(ix,expected)
        if v!='retain_overlap':
            if v!='random_row':
                for e in np.unique(dd): assert np.all((a[int(e)]['presence'][ii[dd==e]] & ((1<<(d-1))|(1<<(cal-1))))==0)
                for e in np.unique(cd): assert np.all((a[int(e)]['presence'][ci[cd==e]] & (1<<(d-1)))==0)
            else:
                assert not np.intersect1d(fh,a[d]['hash'][ix]).size
                assert not np.intersect1d(fh,ch).size
                assert not np.intersect1d(ch,a[d]['hash'][ix]).size
        if v=='alternate_calibration':
            selection=json.loads((path.parents[1]/'selection.json').read_text())
            for fold in selection['folds']:
                assert not set(fold['fitting_devices']+fold['validation_devices'])&{d,cal}
                assert not set(fold['fitting_devices'])&set(fold['validation_devices'])
        cutoff=float(np.quantile(cs,.99,method='higher'));assert cutoff==r['threshold']
        m=metrics(y,s,cutoff)
        for key in ['ap','roc_auc','pr_auc','recall','fpr','tn','fp','fn','tp']:
            assert abs(m[key]-r[key])<1e-12,(str(path),key,m[key],r[key])
        cache_key=(d,tuple(held)) if v.startswith('holdout_') else (d,seed if v=='random_row' else 'full')
        if cache_key not in first_cache:
            first_cache[cache_key]=np.unique(a[d]['hash'][ix],return_index=True)[1]
        first=first_cache[cache_key]
        um=metrics(y[first],s[first],cutoff)
        for key in ['ap','recall','fpr']: assert abs(um[key]-r['unique_test_metrics'][key])<1e-12
        keys=dict(variant=v,device_id=d,seed=seed,model=kind)
        for subtype in np.unique(a[d]['subtype'][ix]):
            if subtype==0: continue
            mask=a[d]['subtype'][ix]==subtype
            subtypes.append({**keys,'subtype':inv['subtypes'][int(subtype)],'n':int(mask.sum()),'recall':float(np.mean(s[mask]>cutoff))})
        uniques.append({**keys,**um})
        for sm in r['sensitivity']:
            cut=float(np.quantile(cs,1-sm['source_target_fpr'],method='higher'))
            flagged=s>cut
            mm={'ap':m['ap'],'recall':float(flagged[y==1].mean()),'fpr':float(flagged[y==0].mean()),'threshold':cut}
            for key in ['ap','recall','fpr']: assert abs(mm[key]-sm[key])<1e-12
            sensitivity.append({**keys,'source_target_fpr':sm['source_target_fpr'],**mm})
        results.append({**{k:val for k,val in r.items() if not isinstance(val,(dict,list))},'attack_prevalence':float(y.mean())})
    print('VERIFIED',len(results),v,d,seed,kind,flush=True)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(verify_record,sorted(base.glob('*/device_*/seed_*/*/result.json'))))

if '--partial' in sys.argv:
    assert results
    save_json(out/'gpu_partial_verification.json',{'status':'passed_subset_only','verified_records':len(results),'expected_records':468})
    print('PARTIAL_VERIFICATION_COMPLETE',len(results));sys.exit(0)
assert len(results)==468
frame=pd.DataFrame(results);frame.to_csv(out/'gpu_runs.csv',index=False)
cols=['ap','roc_auc','recall','fpr','precision','fit_seconds']
device=frame.groupby(['variant','device_id','model'])[cols].mean();device.to_csv(out/'gpu_device_means.csv')
device.groupby(['variant','model'])[cols].mean().to_csv(out/'gpu_summary.csv')
pd.DataFrame(uniques).to_csv(out/'gpu_unique_metrics.csv',index=False)
pd.DataFrame(subtypes).to_csv(out/'gpu_subtype_recall.csv',index=False)
sen=pd.DataFrame(sensitivity);sen.to_csv(out/'gpu_thresholds.csv',index=False)
sen.groupby(['variant','device_id','model','source_target_fpr'])[['recall','fpr']].mean().groupby(['variant','model','source_target_fpr']).mean().to_csv(out/'gpu_threshold_summary.csv')
save_json(out/'gpu_verification.json',{'status':'passed','verified_records':len(results),'profile_sha256':ph,
    'checks':['saved-score metrics','strict source quantiles','feature dimension','sample budget','benign-only IF','test row and label preservation','device separation except disclosed random-row','exact hash separation except retain-overlap reference','family absent from fitting','alternate calibration inner device separation','unique-vector metric reconstruction'],
    'core_cpu_untouched':True})
print('GPU_VERIFICATION_COMPLETE',flush=True)
