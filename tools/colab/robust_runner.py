"""Registered sensitivity and exploratory known-family holdouts; GPU estimators only."""
import gc
import hashlib
import json
import pickle
import time
from pathlib import Path
import numpy as np
import pandas as pd
import cupy as cp
import gpu_runner as g

BASE = g.BASE
OUT = BASE / 'robust_results'
OUT.mkdir(exist_ok=True)
PROFILE = json.loads(Path('/content/robust_profile.json').read_text())
PH = hashlib.sha256(Path('/content/robust_profile.json').read_bytes()).hexdigest()

class Data(g.Data):
    excluded = None
    retain = False
    roles = None
    role = None
    def eligible(self, did, blocked=(), label=None):
        ix = super().eligible(did, () if self.retain or self.roles is not None else blocked, label)
        if self.excluded is not None:
            ix = ix[~np.isin(self.meta[did]['subtype'][ix], self.excluded)]
        if self.roles is not None:
            ix = ix[self.roles[did][ix] == self.role]
        return ix

def source_selection(data, fit_ids, test, cal, seed):
    """Re-tune only when the alternate calibration changes the source devices."""
    folds = [list(map(int,a)) for a in np.array_split(fit_ids, 3)]
    values = {'lr': {'.1': [], '1': []}, 'rf': {'12': [], '24': []}}
    records = []
    for k, val in enumerate(folds):
        train = [i for i in fit_ids if i not in val]
        x,y,dd,ii,_ = data.sample(train, [test,cal]+val,25000,seed+k*1009)
        assert not set(dd) & set([test,cal]+val)
        for kind in values:
            for parameter in values[kind]:
                b=g.fit(g.make(kind,float(parameter) if kind=='lr' else int(parameter),seed),x,y)
                aps=[]
                for did in val:
                    ix=data.eligible(did,[test,cal])
                    ix=np.sort(np.random.default_rng(seed+k).choice(ix,min(len(ix),10000),replace=False))
                    s=g.score_device(b,data,did,ix)
                    aps.append(g.gpu_metrics(cp.asarray(data.meta[did]['y'][ix]),s,0.5)['ap'])
                values[kind][parameter].append(float(np.mean(aps)))
                del b
        records.append({'fold':k,'fitting_devices':train,'validation_devices':val})
    selected={kind:float(max(v,key=lambda p:np.mean(v[p]))) for kind,v in values.items()}
    selected['rf']=int(selected['rf'])
    return selected, {'values':values,'folds':records}

def run_one(data, variant, test, cal, seed, selected, test_ix, cal_ix, supervised=None):
    rows=[]
    fitting = [i for i in data.ids if i not in [test,cal]] if variant!='random_row' else data.ids
    for kind in ['lr','rf','if']:
        folder=OUT/variant/f'device_{test}'/f'seed_{seed}'/kind
        folder.mkdir(parents=True,exist_ok=True)
        if (folder/'result.json').exists():
            existing=json.loads((folder/'result.json').read_text())
            assert existing['profile_sha256']==PH, 'Refuse resume with changed profile'
            rows.append(existing); continue
        sample = (data.sample(fitting,[test,cal],25000,seed,True) if kind=='if'
                  else supervised or data.sample(fitting,[test,cal],25000,seed))
        x,y,dd,ii,quotas=sample
        if variant!='random_row': assert not set(dd)&{test,cal}
        fit_maps=np.concatenate([data.meta[int(d)]['rowmap'][ii[dd==d]] for d in np.unique(dd)])
        cal_maps=data.meta[cal]['rowmap'][cal_ix] if variant!='random_row' else np.concatenate([data.meta[d]['rowmap'][ix] for d,ix in cal_ix.items()])
        test_maps=data.meta[test]['rowmap'][test_ix]
        if not data.retain:
            assert not np.intersect1d(fit_maps,test_maps).size
            assert not np.intersect1d(fit_maps,cal_maps).size
            assert not np.intersect1d(cal_maps,test_maps).size
        b,seconds=g.measure(lambda:g.fit(g.make(kind,selected.get(kind),seed),x,y))
        if variant=='random_row':
            cs=cp.concatenate([g.score_device(b,data,d,ix) for d,ix in cal_ix.items()])
        else: cs=g.score_device(b,data,cal,cal_ix)
        cutoff=float(cp.quantile(cs,.99,method='higher'))
        scores=g.score_device(b,data,test,test_ix)
        yy=np.asarray(data.meta[test]['y'][test_ix])
        m=g.gpu_metrics(cp.asarray(yy),scores,cutoff)
        sensitivity=[]
        for target in [.001,.01,.05]:
            cut=float(cp.quantile(cs,1-target,method='higher'))
            sm=g.gpu_metrics(cp.asarray(yy),scores,cut)
            sensitivity.append({'source_target_fpr':target,**sm})
        # Duplicate-invariant weighting within each device, without deleting primary test rows.
        _,first=np.unique(test_maps,return_index=True)
        unique=g.gpu_metrics(cp.asarray(yy[first]),scores[cp.asarray(first)],cutoff)
        m.update(variant=variant,device_id=test,calibration_device=cal,seed=seed,model=kind,
                 parameter=selected.get(kind),fit_seconds=seconds,fit_rows=len(y),quotas=quotas,
                 calibration_rows=len(cs),calibration_fpr=float(cp.mean(cs>cutoff)),
                 profile_sha256=PH,cpu_fallback=False,gpu_class=type(b['model']).__module__,n_features=int(x.shape[1]),
                 hash_overlap_allowed=data.retain,unique_test_metrics=unique,sensitivity=sensitivity)
        np.savez_compressed(folder/'evidence.npz',fit_device=dd,fit_index=ii,
            test_index=test_ix,y=yy,score=cp.asnumpy(scores),cal_score=cp.asnumpy(cs),
            cal_device=np.concatenate([np.full(len(ix),d) for d,ix in cal_ix.items()]) if variant=='random_row' else np.full(len(cal_ix),cal),
            cal_index=np.concatenate(list(cal_ix.values())) if variant=='random_row' else cal_ix)
        # Bounded explanation: source-only RF background, fixed first random test sample.
        if seed==17 and variant=='no_longest':
            info={'features':data.feature_names,'kind':kind}
            if kind=='lr': info['coefficients']=cp.asnumpy(b['model'].coef_).ravel().tolist()
            g.save(folder/'explanation.json',info)
        with (folder/'gpu_model.pkl').open('wb') as stream: pickle.dump(b,stream,protocol=5)
        g.save(folder/'result.json',m); rows.append(m)
        print('ROBUST_DONE',variant,test,seed,kind,round(m['recall'],5),round(m['fpr'],5),flush=True)
        del b,scores,cs,sample
        gc.collect()
    return rows

