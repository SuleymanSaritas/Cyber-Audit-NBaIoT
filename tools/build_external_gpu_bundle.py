import json,tarfile
import pandas as pd
from cyber_audit.common import ROOT,REPORTS,ARTIFACTS,save_json,digest
gate=json.loads((REPORTS/'external_data/alignment_verification.json').read_text());assert gate['status']=='passed'
base=ARTIFACTS/'external_transfer';base.mkdir(exist_ok=True)
with tarfile.open(base/'external_public.tar','w') as tar:
    tar.add(ROOT/'config/external_eval_v1.json',arcname='profile.json')
    tar.add(REPORTS/'external_data/alignment_verification.json',arcname='alignment_verification.json')
    for folder in sorted((ROOT/'data/external_aligned').iterdir()):
        if not folder.is_dir():continue
        target=base/(folder.name+'.parquet')
        pd.read_parquet(folder/'features.parquet').astype('float32').to_parquet(target,index=False,compression='zstd')
        tar.add(target,arcname='data/'+folder.name+'/features.parquet')
        tar.add(folder/'metadata.parquet',arcname='data/'+folder.name+'/metadata.parquet')
    for seed in [17,42,2026]:
        for kind in ['lr','rf','if']:
            source=ARTIFACTS/'gpu_extension/budget_25000/device_1'/f'seed_{seed}'/kind
            for name in ['gpu_model.pkl','result.json']:tar.add(source/name,arcname=f'models/seed_{seed}/{kind}/{name}')
archive=base/'external_public.tar';save_json(base/'manifest.json',{'sha256':digest(archive),'bytes':archive.stat().st_size})
print('EXTERNAL_BUNDLE_READY',archive.stat().st_size,flush=True)
