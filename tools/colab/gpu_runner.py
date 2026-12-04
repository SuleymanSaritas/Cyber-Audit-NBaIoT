"""GPU-native extension. Host CPU handles metadata/files, never estimator fallback."""
import gc
import hashlib
import json
import os
import pickle
import shutil
import subprocess
import tarfile
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import cupy as cp
import cudf
import cuml
from cuml.ensemble import IsolationForest, RandomForestClassifier
from cuml.linear_model import LogisticRegression

BASE = Path("/content/cyber_gpu")
OUT = BASE / "results"
PROFILE = json.loads(Path("/content/gpu_profile.json").read_text())
OUT = BASE / PROFILE.get("result_folder", "results")
OUT.mkdir(parents=True, exist_ok=True)
PROFILE_HASH = hashlib.sha256(Path("/content/gpu_profile.json").read_bytes()).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, indent=2, allow_nan=False))
    temp.replace(path)


def sync():
    cp.cuda.runtime.deviceSynchronize()


def measure(fn):
    sync()
    start = time.perf_counter()
    value = fn()
    sync()
    return value, time.perf_counter() - start


def gpu_metrics(y, score, cut):
    assert isinstance(score, cp.ndarray)
    if not bool(cp.isfinite(score).all()):
        raise RuntimeError("Nonfinite GPU scores")
    y = cp.asarray(y, dtype=cp.int32)
    pred = score > cut
    tn = int(cp.sum((y == 0) & ~pred))
    fp = int(cp.sum((y == 0) & pred))
    fn = int(cp.sum((y == 1) & ~pred))
    tp = int(cp.sum((y == 1) & pred))
    ratio = lambda a, b: a / b if b else None
    order = cp.argsort(score)[::-1]
    sy, ss = y[order], score[order]
    ends = cp.flatnonzero(cp.concatenate((ss[:-1] != ss[1:], cp.asarray([True]))))
    tps = cp.cumsum(sy, dtype=cp.int64)[ends]
    fps = ends + 1 - tps
    if tp + fn and tn + fp:
        recall = tps / (tp + fn)
        precision = tps / (tps + fps)
        r = cp.concatenate((cp.asarray([0.]), recall))
        p = cp.concatenate((cp.asarray([1.]), precision))
        ap = float(cp.sum(cp.diff(r) * precision))
        pr_auc = float(cp.trapezoid(p, r))
        roc = float(cp.trapezoid(cp.concatenate((cp.asarray([0.]), recall)),
                                 cp.concatenate((cp.asarray([0.]), fps / (tn + fp)))))
    else:
        ap = pr_auc = roc = None
    return dict(n=len(y), tn=tn, fp=fp, fn=fn, tp=tp, ap=ap, pr_auc=pr_auc, roc_auc=roc,
                recall=ratio(tp, tp + fn), fpr=ratio(fp, tn + fp),
                precision=ratio(tp, tp + fp), threshold=cut)


