import json
from concurrent.futures import ThreadPoolExecutor
from download_external_pilots import OUT,download
BASE='https://archive.ics.uci.edu/ml/machine-learning-databases/00516/'
items=[]
for folder,name in [('os_scan','OS Scan'),('fuzzing','Fuzzing')]:
    for suffix in ['dataset','labels']:
        filename=f'{name}_{suffix}.csv.gz'
        items.append((BASE+folder+'/'+filename.replace(' ','%20'),OUT/'kitsune/raw'/folder/filename))
with ThreadPoolExecutor(max_workers=2) as pool:records=list(pool.map(download,items))
manifest={'dataset':'Kitsune Network Attack official UCI selected complete scenarios','doi':'10.24432/C5D90Q','license':'CC BY 4.0 per UCI','source':BASE,'selection':'OS Scan and Fuzzing, before model scoring','files':records,'total_bytes':sum(r['bytes'] for r in records),'model_evaluation_performed':False,'semantic_feature_alignment_verified':False,'caveat':'same feature-extraction lineage and overlapping authors with N-BaIoT; not independent measurement methodology'}
(OUT/'kitsune/manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('KITSUNE_DOWNLOAD_COMPLETE',manifest['total_bytes'],flush=True)
