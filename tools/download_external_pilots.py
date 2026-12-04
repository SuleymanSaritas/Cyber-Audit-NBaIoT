"""Pin selected complete public captures, annotations and metadata. Never execute captures."""
import hashlib,json,time,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin,unquote,urlparse
from html.parser import HTMLParser
import requests

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parents[1]/'archive/external_datasets'
BASE='https://mcfp.felk.cvut.cz/publicDatasets/IoT-23-Dataset-v2/'
CAPTURES=['CTU-Honeypot-Capture-4-1','CTU-Honeypot-Capture-5-1','CTU-IoT-Malware-Capture-8-1','CTU-IoT-Malware-Capture-20-1','CTU-IoT-Malware-Capture-34-1']
class Links(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a': self.links.extend(v for k,v in attrs if k=='href')
def links(url):
    r=requests.get(url,timeout=(15,60));r.raise_for_status();p=Links();p.feed(r.text)
    return [urljoin(url,h) for h in p.links if not h.startswith('?')]
def download(item):
    url,path=item;path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        temp=path.with_suffix(path.suffix+'.part')
        if url.startswith('https://mcfp.felk.cvut.cz/'):
            subprocess.run(['curl.exe','--fail','--location','--silent','--show-error','--retry','2','--connect-timeout','20','--max-time','300','--output',str(temp),url],check=True)
            temp.replace(path)
        else:
            _requests_download(url,path,temp)
    with path.open('rb') as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
    record={'url':url,'path':path.relative_to(OUT).as_posix(),'bytes':path.stat().st_size,'sha256':sha,'retrieved_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
    print('DOWNLOADED',record['path'],record['bytes'],flush=True);return record
def _requests_download(url,path,temp):
        for attempt in range(3):
            try:
                with requests.get(url,stream=True,timeout=(15,90)) as r:
                    r.raise_for_status();expected=r.headers.get('Content-Length');n=0
                    with temp.open('wb') as f:
                        for chunk in r.iter_content(1024*1024):
                            f.write(chunk);n+=len(chunk)
                    if expected: assert n==int(expected)
                temp.replace(path);break
            except Exception:
                if attempt==2: raise
                time.sleep(2)
def main():
    root=OUT/'iot23_v2/raw';items=[(BASE+'README.md',root/'DATASET_README.md')]
    for capture in CAPTURES:
        url=BASE+capture+'/'
        for u in links(url):
            name=unquote(urlparse(u).path.rsplit('/',1)[-1])
            if name=='README.md' or name.endswith(('.labeled','.config')):
                items.append((u,root/capture/name))
        for u in links(url+'pcap/'):
            name=unquote(urlparse(u).path.rsplit('/',1)[-1])
            if name.endswith(('.pcap','.pcapng')):items.append((u,root/capture/name))
    with ThreadPoolExecutor(max_workers=3) as pool: records=list(pool.map(download,items))
    manifest={'dataset':'IoT-23 official v2 selected complete captures','source':BASE,'version_caveat':'official v2 marked work in progress; these exact downloaded bytes are pinned','selection':'five complete captures selected by public size and scenario diversity before model evaluation; not full-dataset representative','excluded_capture':{'name':'CTU-Honeypot-Capture-7-1','reason':'PCAP 1.28GB and labels 0.94GB repeatedly exceeded bounded transfer timeout; partial files are not pilot inputs'},'captures':CAPTURES,'files':records,'total_bytes':sum(r['bytes'] for r in records),'model_evaluation_performed':False,'feature_115_conversion_complete':False}
    target=OUT/'iot23_v2/manifest.json';target.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print('IOT23_DOWNLOAD_COMPLETE',len(records),manifest['total_bytes'],flush=True)
if __name__=='__main__':main()