class Data:
    def __init__(self):
        self.inventory = json.loads((BASE / "inventory.json").read_text())
        self.ids = [d["device_id"] for d in self.inventory["devices"]]
        # cuDF performs Parquet decoding on GPU; only the unique matrix stays resident.
        parts = [str(p) for p in sorted((BASE / "unique").glob("*.parquet"))]
        frame = cudf.read_parquet(parts, columns=self.inventory["features"])
        self.unique = cp.asarray(frame.to_cupy(), dtype=cp.float32, order="F")
        assert self.unique.shape[1] == 115 and bool(cp.isfinite(self.unique).all())
        del frame
        self.meta = {}
        self.rowmaps = {}
        for did in self.ids:
            folder = BASE / "data" / str(did)
            self.meta[did] = {k: np.load(folder / f"{k}.npy", mmap_mode="r")
                              for k in ["y", "source", "row", "subtype", "presence", "rowmap"]}
            self.rowmaps[did] = cp.asarray(self.meta[did]["rowmap"])
        self.names = {d["device_id"]: d["name"] for d in self.inventory["devices"]}

    def x(self, did, ix):
        return self.unique[self.rowmaps[did][cp.asarray(ix)]]

    def eligible(self, did, blocked=(), label=None):
        bits = sum(1 << (i - 1) for i in blocked)
        a = self.meta[did]
        keep = (a["presence"] & bits) == 0
        if label is not None:
            keep &= a["y"] == label
        return np.flatnonzero(keep)

    def sample(self, fit, blocked, budget, seed, benign=False):
        rng = np.random.default_rng(seed)
        pools = [(did, label, self.eligible(did, blocked, label))
                 for did in fit for label in ([0] if benign else [0, 1])]
        quotas = np.zeros(len(pools), dtype=int)
        remaining = budget
        while remaining and any(q < len(p[2]) for q, p in zip(quotas, pools)):
            active = [i for i, (q, p) in enumerate(zip(quotas, pools)) if q < len(p[2])]
            per = max(1, remaining // len(active))
            for i in active:
                take = min(per, len(pools[i][2]) - quotas[i], remaining)
                quotas[i] += take
                remaining -= take
        xx, yy, dd, ii, details = [], [], [], [], []
        for q, (did, label, candidates) in zip(quotas, pools):
            ix = np.sort(rng.choice(candidates, int(q), replace=False))
            xx.append(self.x(did, ix))
            yy.append(cp.asarray(self.meta[did]["y"][ix], dtype=cp.int32))
            dd.append(np.full(q, did, dtype=np.int16))
            ii.append(ix)
            details.append(dict(device=did, label=label, eligible=len(candidates), sampled=int(q)))
        return cp.asfortranarray(cp.concatenate(xx)), cp.concatenate(yy), np.concatenate(dd), np.concatenate(ii), details


def make(kind, parameter, seed):
    if kind == "lr":
        model = LogisticRegression(C=float(parameter), max_iter=1500, tol=PROFILE["gpu_lr"]["tol"],
                                   penalty_normalized=True, output_type="cupy")
    elif kind == "rf":
        model = RandomForestClassifier(n_estimators=200, min_samples_leaf=5,
            max_depth=int(parameter), n_bins=128, n_streams=1, random_state=seed, output_type="cupy")
    else:
        model = IsolationForest(n_estimators=200, max_samples=256, random_state=seed,
                                contamination="auto", output_type="cupy")
    assert type(model).__module__.startswith("cuml.")
    return {"model": model, "kind": kind,
            "compute_dtype": PROFILE["gpu_lr"].get("compute_dtype", "float32") if kind == "lr" else "float32"}


def transform(bundle, x, fit=False):
    if bundle["kind"] == "rf":
        return x
    if bundle.get("compute_dtype") == "float64":
        x = x.astype(cp.float64)
    x = cp.sign(x) * cp.log1p(cp.abs(x))
    if bundle["kind"] == "lr":
        if fit:
            bundle["mean"] = cp.mean(x, axis=0)
            bundle["std"] = cp.std(x, axis=0)
            bundle["std"][bundle["std"] == 0] = 1
        x = (x - bundle["mean"]) / bundle["std"]
    return cp.asfortranarray(x)


def fit(bundle, x, y):
    bundle["model"].fit(transform(bundle, x, fit=True), y)
    return bundle


def predict(bundle, x):
    x = transform(bundle, x)
    result = (-bundle["model"].score_samples(x) if bundle["kind"] == "if"
              else bundle["model"].predict_proba(x)[:, 1])
    if not isinstance(result, cp.ndarray):
        raise RuntimeError("GPU output required; CPU fallback prohibited")
    return result.astype(cp.float64)


def score_device(bundle, data, did, ix):
    out = cp.empty(len(ix), dtype=cp.float64)
    for start in range(0, len(ix), PROFILE["batch_rows"]):
        chunk = ix[start:start + PROFILE["batch_rows"]]
        out[start:start + len(chunk)] = predict(bundle, data.x(did, chunk))
    return out


def gpu_selftest():
    from sklearn.metrics import average_precision_score, roc_auc_score, precision_recall_curve, auc
    for y, s in [([0, 0, 1, 1], [.1, .6, .6, .9]), ([0, 1, 0, 1], [.5]*4)]:
        m = gpu_metrics(cp.asarray(y), cp.asarray(s), .6)
        p, r, _ = precision_recall_curve(y, s)
        assert abs(m["ap"] - average_precision_score(y, s)) < 1e-12
        assert abs(m["roc_auc"] - roc_auc_score(y, s)) < 1e-12
        assert abs(m["pr_auc"] - auc(r, p)) < 1e-12
    x = cp.random.RandomState(17).normal(size=(1000, 8)).astype(cp.float32)
    y = (x[:, 0] > 0).astype(cp.int32)
    tests = {}
    for kind, parameter in [("lr", .1), ("rf", 12), ("if", None)]:
        bundle = fit(make(kind, parameter, 17), x if kind != "if" else x[y == 0],
                     y if kind != "if" else y[y == 0])
        s = predict(bundle, x)
        assert bool(cp.isfinite(s).all()) and s.shape == (1000,)
        tests[kind] = {"module": type(bundle["model"]).__module__, "output": type(s).__module__}
    return tests


def telemetry(stop, records):
    while not stop.is_set():
        p = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used",
                            "--format=csv,noheader,nounits"], capture_output=True, text=True)
        if p.returncode == 0:
            values = p.stdout.strip().split(",")
            records.append(dict(time=time.time(), gpu_util_percent=int(values[0]), memory_mib=int(values[1])))
        stop.wait(.5)


