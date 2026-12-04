import json,os,subprocess
from pathlib import Path
base=Path('/content/cyber_gpu/robust_results')
failure=base/'failure.json'
if failure.exists(): failure.rename(base/'initial_serialization_failure.json')
env=os.environ.copy();env.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')
p=subprocess.Popen(['/content/cyber_gpu_clean/bin/python','-u','/content/robust_runner.py'],stdout=Path('/content/robust.log').open('a'),stderr=subprocess.STDOUT,env=env,start_new_session=True)
print('RESUMED',p.pid)
