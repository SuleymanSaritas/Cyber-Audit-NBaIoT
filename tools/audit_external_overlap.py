import json
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from cyber_audit.common import ROOT,CACHE,REPORTS,ARTIFACTS,save_json
from cyber_audit.prepare import vector_hashes
source=np.unique(np.concatenate([np.load(CACHE/str(i)/'hash.npy',mmap_mode='r') for i in range(1,10)]))
fitted=[]
for p in (ARTIFACTS/'core/device_1').glob('seed_*/*/fit_sample.npz'):
    with np.load(p) as f:
        for did in np.unique(f['device']):fitted.append(np.load(CACHE/str(int(did))/'hash.npy',mmap_mode='r')[f['index'][f['device']==did]])
fit=np.unique(np.concatenate(fitted))
def hits(h,reference):
    ix=np.searchsorted(reference,h);valid=ix<len(reference);return int(np.sum(reference[ix[valid]]==h[valid]))
rows=[]
for folder in sorted((ROOT/'data/external_aligned').iterdir()):
    if not folder.is_dir():continue
    counts=[0,0,0]
    for b in pq.ParquetFile(folder/'features.parquet').iter_batches(batch_size=50000):
        h=vector_hashes(np.column_stack([b.column(i).to_numpy() for i in range(b.num_columns)]));counts[0]+=len(h);counts[1]+=hits(h,source);counts[2]+=hits(h,fit)
    rows.append({'capture':folder.name,'rows':counts[0],'matching_any_original_source_rows':counts[1],'matching_frozen_cpu_fitting_sample_union':counts[2]});print('OVERLAP_AUDIT',rows[-1],flush=True)
pd.DataFrame(rows).to_csv(REPORTS/'external_data/exact_overlap.csv',index=False)
save_json(REPORTS/'external_data/overlap_policy.json',{'scope':'original float64 identity diagnostic, not near-duplicate analysis','test_rows_removed':0,'source_models_retrained':False,'rows':rows})
