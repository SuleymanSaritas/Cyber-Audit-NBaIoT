import tarfile
from pathlib import Path
import json

root = Path("/content/cyber_gpu")
profile = json.loads(Path("/content/gpu_profile.json").read_text())
results = root / profile.get("result_folder", "results")
completion = results / "completion.json"
assert completion.exists() and json.loads(completion.read_text())["complete"]
with tarfile.open("/content/gpu_results.tar.gz", "w:gz", compresslevel=1) as archive:
    archive.add(results, arcname="gpu_extension")
    archive.add(root / "transport_check.json", arcname="gpu_extension/transport_check.json")
    archive.add("/content/gpu_profile.json", arcname="gpu_extension/gpu_profile.json")
    archive.add("/content/gpu_runner.py", arcname="gpu_extension/gpu_runner.py")
    archive.add("/content/gpu_job.log", arcname="gpu_extension/gpu_job.log")
    if Path("/content/gpu_job_v1.log").exists():
        archive.add("/content/gpu_job_v1.log", arcname="gpu_extension/gpu_job_v1.log")
        archive.add(root / "results/completion.json", arcname="gpu_extension/v1_completion.json")
        archive.add(root / "results/gpu_summary.csv", arcname="gpu_extension/v1_gpu_summary.csv")
print({"archive_bytes": Path("/content/gpu_results.tar.gz").stat().st_size})
