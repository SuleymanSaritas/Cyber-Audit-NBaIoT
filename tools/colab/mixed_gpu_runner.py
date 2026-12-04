"""Isolated GPU-native mixed training, frozen reference, grouped holdout scoring."""
import json,pickle,hashlib,tarfile,gc,time,subprocess
from pathlib import Path
import numpy as np
import pandas as pd
import cudf
import cupy as cp
import gpu_runner as g
BASE=Path('/content/mixed_eval');DATA=BASE/'input';OUT=BASE/'results';OUT.mkdir(exist_ok=True)
cfg=json.loads((DATA/'profile.json').read_text());ph=hashlib.sha256((DATA/'profile.json').read_bytes()).hexdigest()
records=[];fits=[];reloads=[]
def load(stem):
    frame=cudf.read_parquet(str(DATA/(stem+'.parquet')));x=cp.asfortranarray(frame.to_cupy());del frame
    meta=pd.read_parquet(DATA/(stem+'_meta.parquet'));assert x.shape==(len(meta),115) and bool(cp.isfinite(x).all())
    return x,meta
def score(b,x):return cp.concatenate([g.predict(b,x[i:i+50000]) for i in range(0,len(x),50000)])
for scenario,spec in cfg['scenarios'].items():
    source_cal,sm=load(scenario+'/cal_source');external_cal,em=load(scenario+'/cal_external')
    assert len(source_cal)==len(external_cal) and (sm.y==0).all() and (em.y==0).all()
    for seed in cfg['seeds']:
        for kind in cfg['models']:
            reference=DATA/'reference'/f'seed_{seed}'/kind;sr=json.loads((reference/'result.json').read_text())
            for condition in ['reference','mixed']:
                folder=OUT/scenario/condition/f'seed_{seed}'/kind;folder.mkdir(parents=True,exist_ok=True)
                if condition=='reference':
                    with (reference/'gpu_model.pkl').open('rb') as f:b=pickle.load(f)
                    policies={'original_source':sr['threshold']}
                else:
                    group='benign' if kind=='if' else 'supervised'
                    train,tm=load(f'{scenario}/seed_{seed}/{group}');assert len(train)==25000
                    if kind=='if':assert (tm.y==0).all()
                    b=g.make(kind,sr.get('parameter'),seed)
                    _,seconds=g.measure(lambda:g.fit(b,train,cp.asarray(tm.y.to_numpy(),dtype=cp.int32)))
                    assert type(b['model']).__module__.startswith('cuml.')
                    with (folder/'gpu_model.pkl').open('wb') as f:pickle.dump(b,f)
                    a=score(b,source_cal);e=score(b,external_cal)
                    policies={'source_only':float(cp.quantile(a,.99,method='higher')),'pooled_benign':float(cp.quantile(cp.concatenate([a,e]),.99,method='higher'))}
                    np.savez_compressed(folder/'calibration_scores.npz',source=cp.asnumpy(a),external=cp.asnumpy(e))
                    g.save(folder/'calibration.json',{'thresholds':policies,'rows_each':len(a),'profile_sha256':ph})
                    fitrec=dict(scenario=scenario,seed=seed,model=kind,fit_rows=len(train),fit_seconds=seconds,parameter=sr.get('parameter'),gpu_class=type(b['model']).__module__,compute_dtype=b['compute_dtype'],profile_sha256=ph)
                    fits.append(fitrec);g.save(folder/'fit.json',fitrec);del train,tm,a,e
                    print('MIXED_FIT_DONE',scenario,seed,kind,seconds,flush=True)
                for cap in ['nbaiot_device1',*spec['test']]:
                    x,meta=load('tests/'+cap);y=meta.y.to_numpy();known=y>=0
                    ss,seconds=g.measure(lambda:score(b,x));target=folder/cap;target.mkdir(exist_ok=True)
                    np.savez_compressed(target/'predictions.npz',score=cp.asnumpy(ss),y=y)
                    for policy,cut in policies.items():
                        m=g.gpu_metrics(cp.asarray(y[known]),ss[cp.asarray(known)],cut)
                        m.update(scenario=scenario,condition=condition,calibration_policy=policy,seed=seed,model=kind,capture_id=cap,scored_rows=len(y),unknown_rows=int((~known).sum()),predict_seconds=seconds,profile_sha256=ph,cpu_fallback=False,gpu_class=type(b['model']).__module__)
                        g.save(target/f'result_{policy}.json',m);records.append(m)
                    if condition=='mixed' and cap=='nbaiot_device1':
                        with (folder/'gpu_model.pkl').open('rb') as f:reloaded=pickle.load(f)
                        z=g.predict(reloaded,x[:50000]);error=float(cp.max(cp.abs(z-ss[:len(z)])));assert error<1e-12
                        reloads.append(dict(scenario=scenario,seed=seed,model=kind,rows=len(z),max_abs_error=error));del reloaded,z
                    del x,ss;gc.collect();cp.get_default_memory_pool().free_all_blocks()
                del b
    del source_cal,external_cal;gc.collect();cp.get_default_memory_pool().free_all_blocks()
assert len(fits)==18 and len(records)==216 and len(reloads)==18
gpu=subprocess.run(['nvidia-smi','--query-gpu=name,memory.total','--format=csv,noheader'],capture_output=True,text=True).stdout.strip()
g.save(OUT/'completion.json',{'complete':True,'fits':len(fits),'records':len(records),'reload_checks':reloads,'profile_sha256':ph,'gpu':gpu,'cuml':g.cuml.__version__,'cupy':cp.__version__,'cudf':cudf.__version__})
archive=Path('/content/gpu_results.tar.gz')
with tarfile.open(archive,'w:gz',compresslevel=1) as tar:tar.add(OUT,arcname='mixed_experiment_v1/gpu')
parts=0
with archive.open('rb') as f:
    digest=hashlib.file_digest(f,'sha256').hexdigest();f.seek(0)
    while chunk:=f.read(64*1024*1024):Path(f'/content/gpu_result_part_{parts:03d}').write_bytes(chunk);parts+=1
Path('/content/gpu_download_manifest.json').write_text(json.dumps({'sha256':digest,'bytes':archive.stat().st_size,'parts':parts}))
print('MIXED_EXPERIMENT_COMPLETE',len(records),flush=True)
