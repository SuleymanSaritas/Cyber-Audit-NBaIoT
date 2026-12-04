import hashlib,json,tarfile,subprocess,os
from pathlib import Path
archive=Path('/content/mixed_public.tar')
with archive.open('wb') as out:
    for p in sorted(Path('/content').glob('gpu_part_[0-9][0-9][0-9]')):
        with p.open('rb') as f:
            while chunk:=f.read(8*1024*1024):out.write(chunk)
with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==json.loads(Path('/content/mixed_manifest.json').read_text())['sha256']
base=Path('/content/mixed_eval');base.mkdir(exist_ok=True)
with tarfile.open(archive) as tar:tar.extractall(base,filter='data')
env=os.environ.copy();env.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')
p=subprocess.Popen(['/content/cyber_gpu_clean/bin/python','-u','/content/mixed_gpu_runner.py'],stdout=Path('/content/mixed_gpu.log').open('w'),stderr=subprocess.STDOUT,env=env,start_new_session=True)
print('MIXED_WORKER_STARTED',p.pid)
