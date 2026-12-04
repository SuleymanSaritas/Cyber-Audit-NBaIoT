"""Non-secret file transport/status using the existing private CLI session."""
import argparse,tempfile,base64
from pathlib import Path
from colab_cli.common import state
from colab_cli.contents import ContentsClient
p=argparse.ArgumentParser();p.add_argument('mode',choices=['upload','status','evidence','error_log']);p.add_argument('root');args=p.parse_args()
root=Path(args.root);c=ContentsClient(state.get_session(state.resolve_session('cyber-audit-mixed-v1')))
if args.mode=='upload':
    for local,remote in [('config/gpu_profile_v2.json','gpu_profile.json'),('tools/colab/gpu_runner.py','gpu_runner.py'),('tools/colab/mixed_gpu_runner.py','mixed_gpu_runner.py'),('artifacts/mixed_experiment_v1/transfer_manifest.json','mixed_manifest.json')]:
        c._request('PUT','/content/'+remote,json_data={'name':remote,'path':'/content/'+remote,'type':'file','format':'base64','content':base64.b64encode((root/local).read_bytes()).decode('ascii')});print('UPLOADED',remote,flush=True)
elif args.mode=='status':
    for remote in ['mixed_gpu.log','mixed_eval/results/completion.json','gpu_download_manifest.json']:
        with tempfile.TemporaryDirectory() as t:
            dest=Path(t)/'status'
            try:c.download('/content/'+remote,str(dest));print(remote,'\n'.join(dest.read_text(errors='replace').splitlines()[-6:]),flush=True)
            except Exception:print(remote,'NOT_AVAILABLE',flush=True)
elif args.mode=='error_log':
    c.download('/content/mixed_gpu.log',str(root/'reports/mixed_experiment_v1/first_attempt_gpu.log'));print('FIRST_ERROR_LOG_SAVED',flush=True)
else:
    out=root/'reports/mixed_experiment_v1'
    for remote,name in [('mixed_gpu.log','gpu.log'),('mixed_eval/results/completion.json','gpu_completion.json')]:
        c.download('/content/'+remote,str(out/name));print('DOWNLOADED',name,flush=True)
