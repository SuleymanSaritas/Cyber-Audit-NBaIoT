"""Save non-secret run logs and manifest through the existing session file API."""
import argparse
from pathlib import Path
from colab_cli.common import state
from colab_cli.contents import ContentsClient
p=argparse.ArgumentParser();p.add_argument('destination');args=p.parse_args()
out=Path(args.destination);out.mkdir(parents=True,exist_ok=True)
client=ContentsClient(state.get_session(state.resolve_session('cyber-audit-external')))
for remote,name in [('/content/external_gpu.log','external_gpu.log'),
                    ('/content/external_manifest.json','transfer_manifest.json'),
                    ('/content/external_eval/external_gpu/completion.json','gpu_completion.json')]:
    client.download(remote,str(out/name));print('SAVED',name,flush=True)
try:
    client.download('/content/external_reload_verification.json',str(out/'gpu_reload_verification.json'))
    print('SAVED gpu_reload_verification.json',flush=True)
except Exception:
    print('GPU_RELOAD_CHECK_NOT_AVAILABLE',flush=True)
