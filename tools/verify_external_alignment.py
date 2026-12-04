import json
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from cyber_audit.common import ROOT,REPORTS,save_json
gate=json.loads((REPORTS/'external_data/alignment_verification.json').read_text());assert gate['status']=='passed'
checks=[]
for r in gate['records']:
    folder=ROOT/'data/external_aligned'/r['capture_id'];meta=pd.read_parquet(folder/'metadata.parquet')
    pf=pq.ParquetFile(folder/'features.parquet');assert pf.schema.names==gate['features'];assert pf.metadata.num_rows==len(meta)==r['rows']
    assert np.array_equal(meta.source_row.to_numpy(),np.arange(len(meta)))
    check={'capture':r['capture_id'],'rows':len(meta),'known_rows':int((meta.binary_target>=0).sum()),'unknown_rows':int((meta.binary_target<0).sum())}
    if r['capture_id'].startswith('iot23_'):
        capture=r['capture_id'][6:];native=pd.read_parquet(ROOT/'data/external/iot23_v2'/capture/'native_features.parquet')
        source=pd.read_parquet(ROOT/'data/external/iot23_v2'/capture/'metadata.parquet')
        matched=meta[meta.unique_flow_id>=0];count=matched.groupby('unique_flow_id').size()
        expected=(native.orig_pkts+native.resp_pkts).fillna(0).to_numpy()
        excess=count.to_numpy()-expected[count.index.to_numpy()]
        assert not np.any(excess>0),(capture,'more matched packets than annotated flow packet count')
        assert np.array_equal(matched.binary_target.to_numpy(),source.binary_target.to_numpy()[matched.unique_flow_id])
        check.update(matched_unique_flows=len(count),flows_matching_exact_packet_count=int(np.sum(excess==0)),flows_with_missing_packets=int(np.sum(excess<0)),packet_count_excess=0)
    checks.append(check)
save_json(REPORTS/'external_data/alignment_independent_checks.json',{'status':'passed','checks':checks,'source_labels_equal_for_unique_matches':True,'no_flow_exceeds_annotated_packet_support':True})
print(json.dumps(checks,indent=2))
