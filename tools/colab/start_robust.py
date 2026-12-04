import hashlib,json,os,subprocess,tarfile
from pathlib import Path
archive=Path('/content/compact_public_data.tar')
with archive.open('wb') as out:
    for part in sorted(Path('/content').glob('gpu_part_[0-9][0-9][0-9]')):
        with part.open('rb') as f:
            while chunk:=f.read(8*1024*1024): out.write(chunk)
with archive.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
assert digest==json.loads(Path('/content/gpu_profile.json').read_text())['bundle_sha256']
base=Path('/content/cyber_gpu');base.mkdir(exist_ok=True)
with tarfile.open(archive) as tar: tar.extractall(base,filter='data')
env=os.environ.copy();env.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')
log=Path('/content/robust.log').open('w')
p=subprocess.Popen(['/content/cyber_gpu_clean/bin/python','-u','/content/robust_runner.py'],stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
print(json.dumps({'pid':p.pid,'transport_sha256':digest,'started':True}))
