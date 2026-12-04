import hashlib,json,tarfile,time,subprocess
from pathlib import Path
base=Path('/content/cyber_gpu/robust_results')
while not (base/'completion.json').exists():
    if (base/'failure.json').exists(): raise RuntimeError((base/'failure.json').read_text())
    time.sleep(15)
assert json.loads((base/'completion.json').read_text())['runs']==468
subprocess.run(['/content/cyber_gpu_clean/bin/python','/content/check_robust_reload.py'],check=True)
(base/'requirements.lock.txt').write_text(subprocess.check_output(['/content/cyber_gpu_clean/bin/python','-m','pip','freeze'],text=True))
archive=Path('/content/gpu_results.tar.gz')
with tarfile.open(archive,'w:gz',compresslevel=1) as tar:
    tar.add(base,arcname='robustness')
    for name in ['robust_profile.json','robust_runner.py','gpu_runner.py','robust.log']:
        tar.add('/content/'+name,arcname='robustness/replay/'+name)
with archive.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
parts=0
with archive.open('rb') as f:
    while chunk:=f.read(64*1024*1024):
        Path(f'/content/gpu_result_part_{parts:03d}').write_bytes(chunk);parts+=1
Path('/content/gpu_download_manifest.json').write_text(json.dumps({'sha256':digest,'bytes':archive.stat().st_size,'parts':parts}))
print('PACKAGED',archive.stat().st_size,parts,flush=True)
