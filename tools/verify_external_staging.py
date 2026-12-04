import json
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
from cyber_audit.common import ROOT,WORKSPACE,REPORTS,save_json,digest
raw=WORKSPACE/'archive/external_datasets';out=ROOT/'data/external';verified=[]
for family in ['iot23_v2','kitsune']:
    mp=raw/family/'manifest.json';m=json.loads(mp.read_text())
    # Portable relative paths, preserving each download timestamp and original data hash.
    for r in m['files']: r['path']=r['path'].replace('\\','/')
    mp.write_text(json.dumps(m,indent=2),encoding='utf-8')
    for r in m['files']:
        p=raw/r['path'];assert p.resolve().is_relative_to(raw.resolve())
        assert p.stat().st_size==r['bytes'] and digest(p)==r['sha256']
    contract=out/family/'schema_contract.json';schema=json.loads(contract.read_text())
    schema['source_manifest_sha256']=digest(mp);save_json(contract,schema)
    for r in schema['records']:
        name=r['capture_id'];folder=out/family/name
        fm=pq.read_metadata(folder/'native_features.parquet');mm=pq.read_metadata(folder/'metadata.parquet')
        expected=r.get('rows',r.get('flow_rows'))
        assert fm.num_rows==mm.num_rows==expected
        meta=pd.read_parquet(folder/'metadata.parquet')
        assert meta.source_row.is_unique and len(meta.source_row)==expected
        assert set(meta.binary_target.unique())<={-1,0,1}
        if family=='kitsune': assert fm.num_columns==115 and r['nonfinite_values']==0
        verified.append({'dataset':family,'capture':name,'rows':expected,'features':fm.num_columns,'labels':{str(k):int(v) for k,v in meta.binary_target.value_counts().items()}})
    print('VERIFIED_EXTERNAL',family,len(m['files']),m['total_bytes'],flush=True)
assert len(verified)==7
dest=REPORTS/'external_data';dest.mkdir(exist_ok=True)
pd.DataFrame([{k:v for k,v in r.items() if k!='labels'} for r in verified]).to_csv(dest/'inventory.csv',index=False)
save_json(dest/'verification.json',{'status':'passed_acquisition_and_native_staging_only','verified_scenarios':verified,'semantic_nbaiot_mapping_verified':False,'external_model_evaluation_performed':False,'new_estimator_fits':0,'checks':['raw SHA256 and size','Kitsune ZIP CRC at download','IoT PCAP framing at staging','native Parquet row reconciliation','separate metadata and labels','source row identity uniqueness','unknown labels preserved']})
print('EXTERNAL_STAGING_VERIFICATION_COMPLETE',flush=True)
