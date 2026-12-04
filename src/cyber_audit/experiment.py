import os
import time
import warnings
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import psutil
import pyarrow as pa
import pyarrow.parquet as pq
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import average_precision_score
from threadpoolctl import threadpool_limits
from .common import ROOT, CACHE, ARTIFACTS, REPORTS, CONFIG, digest, read_json, save_json, stamp, log
from .models import make_model, scores, threshold, metrics


class Dataset:
    def __init__(self):
        self.inventory = read_json(CACHE / "complete.json")
        self.ids = [d["device_id"] for d in self.inventory["devices"]]
        self.names = {d["device_id"]: d["name"] for d in self.inventory["devices"]}
        self.arrays = {i: {key: np.load(CACHE / str(i) / f"{key}.npy", mmap_mode="r")
                           for key in ["X", "y", "source", "row", "subtype", "presence"]}
                       for i in self.ids}

    @staticmethod
    def bits(ids):
        return sum(1 << (int(i) - 1) for i in ids)

    def eligible(self, did, blocked=(), label=None):
        a = self.arrays[did]
        keep = (a["presence"] & self.bits(blocked)) == 0
        if label is not None:
            keep &= a["y"] == label
        return np.flatnonzero(keep)

    def sample(self, ids, blocked, budget, seed, benign_only=False):
        rng = np.random.default_rng(seed)
        pools = [(did, label, self.eligible(did, blocked, label))
                 for did in ids for label in ([0] if benign_only else [0, 1])]
        quotas = np.zeros(len(pools), dtype=int)
        remaining = budget
        # Equal device/class quotas; redistribute only capacity that is actually available.
        while remaining and any(q < len(p[2]) for q, p in zip(quotas, pools)):
            active = [i for i, (q, p) in enumerate(zip(quotas, pools)) if q < len(p[2])]
            per = max(1, remaining // len(active))
            for i in active:
                take = min(per, len(pools[i][2]) - quotas[i], remaining)
                quotas[i] += take
                remaining -= take
        rows, devices, xs, ys, detail = [], [], [], [], []
        for q, (did, label, candidates) in zip(quotas, pools):
            ix = np.sort(rng.choice(candidates, int(q), replace=False))
            rows.append(ix)
            devices.append(np.full(q, did, dtype=np.int16))
            xs.append(np.asarray(self.arrays[did]["X"][ix]))
            ys.append(np.asarray(self.arrays[did]["y"][ix]))
            detail.append(dict(device=did, label=label, eligible=len(candidates), sampled=int(q)))
        if not xs or not sum(map(len, xs)):
            raise ValueError("No fitting records remain after overlap exclusion")
        return dict(X=np.concatenate(xs), y=np.concatenate(ys),
                    device=np.concatenate(devices), index=np.concatenate(rows), quotas=detail)

    def validation(self, ids, blocked, limit, seed):
        rng = np.random.default_rng(seed)
        result = []
        for did in ids:
            eligible = self.eligible(did, blocked)
            ix = np.sort(rng.choice(eligible, min(limit, len(eligible)), replace=False))
            y = np.asarray(self.arrays[did]["y"][ix])
            if len(np.unique(y)) != 2:
                raise ValueError(f"Inner validation device {did} has insufficient class support")
            result.append((did, ix, np.asarray(self.arrays[did]["X"][ix]), y))
        return result


def save_sample(path, sample):
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, device=sample["device"], index=sample["index"], y=sample["y"])


def fit_checked(model, x, y):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        with threadpool_limits(limits=4):
            model.fit(x, y)
    if any(issubclass(w.category, ConvergenceWarning) for w in caught):
        raise RuntimeError("LR did not converge under registered iteration budget")
    return model


def pilot():
    data = Dataset()
    test, cal = data.ids[:2]
    fit = [i for i in data.ids if i not in (test, cal)]
    measures = []
    for budget in (25000, 100000):
        sample = data.sample(fit, [test, cal], budget, 17)
        for kind, param in [("lr", 1.0), ("rf", 24), ("if", None)]:
            x, y = sample["X"], sample["y"]
            if kind == "if":
                x, y = x[y == 0], y[y == 0]
            start = time.perf_counter()
            model = fit_checked(make_model(kind, param, 17), x, y)
            elapsed = time.perf_counter() - start
            # Resource measurement only: no held-out score, no performance-driven selection.
            measures.append(dict(budget=budget, model=kind, rows=len(x), fit_seconds=elapsed,
                                 rss_bytes=psutil.Process().memory_info().rss))
            log(f"Pilot {kind}, budget {budget}: {elapsed:.1f}s")
    save_json(REPORTS / "pilot_resources.json", {"measures": measures, "created_utc": stamp(),
               "test_performance_accessed": False})
    return measures


