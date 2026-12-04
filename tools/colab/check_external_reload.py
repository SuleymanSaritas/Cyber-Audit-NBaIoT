"""Run in notebook kernel; validate saved models in the isolated GPU runtime."""
import subprocess
code=r'''
import sys,json,pickle,hashlib,subprocess
from pathlib import Path
sys.path.insert(0,'/content')
import gpu_runner as g
import cupy as cp
import cudf,numpy as np
base=Path('/content/external_eval');checks=[]
for folder in sorted((base/'data').iterdir()):
    frame=cudf.read_parquet(str(folder/'features.parquet'));x=cp.asfortranarray(frame.to_cupy()[:50000]);del frame
    for seed in [17,42,2026]:
        for kind in ['lr','rf','if']:
            with (base/'models'/f'seed_{seed}'/kind/'gpu_model.pkl').open('rb') as f:b=pickle.load(f)
            score=cp.asnumpy(g.predict(b,x))
            with np.load(base/'external_gpu'/folder.name/f'seed_{seed}'/kind/'predictions.npz') as p:ref=p['score'][:len(x)]
            err=float(np.max(np.abs(score-ref)));assert err<1e-12,(folder.name,seed,kind,err)
            checks.append({'capture_id':folder.name,'seed':seed,'model':kind,'rows':len(x),'max_abs_error':err})
            del b
    del x;cp.get_default_memory_pool().free_all_blocks()
gpu=subprocess.run(['nvidia-smi','--query-gpu=name,memory.total','--format=csv,noheader'],capture_output=True,text=True).stdout.strip()
Path('/content/external_reload_verification.json').write_text(json.dumps({'status':'passed','records':len(checks),'gpu':gpu,'cuml':g.cuml.__version__,'cupy':cp.__version__,'cudf':cudf.__version__,'checks':checks},indent=2))
print('EXTERNAL_GPU_RELOAD_PASSED',len(checks),max(r['max_abs_error'] for r in checks))
'''
result=subprocess.run(['/content/cyber_gpu_clean/bin/python','-c',code],capture_output=True,text=True,timeout=180)
print(result.stdout);print(result.stderr[-1400:]);assert result.returncode==0
