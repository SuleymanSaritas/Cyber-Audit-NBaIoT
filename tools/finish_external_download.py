"""Verify transport and safely extract the completed external GPU evidence."""
import hashlib,json,tarfile
from cyber_audit.common import ARTIFACTS
folder=ARTIFACTS/'external_download'
archive=folder/'gpu_results.tar.gz'
manifest=json.loads((folder/'download_manifest.json').read_text())
assert archive.stat().st_size==manifest['bytes']
with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==manifest['sha256']
with tarfile.open(archive) as tar:
    assert all(m.name=='external_gpu' or m.name.startswith('external_gpu/') for m in tar.getmembers())
    tar.extractall(ARTIFACTS,filter='data')
assert len(list((ARTIFACTS/'external_gpu').glob('*/seed_*/*/result.json')))==63
print('EXTERNAL_GPU_DOWNLOAD_VERIFIED',manifest['sha256'])