def freeze():
    if CONFIG.exists():
        log("Registered configuration exists; preserving it")
        return
    measured = read_json(REPORTS / "pilot_resources.json")
    # Resource choice registered before any outer test performance is accessed.
    # 25k keeps all nine devices, three seeds and full calibration/test scoring.
    config = dict(version=1, created_utc=stamp(), status="frozen_before_outer_test_scores",
        dataset_inventory_sha256=digest(CACHE / "complete.json"),
        device_order=Dataset().ids, calibration_offset=1, seeds=[17, 42, 2026],
        supervised_budget=25000, if_benign_budget=25000, inner_group_folds=3,
        inner_validation_max_rows_per_device=10000,
        inner_validation_policy="uniform without replacement, natural class prevalence, outer pair excluded",
        sample_policy="balanced device/binary class quotas; capacity redistributed; matched LR/RF",
        score_batch=50000, threads=4, trees=200, lr_C=[0.1, 1.0], rf_depth=[12, 24],
        rf_min_samples_leaf=5, if_max_samples=256,
        lr_transform="sign(x)*log1p(abs(x)); train-fitted StandardScaler",
        if_transform="fixed sign(x)*log1p(abs(x)); no learned scaling",
        nonfinite_policy="abort; no imputation, no silent exclusions", predictors="inventory.features only",
        exact_overlap_policy="fit excludes calibration/test hash matches; calibration excludes test matches; test unchanged; inner fit excludes validation matches too",
        hash_policy="SHA256, ordered float64 little endian, signed zero normalisation",
        calibration=dict(benign_only=True, quantile=0.99, method="higher", flag="score > threshold"),
        primary_metric="average_precision", aggregation="equal device weights; seeds averaged within device",
        unsupported_metric_policy="NA with reason, no zero substitution",
        uncertainty="descriptive nine-device table; no row-based significance test",
        resource_decision="25,000 rows per fit to prioritise complete 81-run core today; reduced from proposal ceiling before outer results",
        pilot=measured,
        secondary=dict(calibration_targets=[0.001, 0.05], alternative_calibration_offset=2,
                       training_budgets=[25000, 100000], exclude_longest_decay=True,
                       common_subtypes=True, retain_overlap_reference=True,
                       random_row_split=[0.6, 0.2, 0.2]),
        numerical_tolerances=dict(metric_reconstruction=1e-12, refit_scores=1e-10),
        user_scope="main experiment today; trusted local Kaggle data; proposal continuation and project presentation; no defence",
        approval_and_ethics="not evidenced by local files; not inferred")
    save_json(CONFIG, config)
    log(f"Protocol frozen: {digest(CONFIG)}")


def score_indices(model, kind, data, did, ix, batch):
    result = np.empty(len(ix), dtype=np.float64)
    for start in range(0, len(ix), batch):
        end = min(start + batch, len(ix))
        x = np.asarray(data.arrays[did]["X"][ix[start:end]])
        with threadpool_limits(limits=4), joblib.parallel_backend("threading", n_jobs=4):
            result[start:end] = scores(model, kind, x)
    return result


def select(data, fit_ids, blocked, seed, cfg, run_dir):
    cv = []
    all_candidates = {"lr": cfg["lr_C"], "rf": cfg["rf_depth"]}
    totals = {(k, p): [] for k, ps in all_candidates.items() for p in ps}
    for fold in range(3):
        val_ids = fit_ids[fold::3]
        train_ids = [i for i in fit_ids if i not in val_ids]
        sample = data.sample(train_ids, blocked + val_ids, cfg["supervised_budget"], seed + fold * 1009)
        if len(np.unique(sample["y"])) != 2:
            raise ValueError("Inner fitting class absent")
        save_sample(run_dir / f"inner_{fold}_sample.npz", sample)
        validation = data.validation(val_ids, blocked, cfg["inner_validation_max_rows_per_device"],
                                     seed + fold * 2017)
        np.savez_compressed(run_dir / f"inner_{fold}_validation.npz",
                            **{str(d): ix for d, ix, _, _ in validation})
        for kind, parameters in all_candidates.items():
            for parameter in parameters:
                start = time.perf_counter()
                model = fit_checked(make_model(kind, parameter, seed, cfg["threads"], cfg["trees"]),
                                    sample["X"], sample["y"])
                values = []
                for did, ix, x, y in validation:
                    score = scores(model, kind, x)
                    ap = float(average_precision_score(y, score))
                    totals[(kind, parameter)].append(ap)
                    values.append({"device_id": did, "n": len(y), "ap": ap})
                cv.append(dict(fold=fold, model=kind, parameter=parameter, devices=values,
                               fit_rows=len(sample["y"]), quotas=sample["quotas"],
                               seconds=time.perf_counter() - start))
    selected = {kind: max(parameters, key=lambda p: np.mean(totals[(kind, p)]))
                for kind, parameters in all_candidates.items()}
    save_json(run_dir / "inner_selection.json",
              {"selected": selected, "details": cv,
               "candidate_device_mean_ap": {f"{k}:{p}": float(np.mean(v)) for (k, p), v in totals.items()}})
    return selected


