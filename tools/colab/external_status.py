import tempfile
from pathlib import Path
from colab_cli.common import state
from colab_cli.contents import ContentsClient
s=state.get_session(state.resolve_session('cyber-audit-external'));c=ContentsClient(s)
for remote in ['/content/gpu_install.log','/content/external_gpu.log','/content/external_eval/external_gpu/completion.json','/content/gpu_download_manifest.json']:
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'status'
        try:c.download(remote,str(p));print(remote,'\n'.join(p.read_text(errors='replace').splitlines()[-6:]))
        except Exception:print(remote,'not available')
