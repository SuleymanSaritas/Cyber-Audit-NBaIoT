import json
import subprocess
from pathlib import Path

root = Path("/content/cyber_gpu/results_v2")
requirements = subprocess.check_output(
    ["/content/cyber_gpu_clean/bin/python", "-m", "pip", "freeze"], text=True)
Path("/content/gpu_requirements.lock.txt").write_text(requirements)
log = Path("/content/gpu_job.log").read_text()
info = {
    "lr_line_search_warnings_v2": log.count("line search failed"),
    "core_cpu_results_modified": False,
    "final_results_complete": json.loads((root / "completion.json").read_text())["complete"],
}
Path("/content/gpu_final_diagnostics.json").write_text(json.dumps(info, indent=2))
print(info)
