import requests,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'sources/extractor_history';root.mkdir(parents=True,exist_ok=True)
s=requests.Session()
commits=s.get('https://api.github.com/repos/ymirsky/Kitsune-py/commits',params={'path':'netStat.py','per_page':100},timeout=30).json()
for c in commits:
    sha=c['sha'];t=s.get(f'https://raw.githubusercontent.com/ymirsky/Kitsune-py/{sha}/netStat.py',timeout=30).text
    (root/f'netStat_{sha}.py').write_text(t,encoding='utf-8')
    print(sha,c['commit']['author']['date'],[a.strip() for a in t.splitlines() if 'return np.concatenate' in a],flush=True)
(root/'commits.json').write_text(json.dumps(commits,indent=2),encoding='utf-8')
