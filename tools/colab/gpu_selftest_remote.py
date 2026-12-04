import subprocess
import sys

process = subprocess.run(["/content/cyber_gpu_clean/bin/python", "-c",
    "import sys; sys.path.insert(0,'/content'); from gpu_runner import gpu_selftest; print(gpu_selftest())"],
    capture_output=True, text=True)
print(process.stdout)
if process.returncode:
    print(process.stderr[-5000:])
    raise RuntimeError("GPU-native selftest failed")
