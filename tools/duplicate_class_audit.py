import json
import numpy as np
import pandas as pd
from cyber_audit.common import CACHE,REPORTS
inv=json.loads((CACHE/'complete.json').read_text());rows=[]
for label in [0,1]:
    vectors=[];within=0;logical=0
    for d in inv['devices']:
        folder=CACHE/str(d['device_id']);y=np.load(folder/'y.npy',mmap_mode='r');h=np.load(folder/'hash.npy',mmap_mode='r')
        part=h[y==label];unique=np.unique(part);vectors.append(unique);within+=len(unique);logical+=len(part)
    u,counts=np.unique(np.concatenate(vectors),return_counts=True)
    rows.append({'label':'benign' if label==0 else 'attack','logical_rows':logical,'unique_vectors':len(u),
        'within_device_redundant_rows':logical-within,'additional_cross_device_redundant_rows':within-len(u),
        'unique_vectors_present_on_multiple_devices':int(np.sum(counts>1))})
pd.DataFrame(rows).to_csv(REPORTS/'robustness/duplicates_by_binary_label.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False))