def main():
    g.save(OUT/'environment.json',{'cuml':g.cuml.__version__,'cupy':cp.__version__,
        'selftest':g.gpu_selftest(),'profile':PROFILE,'profile_sha256':PH})
    data=Data(); full=data.unique
    allnames=data.inventory['features']; allrows=[]
    for variant in ['no_longest','alternate_calibration','retain_overlap','holdout_mirai','holdout_gafgyt']:
        mask=np.array(['L0.01_' not in n for n in allnames]) if variant=='no_longest' else np.ones(115,dtype=bool)
        data.unique=cp.asfortranarray(full[:,cp.asarray(mask)]) if variant=='no_longest' else full
        data.feature_names=list(np.array(allnames)[mask]); data.retain=variant=='retain_overlap'
        family=variant.replace('holdout_','') if variant.startswith('holdout_') else None
        data.excluded=np.array([i for i,s in enumerate(data.inventory['subtypes']) if s.startswith(family+'.')]) if family else None
        for pos,test in enumerate(data.ids):
            cal=data.ids[(pos+(2 if variant=='alternate_calibration' else 1))%9]
            fit_ids=[i for i in data.ids if i not in [test,cal]]
            test_ix=np.arange(len(data.meta[test]['y']))
            if family:
                test_ix=test_ix[(data.meta[test]['y']==0)|np.isin(data.meta[test]['subtype'],data.excluded)]
                if not np.any(data.meta[test]['y'][test_ix]): continue
            cal_ix=data.eligible(cal,[test],0)
            for seed in PROFILE['seeds']:
                selected=json.loads((BASE/'selection'/f'device_{test}'/f'seed_{seed}'/'inner_selection.json').read_text())['selected']
                if family: selected={'lr':.1,'rf':12}
                if variant=='alternate_calibration':
                    marker=OUT/variant/f'device_{test}'/f'seed_{seed}'/'selection.json'
                    if marker.exists(): selected=json.loads(marker.read_text())['selected']
                    else:
                        selected,evidence=source_selection(data,fit_ids,test,cal,seed)
                        g.save(marker,{'selected':selected,**evidence})
                allrows.extend(run_one(data,variant,test,cal,seed,selected,test_ix,cal_ix))
                g.save(OUT/'progress.json',{'completed':len(allrows),'last':[variant,test,seed]})
        data.excluded=None
    # Literal random row allocation; remove training/calibration exact overlaps, preserve test.
    data.unique=full; data.retain=False
    for seed in PROFILE['seeds']:
        rng=np.random.default_rng(seed)
        roles={d:rng.choice(3,len(data.meta[d]['y']),p=[.6,.2,.2]) for d in data.ids}
        test_maps=np.unique(np.concatenate([data.meta[d]['rowmap'][roles[d]==2] for d in data.ids]))
        for d in data.ids:
            rm=data.meta[d]['rowmap']; roles[d][(roles[d]!=2)&np.isin(rm,test_maps)]=3
        cal_maps=np.unique(np.concatenate([data.meta[d]['rowmap'][roles[d]==1] for d in data.ids]))
        for d in data.ids:
            roles[d][(roles[d]==0)&np.isin(data.meta[d]['rowmap'],cal_maps)]=3
        data.roles=roles; data.role=0
        supervised=data.sample(data.ids,[],25000,seed)
        cal_ix={d:np.flatnonzero((roles[d]==1)&(data.meta[d]['y']==0)) for d in data.ids}
        # One model per device is intentionally repeated only to provide independent evidence paths;
        # same deterministic fitting sample and parameters across devices, no independent-replicate claim.
        for test in data.ids:
            allrows.extend(run_one(data,'random_row',test,0,seed,{'lr':.1,'rf':12},np.flatnonzero(roles[test]==2),cal_ix,supervised))
        data.roles=None
    pd.DataFrame([{k:v for k,v in r.items() if not isinstance(v,(dict,list))} for r in allrows]).to_csv(OUT/'runs.csv',index=False)
    g.save(OUT/'completion.json',{'complete':True,'runs':len(allrows),'profile_sha256':PH,'cpu_fallback':False})
    print('ROBUST_COMPLETE',len(allrows),flush=True)

if __name__=='__main__':
    try: main()
    except Exception as e:
        g.save(OUT/'failure.json',{'type':type(e).__name__,'error':str(e)}); raise
