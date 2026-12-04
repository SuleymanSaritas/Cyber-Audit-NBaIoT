import json
from pathlib import Path
base=Path('/content/cyber_gpu/robust_results')
for name in ['progress.json','completion.json','failure.json']:
    if (base/name).exists(): print(name,(base/name).read_text())
log=Path('/content/robust.log')
if log.exists(): print('\n'.join(log.read_text(errors='replace').splitlines()[-9:]))
