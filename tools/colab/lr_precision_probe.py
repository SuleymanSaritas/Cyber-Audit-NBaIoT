import subprocess
code = """
import sys
sys.path.insert(0,'/content')
from gpu_runner import Data
import cupy as cp
from cuml.linear_model import LogisticRegression
data=Data()
for budget in [25000,100000]:
 x,y,_,_,_=data.sample([3,4,5,6,7,8,9],[1,2],budget,17)
 x=cp.sign(x.astype(cp.float64))*cp.log1p(cp.abs(x.astype(cp.float64)))
 mean=cp.mean(x,axis=0); std=cp.std(x,axis=0); std[std==0]=1
 x=cp.asfortranarray((x-mean)/std)
 model=LogisticRegression(C=.1,max_iter=1500,tol=1e-4,penalty_normalized=True,output_type='cupy')
 model.fit(x,y)
 print('GPU_FLOAT64_FIT',budget,'iterations',getattr(model,'n_iter_',None),flush=True)
"""
p = subprocess.run(["/content/cyber_gpu_clean/bin/python", "-c", code],capture_output=True,text=True)
print(p.stdout)
print(p.stderr[-2000:])
assert p.returncode==0