def cpu_benchmark(bundle, x, y, x_test):
    # Bounded, explicitly labelled comparison; the main sweep stays on GPU.
    from sklearn.ensemble import RandomForestClassifier as CPU_RF, IsolationForest as CPU_IF
    from sklearn.linear_model import LogisticRegression as CPU_LR
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import FunctionTransformer, StandardScaler
    kind = bundle["kind"]
    signed = lambda z: np.sign(z) * np.log1p(np.abs(z))
    if kind == "rf":
        model = CPU_RF(n_estimators=200, min_samples_leaf=5, max_depth=bundle["model"].max_depth,
                       random_state=17, n_jobs=2)
    elif kind == "lr":
        model = make_pipeline(FunctionTransformer(signed), StandardScaler(),
                               CPU_LR(C=bundle["model"].C, max_iter=1500, tol=PROFILE["gpu_lr"]["tol"]))
    else:
        model = make_pipeline(FunctionTransformer(signed),
                               CPU_IF(n_estimators=200, max_samples=256, random_state=17, n_jobs=2))
    host_x, host_y, host_test = cp.asnumpy(x), cp.asnumpy(y), cp.asnumpy(x_test)
    if bundle.get("compute_dtype") == "float64":
        host_x, host_test = host_x.astype(np.float64), host_test.astype(np.float64)
    t = time.perf_counter()
    model.fit(host_x, host_y)
    fit_time = time.perf_counter() - t
    t = time.perf_counter()
    _ = -model.score_samples(host_test) if kind == "if" else model.predict_proba(host_test)[:, 1]
    return dict(cpu_fit_seconds=fit_time, cpu_predict_50000_seconds=time.perf_counter() - t,
                scope="one device/seed, same float32 rows, 2 CPU threads; estimators differ from cuML")


