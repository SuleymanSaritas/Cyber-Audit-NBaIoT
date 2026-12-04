import json,tempfile
from pathlib import Path
from colab_cli.common import state
from colab_cli.contents import ContentsClient
s=state.get_session(state.resolve_session('cyber-audit-robust'));c=ContentsClient(s)
for name in ['progress.json','completion.json','failure.json']:
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/name
        try: c.download('/content/cyber_gpu/robust_results/'+name,str(p));print(name,p.read_text())
        except Exception: print(name,'not available')
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'log'
    c.download('/content/robust.log',str(p));print('\n'.join(p.read_text(errors='replace').splitlines()[-12:]))
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'package_log'
    try:
        c.download('/content/package_robust.log',str(p));print('PACKAGE','\n'.join(p.read_text(errors='replace').splitlines()[-8:]))
    except Exception: pass
