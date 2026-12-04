import json
import subprocess
from pathlib import Path

code = """
import sys,pickle,json
sys.path.insert(0,'/content')
from gpu_runner import Data,predict
import cupy as cp
import numpy as np
import pyarrow.parquet as pq
from pathlib import Path
data=Data()
import json
profile=json.loads(Path('/content/gpu_profile.json').read_text())
checks=[]
for kind in ['lr','rf','if']:
 folder=Path('/content/cyber_gpu')/profile.get('result_folder','results')/'budget_25000/device_1/seed_17'/kind
 with (folder/'gpu_model.pkl').open('rb') as f: bundle=pickle.load(f)
 x=data.x(1,np.arange(50000))
 rebuilt=cp.asnumpy(predict(bundle,x))
 old=pq.read_table(folder/'predictions.parquet',columns=['score'])['score'].slice(0,50000).to_numpy()
 diff=float(np.max(np.abs(rebuilt-old)))
 assert diff<1e-10,(kind,diff)
 checks.append(dict(model=kind,max_score_difference=diff))
(Path('/content/cyber_gpu')/profile.get('result_folder','results')/'serialization_check.json').write_text(json.dumps({'status':'passed','checks':checks}))
print(checks)
"""
process = subprocess.run(["/content/cyber_gpu_clean/bin/python", "-c", code], capture_output=True, text=True)
print(process.stdout)
if process.returncode:
    print(process.stderr[-3000:])
    raise RuntimeError("Saved GPU model reconstruction failed")
