import hashlib,json,tarfile
from cyber_audit.common import ARTIFACTS,REPORTS,save_json
folder=ARTIFACTS/'robust_download'
manifest=json.loads((folder/'download_manifest.json').read_text())
archive=folder/'gpu_results.tar.gz'
with archive.open('rb') as f: actual=hashlib.file_digest(f,'sha256').hexdigest()
assert actual==manifest['sha256']
with tarfile.open(archive) as tar:
    assert all(m.name=='robustness' or m.name.startswith('robustness/') for m in tar.getmembers())
    tar.extractall(ARTIFACTS,filter='data')
save_json(REPORTS/'robustness/transport_verification.json',{'status':'passed','sha256':actual,'bytes':archive.stat().st_size})
print('ROBUST_ARCHIVE_VERIFIED_AND_EXTRACTED',flush=True)
