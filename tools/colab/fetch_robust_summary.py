from pathlib import Path
from colab_cli.common import state
from colab_cli.contents import ContentsClient
s=state.get_session(state.resolve_session('cyber-audit-robust'));c=ContentsClient(s)
out=Path('/mnt/c/Users/Suleyman/Desktop/ProjectMaster/Cyber_Audit_Codex_Project/Cyber_Audit_Codex/reports/robustness')
c.download('/content/cyber_gpu/robust_results/runs.csv',str(out/'remote_runs_unverified.csv'))
c.download('/content/cyber_gpu/robust_results/reload_verification.json',str(out/'reload_verification.json'))
print('SUMMARY_DOWNLOADED')
