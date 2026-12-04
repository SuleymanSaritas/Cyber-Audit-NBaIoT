"""Isolated remote GPU environment; never install into the existing Colab kernel."""
import json
import subprocess
import sys
from pathlib import Path

root = Path("/content/cyber_gpu_clean")
log = Path("/content/gpu_install.log")
commands = [
    [sys.executable, "-m", "pip", "install", "-q", "virtualenv"],
    [sys.executable, "-m", "virtualenv", str(root)],
    [str(root / "bin/python"), "-m", "pip", "install", "cuml-cu13==26.10.0", "cudf-cu13==26.10.0", "pyarrow", "scikit-learn", "joblib"],
]
with log.open("w") as stream:
    for command in commands:
        process = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
        if process.returncode:
            print(log.read_text()[-6000:])
            raise RuntimeError("GPU environment installation failed")
check = subprocess.run([str(root / "bin/python"), "-c",
    "import cupy,cuml; from cuml.ensemble import IsolationForest,RandomForestClassifier; "
    "from cuml.linear_model import LogisticRegression; "
    "assert cupy.cuda.runtime.getDeviceCount()>0; "
    "print('GPU_READY',cuml.__version__,cupy.__version__)"],
    capture_output=True, text=True)
print(check.stdout)
if check.returncode:
    print(check.stderr[-4000:])
    raise RuntimeError("GPU-native estimator imports failed")
print("Isolated GPU environment ready")
