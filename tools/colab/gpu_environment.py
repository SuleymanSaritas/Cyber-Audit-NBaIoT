import importlib.util
import importlib.metadata
import json
import subprocess
from pathlib import Path

info = {"packages": {}, "gpu": subprocess.check_output(
    ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
    text=True).strip()}
for name in ["cupy", "cuml", "cudf", "torch", "numpy", "pyarrow"]:
    if importlib.util.find_spec(name):
        mod = __import__(name)
        info["packages"][name] = getattr(mod, "__version__", "present")
    else:
        info["packages"][name] = None
if info["packages"]["cupy"]:
    import cupy as cp
    assert cp.cuda.runtime.getDeviceCount() > 0
    info["cuda_runtime"] = cp.cuda.runtime.runtimeGetVersion()
    info["cuda_driver"] = cp.cuda.runtime.driverGetVersion()
if info["packages"]["cuml"]:
    import cuml.ensemble
    info["gpu_if_available"] = hasattr(cuml.ensemble, "IsolationForest")
Path("/content/gpu_environment.json").write_text(json.dumps(info, indent=2))
print(json.dumps(info, indent=2))
