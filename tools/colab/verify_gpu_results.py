"""Reconstruct GPU-produced metrics locally; no local model retraining."""
import json
import hashlib
import shutil
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from cyber_audit.common import ARTIFACTS, REPORTS, CACHE, save_json
from cyber_audit.models import metrics

base = ARTIFACTS / "gpu_extension"
out = REPORTS / "colab_gpu"
out.mkdir(exist_ok=True)
rows, checks = [], []
profile_hash = hashlib.sha256((base / "gpu_profile.json").read_bytes()).hexdigest()
for path in sorted(base.glob("budget_*/device_*/seed_*/*/result.json")):
    result = json.loads(path.read_text())
    assert result["profile_sha256"] == profile_hash
    assert result["cpu_fallback"] is False and result["gpu_class"].startswith("cuml.")
    table = pq.read_table(path.parent / "predictions.parquet").to_pandas()
    rebuilt = metrics(table.binary_target.to_numpy(), table.score.to_numpy(), result["threshold"])
    for field in ["ap", "roc_auc", "pr_auc", "recall", "fpr", "precision", "n", "tn", "fp", "fn", "tp"]:
        if result[field] is None:
            assert rebuilt[field] is None
        else:
            assert np.isclose(rebuilt[field], result[field], rtol=0, atol=1e-12), (path, field)
    did, cal = result["device_id"], result["calibration_device"]
    for name, key in [("source_id", "source"), ("source_row", "row"), ("binary_target", "y"), ("subtype", "subtype")]:
        np.testing.assert_array_equal(table[name], np.load(CACHE / str(did) / f"{key}.npy", mmap_mode="r"))
    with np.load(path.parent / "fit_sample.npz") as sample:
        assert len(sample["index"]) <= result["budget"]
        assert not set(sample["device"]) & {did, cal}
        blocked = (1 << (did - 1)) | (1 << (cal - 1))
        for source_device in np.unique(sample["device"]):
            ix = sample["index"][sample["device"] == source_device]
            presence = np.load(CACHE / str(source_device) / "presence.npy", mmap_mode="r")
            assert not np.any(presence[ix] & blocked)
            assert len(ix) == len(np.unique(ix))
        if result["model"] == "if":
            assert np.all(sample["y"] == 0)
        else:
            other = path.parent.parent / ("rf" if result["model"] == "lr" else "lr") / "fit_sample.npz"
            with np.load(other) as matched:
                np.testing.assert_array_equal(sample["device"], matched["device"])
                np.testing.assert_array_equal(sample["index"], matched["index"])
        if result["budget"] == 25000:
            local = ARTIFACTS / "core" / f"device_{did}" / f"seed_{result['seed']}" / result["model"] / "fit_sample.npz"
            with np.load(local) as matched:
                np.testing.assert_array_equal(sample["device"], matched["device"])
                np.testing.assert_array_equal(sample["index"], matched["index"])
    with np.load(path.parent / "calibration.npz") as calibration:
        presence = np.load(CACHE / str(cal) / "presence.npy", mmap_mode="r")
        assert not np.any(presence[calibration["index"]] & (1 << (did - 1)))
        assert float(np.quantile(calibration["score"], .99, method="higher")) == result["threshold"]
    rows.append(result)
    checks.append(str(path.relative_to(base)))
assert len(rows) == 162
frame = pd.DataFrame(rows)
assert frame.groupby(["budget", "device_id", "model"]).size().eq(3).all()
for name in ["gpu_runs.csv", "gpu_summary.csv", "gpu_device_means.csv", "cpu_gpu_comparison.json",
             "environment.json", "completion.json", "gpu_telemetry.csv", "data_check.json", "transport_check.json"]:
    if (base / name).exists():
        shutil.copy2(base / name, out / name)
telemetry = pd.read_csv(base / "gpu_telemetry.csv")
assert telemetry.gpu_util_percent.max() > 0
save_json(out / "verification.json", {
    "status": "passed", "verified_runs": len(rows), "matched_local_baseline_samples": 81,
    "metrics_tolerance": 1e-12, "all_test_rows_preserved": True,
    "gpu_peak_util_percent": int(telemetry.gpu_util_percent.max()),
    "gpu_peak_memory_mib": int(telemetry.memory_mib.max()),
    "cpu_fallback": False, "profile_sha256": profile_hash})
print(json.dumps(json.loads((out / "verification.json").read_text()), indent=2))
