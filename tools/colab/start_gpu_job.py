"""Verify/assemble public data and start the isolated GPU worker asynchronously."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

profile = json.loads(Path("/content/gpu_profile.json").read_text())
archive = Path("/content/compact_public_data.tar")
parts = sorted(Path("/content").glob("gpu_part_[0-9][0-9][0-9]"))
with archive.open("wb") as out:
    for part in parts:
        with part.open("rb") as source:
            while data := source.read(8 * 1024 * 1024):
                out.write(data)
with archive.open("rb") as source:
    digest = hashlib.file_digest(source, "sha256").hexdigest()
assert digest == profile["bundle_sha256"], "Transport integrity mismatch"
base = Path("/content/cyber_gpu")
base.mkdir(exist_ok=True)
with tarfile.open(archive) as tar:
    tar.extractall(base, filter="data")
(base / "transport_check.json").write_text(json.dumps({"sha256": digest, "status": "passed"}))
log_path = Path("/content/gpu_job.log")
if profile["version"] == 2 and log_path.exists():
    shutil.copy2(log_path, "/content/gpu_job_v1.log")
output = log_path.open("w")
env = os.environ.copy()
env.update(OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2", MKL_NUM_THREADS="2")
worker = subprocess.Popen(
    ["/content/cyber_gpu_clean/bin/python", "-u", "/content/gpu_runner.py"],
    stdout=output, stderr=subprocess.STDOUT, start_new_session=True, env=env)
Path("/content/gpu_job.pid").write_text(str(worker.pid))
print(json.dumps({"worker_pid": worker.pid, "transport_check": "passed", "job": "started"}))
