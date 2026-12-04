import hashlib,json,subprocess,time,zipfile
from pathlib import Path
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
import requests
from download_external_pilots import OUT
BASE='https://www.kaggle.com/api/v1/datasets/download/ymirsky/network-attack-dataset-kitsune/'
FILES=['OS Scan/OS_Scan_dataset.csv','OS Scan/OS_Scan_labels.csv','Fuzzing/Fuzzing_dataset.csv','Fuzzing/Fuzzing_labels.csv']
def get(name):
    url=BASE+quote(name,safe='');folder=OUT/'kitsune/raw'/name.split('/')[0].replace(' ','_').lower();folder.mkdir(parents=True,exist_ok=True)
    path=folder/(name.rsplit('/',1)[-1]+'.zip')
    if not path.exists():
        temp=path.with_suffix('.zip.part')
        subprocess.run(['curl.exe','--fail','--location','--silent','--show-error','--retry','2','--connect-timeout','20','--max-time','1200','--output',str(temp),url],check=True)
        assert zipfile.is_zipfile(temp)
        temp.replace(path)
    with zipfile.ZipFile(path) as z:
        bad=z.testzip();assert bad is None
        members=[{'name':a.filename,'bytes':a.file_size,'crc32':f'{a.CRC:08x}'} for a in z.infolist()]
    with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    result={'url':url,'path':path.relative_to(OUT).as_posix(),'bytes':path.stat().st_size,'sha256':sha,'zip_members':members,'retrieved_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
    print('AUTHOR_DOWNLOAD_COMPLETE',name,path.stat().st_size,flush=True);return result
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=2) as pool: records=list(pool.map(get,FILES))
    manifest={'dataset':'Kitsune Network Attack, author-published Kaggle copy','publisher':'ymirsky','doi':'10.24432/C5D90Q','source':'https://www.kaggle.com/datasets/ymirsky/network-attack-dataset-kitsune','license_basis':'UCI catalog CC BY 4.0; retain original attribution','files':records,'total_bytes':sum(r['bytes'] for r in records),'selection':'complete OS Scan and Fuzzing feature/label files selected before scoring','semantic_feature_alignment_verified':False,'model_evaluation_performed':False,'caveat':'same extractor/research lineage as N-BaIoT; stronger institutional independence requires IoT-23 or another collector'}
    (OUT/'kitsune/manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print('KITSUNE_AUTHOR_PILOT_READY',manifest['total_bytes'],flush=True)