def evaluate_model(data, cfg, test, cal, fit_ids, seed, kind, parameter, seed_dir):
    run_id = f"device_{test}_seed_{seed}_{kind}"
    folder = seed_dir / kind
    folder.mkdir(parents=True, exist_ok=True)
    result_path = folder / "result.json"
    config_hash = digest(CONFIG)
    if result_path.exists():
        old = read_json(result_path)
        if old.get("status") == "complete" and old.get("config_sha256") == config_hash:
            log(f"Resume: {run_id} complete")
            return old
    start = time.perf_counter()
    sample = data.sample(fit_ids, [test, cal],
                         cfg["if_benign_budget"] if kind == "if" else cfg["supervised_budget"],
                         seed, benign_only=kind == "if")
    save_sample(folder / "fit_sample.npz", sample)
    model = fit_checked(make_model(kind, parameter, seed, cfg["threads"], cfg["trees"]),
                        sample["X"], sample["y"])
    fit_seconds = time.perf_counter() - start
    model_path = folder / "model.joblib"
    joblib.dump(model, model_path, compress=3)
    cal_ix = data.eligible(cal, [test], label=0)
    score_start = time.perf_counter()
    cal_score = score_indices(model, kind, data, cal, cal_ix, cfg["score_batch"])
    cut = threshold(cal_score)
    np.savez_compressed(folder / "calibration.npz", index=cal_ix, score=cal_score)
    test_ix = np.arange(len(data.arrays[test]["y"]))
    score = score_indices(model, kind, data, test, test_ix, cfg["score_batch"])
    a = data.arrays[test]
    table = pa.table({"source_id": np.asarray(a["source"]), "source_row": np.asarray(a["row"]),
                      "binary_target": np.asarray(a["y"]), "subtype": np.asarray(a["subtype"]),
                      "score": score, "prediction": score > cut})
    pq.write_table(table, folder / "predictions.parquet", compression="zstd")
    result = metrics(a["y"], score, cut)
    result.update(run_id=run_id, status="complete", device_id=test, device_name=data.names[test],
                  calibration_device=cal, fitting_devices=fit_ids, model=kind, seed=seed,
                  parameter=parameter, fitting_rows=len(sample["y"]), quotas=sample["quotas"],
                  calibration_rows=len(cal_ix), calibration_fpr=float(np.mean(cal_score > cut)),
                  calibration_excluded_overlap=int(np.sum(data.arrays[cal]["y"] == 0) - len(cal_ix)),
                  fit_seconds=fit_seconds, score_seconds=time.perf_counter() - score_start,
                  total_seconds=time.perf_counter() - start,
                  rss_bytes=psutil.Process().memory_info().rss, config_sha256=config_hash,
                  model_sha256=digest(model_path), inventory_sha256=cfg["dataset_inventory_sha256"],
                  completed_utc=stamp())
    result["subtype_recall"] = {s: (float(np.mean(score[a["subtype"] == i] > cut))
                                      if np.any(a["subtype"] == i) else None)
                                for i, s in enumerate(data.inventory["subtypes"]) if i != 0}
    result["threshold_sensitivity"] = {
        str(target): dict(threshold=threshold(cal_score, 1 - target),
                         fpr=float(np.mean(score[a["y"] == 0] > threshold(cal_score, 1 - target))),
                         recall=float(np.mean(score[a["y"] == 1] > threshold(cal_score, 1 - target))))
        for target in [0.001, 0.05]}
    save_json(result_path, result)
    log(f"DONE {run_id}: AP={result['ap']:.4f}, recall={result['recall']:.4f}, FPR={result['fpr']:.4f}, {result['total_seconds']:.1f}s")
    return result


def run(devices=None, seeds=None):
    cfg = read_json(CONFIG)
    if digest(CACHE / "complete.json") != cfg["dataset_inventory_sha256"]:
        raise ValueError("Dataset inventory changed after registration")
    data = Dataset()
    manifest = []
    for pos, test in enumerate(data.ids):
        if devices and test not in devices:
            continue
        cal = data.ids[(pos + 1) % 9]
        fit_ids = [i for i in data.ids if i not in (test, cal)]
        assert len(fit_ids) == 7 and len(set(fit_ids + [test, cal])) == 9
        for seed in cfg["seeds"]:
            if seeds and seed not in seeds:
                continue
            run_dir = ARTIFACTS / "core" / f"device_{test}" / f"seed_{seed}"
            run_dir.mkdir(parents=True, exist_ok=True)
            log(f"START device={test} calibration={cal} seed={seed}")
            selection = run_dir / "inner_selection.json"
            selected = read_json(selection)["selected"] if selection.exists() else select(
                data, fit_ids, [test, cal], seed, cfg, run_dir)
            for kind in ["lr", "rf", "if"]:
                try:
                    result = evaluate_model(data, cfg, test, cal, fit_ids, seed, kind, selected.get(kind), run_dir)
                    manifest.append(result["run_id"])
                except Exception as error:
                    save_json(run_dir / kind / "failure.json",
                              dict(error=repr(error), created_utc=stamp(), config_sha256=digest(CONFIG)))
                    raise
            save_json(REPORTS / "progress.json",
                      {"complete": len(list((ARTIFACTS / "core").glob("device_*/seed_*/*/result.json"))),
                       "expected": 81, "last_device": test, "last_seed": seed, "updated_utc": stamp()})
    return manifest
