import json,pickle
from pathlib import Path
import numpy as np
import cupy as cp
import gpu_runner as g
base=g.BASE/'robust_results'; data=g.Data();full=data.unique;records=[]
for variant in ['no_longest','alternate_calibration','retain_overlap','holdout_mirai','holdout_gafgyt','random_row']:
    mask=np.array(['L0.01_' not in n for n in data.inventory['features']])
    data.unique=cp.asfortranarray(full[:,cp.asarray(mask)]) if variant=='no_longest' else full
    for kind in ['lr','rf','if']:
        folder=base/variant/'device_1/seed_17'/kind
        with (folder/'gpu_model.pkl').open('rb') as f: b=pickle.load(f)
        with np.load(folder/'evidence.npz') as ev:
            ix=ev['test_index'][:50000];expected=ev['score'][:50000]
        got=cp.asnumpy(g.score_device(b,data,1,ix));error=float(np.max(np.abs(got-expected)))
        assert error<1e-10,(variant,kind,error)
        records.append({'variant':variant,'model':kind,'device':1,'seed':17,'batch_rows':len(ix),'max_error':error})
g.save(base/'reload_verification.json',{'status':'passed','checks':records})
print('RELOAD_PASSED',len(records),flush=True)
