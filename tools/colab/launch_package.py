import subprocess,sys
from pathlib import Path
p=subprocess.Popen([sys.executable,'/content/package_robust.py'],stdout=Path('/content/package_robust.log').open('w'),stderr=subprocess.STDOUT,start_new_session=True)
print('PACKAGE_WATCHER',p.pid)
