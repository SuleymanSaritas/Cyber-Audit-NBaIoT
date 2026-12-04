"""Small connection/hardware test; no training and no private data."""
import json
import os
import platform
import shutil
import subprocess
from pathlib import Path

gpu = None
if shutil.which("nvidia-smi"):
    result = subprocess.run(
        ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
        capture_output=True, text=True, check=False)
    gpu = result.stdout.strip() if result.returncode == 0 else None
info = {"connected": True, "platform": platform.platform(),
        "python": platform.python_version(), "logical_cpus": os.cpu_count(),
        "gpu": gpu, "scope": "connection smoke test only"}
output = Path("/content/cyber_audit_connection.json")
output.write_text(json.dumps(info, indent=2), encoding="utf-8")
print(json.dumps(info, indent=2))
