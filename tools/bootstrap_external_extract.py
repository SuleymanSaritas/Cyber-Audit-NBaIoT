import requests,hashlib,json
from pathlib import Path
from download_kitsune_author import get
base=Path(__file__).resolve().parents[1]/'sources/extractor_history'
sha=requests.get('https://api.github.com/repos/ymirsky/Kitsune-py/commits/master',timeout=30).json()['sha']
(base/'pinned_commit.json').write_text(json.dumps({'sha':sha}))
for name in ['AfterImage.py','FeatureExtractor.py','LICENSE','netStat.py']:
    r=requests.get(f'https://raw.githubusercontent.com/ymirsky/Kitsune-py/{sha}/{name}',timeout=30);r.raise_for_status();(base/name).write_bytes(r.content)
    print(name,len(r.content),hashlib.sha256(r.content).hexdigest(),flush=True)
r=get('OS Scan/OS_Scan_pcap.pcapng');(base/'pcap_download.json').write_text(json.dumps(r,indent=2))
