"""Refit final models for one complete device, independently of saved model objects."""
import time
import numpy as np
import pyarrow.parquet as pq
from .common import ARTIFACTS, REPORTS, CONFIG, read_json, save_json, stamp, log
from .experiment import Dataset, fit_checked, score_indices
from .models import make_model, threshold


def reproduce(device=1):
    data, cfg = Dataset(), read_json(CONFIG)
    checks = []
    for seed in cfg["seeds"]:
        for kind in ["lr", "rf", "if"]:
            folder = ARTIFACTS / "core" / f"device_{device}" / f"seed_{seed}" / kind
            result = read_json(folder / "result.json")
            with np.load(folder / "fit_sample.npz") as sample:
                xs, ys = [], []
                for did in np.unique(sample["device"]):
                    ix = sample["index"][sample["device"] == did]
                    xs.append(np.asarray(data.arrays[int(did)]["X"][ix]))
                    ys.append(np.asarray(data.arrays[int(did)]["y"][ix]))
                x, y = np.concatenate(xs), np.concatenate(ys)
            start = time.perf_counter()
            model = fit_checked(make_model(kind, result["parameter"], seed, cfg["threads"], cfg["trees"]), x, y)
            index = np.arange(len(data.arrays[device]["y"]))
            new_score = score_indices(model, kind, data, device, index, cfg["score_batch"])
            old_score = pq.read_table(folder / "predictions.parquet", columns=["score"])["score"].to_numpy()
            max_difference = float(np.max(np.abs(new_score - old_score)))
            if max_difference > cfg["numerical_tolerances"]["refit_scores"]:
                raise AssertionError((kind, seed, max_difference))
            with np.load(folder / "calibration.npz") as cal:
                new_cal = score_indices(model, kind, data, result["calibration_device"], cal["index"], cfg["score_batch"])
                assert abs(threshold(new_cal) - result["threshold"]) <= cfg["numerical_tolerances"]["refit_scores"]
            checks.append(dict(device=device, seed=seed, model=kind, maximum_score_difference=max_difference,
                               seconds=time.perf_counter() - start))
            log(f"REPRODUCED device={device} seed={seed} {kind}, max difference {max_difference:.3g}")
    save_json(REPORTS / "refit_reproduction.json", dict(status="passed", checks=checks,
              clean_environment=False, scope="nine final models of one device; saved samples and selected settings",
              not_repeated="inner hyperparameter search and remaining eight devices",
              created_utc=stamp()))
