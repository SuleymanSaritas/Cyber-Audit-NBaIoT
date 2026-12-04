import json,pickle,time,gc,tarfile,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import cupy as cp
import cudf
import gpu_runner as g
BASE=Path('/content/external_eval');OUT=BASE/'external_gpu';OUT.mkdir(exist_ok=True)
profile=BASE/'profile.json';ph=hashlib.sha256(profile.read_bytes()).hexdigest()
assert json.loads((BASE/'alignment_verification.json').read_text())['status']=='passed'
records=[]
for folder in sorted((BASE/'data').iterdir()):
    frame=cudf.read_parquet(str(folder/'features.parquet'));x=cp.asfortranarray(frame.to_cupy());del frame
    meta=pd.read_parquet(folder/'metadata.parquet');y=meta.binary_target.to_numpy();known=y>=0
    assert x.shape==(len(y),115) and bool(cp.isfinite(x).all())
    for seed in [17,42,2026]:
        for kind in ['lr','rf','if']:
            source=BASE/'models'/f'seed_{seed}'/kind;sr=json.loads((source/'result.json').read_text())
            with (source/'gpu_model.pkl').open('rb') as f:b=pickle.load(f)
            assert type(b['model']).__module__.startswith('cuml.')
            out=OUT/folder.name/f'seed_{seed}'/kind;out.mkdir(parents=True,exist_ok=True)
            def score():return cp.concatenate([g.predict(b,x[i:i+50000]) for i in range(0,len(x),50000)])
            ss,seconds=g.measure(score);m=g.gpu_metrics(cp.asarray(y[known]),ss[cp.asarray(known)],sr['threshold'])
            m.update(backend='gpu',capture_id=folder.name,source_fold=1,seed=seed,model=kind,scored_rows=len(y),unknown_rows=int((~known).sum()),predict_seconds=seconds,profile_sha256=ph,cpu_fallback=False,gpu_class=type(b['model']).__module__)
            np.savez_compressed(out/'predictions.npz',score=cp.asnumpy(ss),y=y);g.save(out/'result.json',m);records.append(m)
            print('GPU_EXTERNAL_DONE',folder.name,seed,kind,m['ap'],m['recall'],m['fpr'],flush=True);del b,ss
    del x;gc.collect();cp.get_default_memory_pool().free_all_blocks()
assert len(records)==63
g.save(OUT/'completion.json',{'complete':True,'records':63,'profile_sha256':ph,'new_estimator_fits':0,'cuml':g.cuml.__version__,'cupy':cp.__version__})
archive=Path('/content/gpu_results.tar.gz')
with tarfile.open(archive,'w:gz',compresslevel=1) as tar:tar.add(OUT,arcname='external_gpu')
parts=0
with archive.open('rb') as f:
    digest=hashlib.file_digest(f,'sha256').hexdigest();f.seek(0)
    while chunk:=f.read(64*1024*1024):Path(f'/content/gpu_result_part_{parts:03d}').write_bytes(chunk);parts+=1
Path('/content/gpu_download_manifest.json').write_text(json.dumps({'sha256':digest,'bytes':archive.stat().st_size,'parts':parts}))
print('GPU_EXTERNAL_COMPLETE',flush=True)
