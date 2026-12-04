import requests
from concurrent.futures import ThreadPoolExecutor
urls=[
'https://archive.ics.uci.edu/static/public/516/kitsune+network+attack+dataset.zip',
'https://archive.ics.uci.edu/static/public/516/os_scan/OS%20Scan_dataset.csv.gz',
'https://archive.ics.uci.edu/ml/machine-learning-databases/00516/os_scan/OS%20Scan_dataset.csv.gz',
'https://archive.ics.uci.edu/static/public/516/ssl_renegotiation/SSL%20Renegotiation_labels.csv']
def probe(u):
    try:
        with requests.get(u,headers={'Range':'bytes=0-1023'},stream=True,timeout=(10,35)) as r:
            print(u,r.status_code,dict((k,v) for k,v in r.headers.items() if k.lower() in ['content-length','content-range','content-type','accept-ranges']),r.raw.read(16).hex(),flush=True)
    except Exception as e:print(u,type(e).__name__,flush=True)
with ThreadPoolExecutor(max_workers=4) as p:list(p.map(probe,urls))
