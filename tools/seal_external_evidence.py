"""Record file hashes linking frozen sources, aligned inputs and final outputs."""
import json,tarfile,hashlib
from cyber_audit.common import ROOT,ARTIFACTS,REPORTS,digest,save_json,stamp
folder=REPORTS/'external_eval'
v=json.loads((folder/'verification.json').read_text());assert v['status']=='passed' and v['records']==126
reload=json.loads((folder/'gpu_reload_verification.json').read_text());assert reload['status']=='passed' and reload['records']==63
assert max(r['max_abs_error'] for r in reload['checks'])==0
paths=[ROOT/'config/external_eval_v1.json',ROOT/'config/external_eval_v2.json',
       ROOT/'tools/check_external_feature_fixture.py',ROOT/'sources/extractor_history/AfterImage.py']
for target in sorted((ROOT/'data/external_aligned').iterdir()):
    paths.extend([target/'features.parquet',target/'metadata.parquet',ARTIFACTS/'external_transfer'/(target.name+'.parquet')])
for backend,source,name in [('cpu',ARTIFACTS/'core/device_1','model.joblib'),('gpu',ARTIFACTS/'gpu_extension/budget_25000/device_1','gpu_model.pkl')]:
    for seed in [17,42,2026]:
        for kind in ['lr','rf','if']:paths.extend([source/f'seed_{seed}'/kind/name,source/f'seed_{seed}'/kind/'result.json'])
    base=ARTIFACTS/('external_cpu_v2' if backend=='cpu' else 'external_gpu')
    for p in sorted(base.glob('*/seed_*/*/result.json')):paths.extend([p,p.parent/'predictions.npz'])
entries=[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':digest(p)} for p in paths]
hashes={r['path']:r['sha256'] for r in entries}
for p in (ARTIFACTS/'external_cpu_v2').glob('*/seed_*/*/result.json'):
    r=json.loads(p.read_text());source=ARTIFACTS/'core/device_1'/f'seed_{r["seed"]}'/r['model']/'model.joblib'
    assert hashes[str(source.relative_to(ROOT))]==r['source_model_sha256']
    target=ROOT/'data/external_aligned'/r['capture_id']/'features.parquet'
    assert hashes[str(target.relative_to(ROOT))]==r['target_features_sha256']
transfer=ARTIFACTS/'external_transfer';manifest=json.loads((transfer/'manifest_v2.json').read_text())
assert digest(transfer/'external_public.tar')==manifest['sha256']
assert digest(transfer/'label_patch.tar')==manifest['label_patch_sha256']
with tarfile.open(transfer/'external_public.tar') as tar:
    for seed in [17,42,2026]:
        for kind in ['lr','rf','if']:
            source=ARTIFACTS/'gpu_extension/budget_25000/device_1'/f'seed_{seed}'/kind/'gpu_model.pkl'
            with tar.extractfile(f'models/seed_{seed}/{kind}/gpu_model.pkl') as stream:
                assert hashlib.file_digest(stream,'sha256').hexdigest()==hashes[str(source.relative_to(ROOT))]
save_json(folder/'evidence_manifest.json',{'status':'passed','created_utc':stamp(),'records':126,'files':entries,'new_estimator_fits':0})
print('EXTERNAL_EVIDENCE_SEALED',len(entries))
