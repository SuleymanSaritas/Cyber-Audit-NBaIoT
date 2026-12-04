from pathlib import Path
from colab_cli.common import state
from colab_cli.contents import ContentsClient
root=Path('/mnt/c/Users/Suleyman/Desktop/ProjectMaster/Cyber_Audit_Codex_Project/Cyber_Audit_Codex/artifacts/robustness')
s=state.get_session(state.resolve_session('cyber-audit-robust'));c=ContentsClient(s)
for variant in ['no_longest','alternate_calibration']:
    for kind in ['lr','rf','if']:
        rel=f'{variant}/device_1/seed_17/{kind}'
        folder=root/rel;folder.mkdir(parents=True,exist_ok=True)
        for name in ['result.json','evidence.npz']:
            c.download('/content/cyber_gpu/robust_results/'+rel+'/'+name,str(folder/name))
    if variant=='alternate_calibration':
        c.download('/content/cyber_gpu/robust_results/'+variant+'/device_1/seed_17/selection.json',str(root/variant/'device_1/seed_17/selection.json'))
print('PROBE_DOWNLOADED_6_RECORDS')