def main():
    started = time.perf_counter()
    tests = gpu_selftest()
    environment = dict(cuml=cuml.__version__, cupy=cp.__version__, cudf=cudf.__version__,
        gpu=subprocess.check_output(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], text=True).strip(),
        selftests=tests, cpu_fallback=False)
    save(OUT / "environment.json", environment)
    data = Data()
    save(OUT / "data_check.json", {"logical_rows": sum(len(a["y"]) for a in data.meta.values()),
         "unique_gpu_vectors": len(data.unique), "gpu_feature_bytes": data.unique.nbytes,
         "feature_dtype": str(data.unique.dtype), "test_rows_removed": 0})
    stop, samples = threading.Event(), []
    watcher = threading.Thread(target=telemetry, args=(stop, samples), daemon=True)
    watcher.start()
    results, comparisons = [], []
    if PROFILE.get("reuse_unchanged_from"):
        old_comparisons = json.loads((BASE / PROFILE["reuse_unchanged_from"] / "cpu_gpu_comparison.json").read_text())
        comparisons = [c for c in old_comparisons if c["model"] in PROFILE["reuse_models"]]
    try:
        for budget in PROFILE["training_budgets"]:
            for pos, test in enumerate(data.ids):
                cal = data.ids[(pos + 1) % len(data.ids)]
                fitting = [i for i in data.ids if i not in [test, cal]]
                for seed in PROFILE["seeds"]:
                    selected = json.loads((BASE / "selection" / f"device_{test}" /
                        f"seed_{seed}" / "inner_selection.json").read_text())["selected"]
                    supervised = data.sample(fitting, [test, cal], budget, seed)
                    for kind in ["lr", "rf", "if"]:
                        folder = OUT / f"budget_{budget}" / f"device_{test}" / f"seed_{seed}" / kind
                        folder.mkdir(parents=True, exist_ok=True)
                        if kind in PROFILE.get("reuse_models", []) and not (folder / "result.json").exists():
                            original = BASE / PROFILE["reuse_unchanged_from"] / f"budget_{budget}" / f"device_{test}" / f"seed_{seed}" / kind
                            shutil.copytree(original, folder, dirs_exist_ok=True)
                            reused = json.loads((folder / "result.json").read_text())
                            reused["source_profile_sha256"] = reused["profile_sha256"]
                            reused["profile_sha256"] = PROFILE_HASH
                            reused["reused_unchanged_from"] = str(original.relative_to(BASE))
                            save(folder / "result.json", reused)
                        if (folder / "result.json").exists():
                            results.append(json.loads((folder / "result.json").read_text()))
                            continue
                        x, y, devices, ix, quotas = (data.sample(fitting, [test, cal], budget, seed, True)
                                                     if kind == "if" else supervised)
                        bundle, fit_seconds = measure(lambda: fit(make(kind, selected.get(kind), seed), x, y))
                        cal_ix = data.eligible(cal, [test], 0)
                        cal_scores, cal_seconds = measure(lambda: score_device(bundle, data, cal, cal_ix))
                        cut = float(cp.quantile(cal_scores, .99, method="higher"))
                        test_ix = np.arange(len(data.meta[test]["y"]))
                        test_scores, test_seconds = measure(lambda: score_device(bundle, data, test, test_ix))
                        m, metric_seconds = measure(lambda: gpu_metrics(cp.asarray(data.meta[test]["y"]), test_scores, cut))
                        m.update(budget=budget, device_id=test, device_name=data.names[test], calibration_device=cal,
                            fitting_devices=fitting, seed=seed, model=kind, parameter=selected.get(kind),
                            fit_rows=len(y), quotas=quotas, calibration_rows=len(cal_ix),
                            calibration_fpr=float(cp.mean(cal_scores > cut)), fit_seconds=fit_seconds,
                            calibration_seconds=cal_seconds, test_seconds=test_seconds,
                            gpu_metric_seconds=metric_seconds, gpu_class=type(bundle["model"]).__module__,
                            prediction_array="cupy.ndarray", feature_dtype="float32", cpu_fallback=False,
                            profile_sha256=PROFILE_HASH, compute_dtype=bundle["compute_dtype"])
                        np.savez_compressed(folder / "fit_sample.npz", device=devices, index=ix, y=cp.asnumpy(y))
                        np.savez_compressed(folder / "calibration.npz", index=cal_ix, score=cp.asnumpy(cal_scores))
                        a = data.meta[test]
                        pq.write_table(pa.table({"source_id": a["source"], "source_row": a["row"],
                            "binary_target": a["y"], "subtype": a["subtype"],
                            "score": cp.asnumpy(test_scores)}), folder / "predictions.parquet", compression="zstd")
                        with (folder / "gpu_model.pkl").open("wb") as f:
                            pickle.dump(bundle, f, protocol=5)
                        if test == 1 and seed == 17:
                            benchmark_ix = np.random.default_rng(17).choice(test_ix, 50000, replace=False)
                            bx = data.x(test, benchmark_ix)
                            _, gpu_benchmark = measure(lambda: predict(bundle, bx))
                            c = cpu_benchmark(bundle, x, y, bx)
                            c.update(model=kind, budget=budget, gpu_fit_seconds=fit_seconds,
                                gpu_predict_50000_seconds=gpu_benchmark,
                                fit_workflow_speed_ratio=c["cpu_fit_seconds"] / fit_seconds)
                            comparisons.append(c)
                            save(OUT / "cpu_gpu_comparison.json", comparisons)
                        save(folder / "result.json", m)
                        results.append(m)
                        save(OUT / "progress.json", {"completed": len(results), "expected": PROFILE["expected_runs"],
                                                     "last": [budget, test, seed, kind]})
                        print("GPU_DONE", budget, test, seed, kind, round(m["ap"], 6), flush=True)
                        del bundle, test_scores, cal_scores
                    del supervised
                    gc.collect()
        save(OUT / "completion.json", {"complete": len(results) == PROFILE["expected_runs"],
             "completed_runs": len(results), "expected_runs": PROFILE["expected_runs"],
             "reused_unchanged_runs": sum("reused_unchanged_from" in r for r in results),
             "newly_executed_runs": sum("reused_unchanged_from" not in r for r in results),
             "seconds": time.perf_counter() - started, "cpu_fallback": False})
    finally:
        stop.set()
        watcher.join(timeout=5)
        telemetry_frame = pd.DataFrame(samples)
        if PROFILE.get("reuse_unchanged_from"):
            old_telemetry = pd.read_csv(BASE / PROFILE["reuse_unchanged_from"] / "gpu_telemetry.csv")
            old_telemetry["phase"] = "v1"
            telemetry_frame["phase"] = "v2"
            telemetry_frame = pd.concat([old_telemetry, telemetry_frame], ignore_index=True)
        telemetry_frame.to_csv(OUT / "gpu_telemetry.csv", index=False)
    frame = pd.DataFrame(results)
    frame.to_csv(OUT / "gpu_runs.csv", index=False)
    agg = frame.groupby(["budget", "device_id", "model"])[["ap", "recall", "fpr", "fit_seconds", "test_seconds"]].mean()
    agg.to_csv(OUT / "gpu_device_means.csv")
    agg.groupby(["budget", "model"]).mean().to_csv(OUT / "gpu_summary.csv")
    print("GPU_SWEEP_COMPLETE", len(results), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        save(OUT / "failure.json", {"error_type": type(error).__name__, "error": str(error)})
        raise
