import json
from pathlib import Path
profile = json.loads(Path("/content/gpu_profile.json").read_text())
base = Path("/content/cyber_gpu") / profile.get("result_folder", "results")
for name in ["environment.json", "data_check.json", "progress.json", "completion.json", "failure.json"]:
    path = base / name
    if path.exists():
        print(name, path.read_text())
log = Path("/content/gpu_job.log")
if log.exists():
    print("LOG_TAIL", "\n".join(log.read_text(errors="replace").splitlines()[-8:]))
