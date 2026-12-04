"""One bounded pass over trusted local Kaggle files; no download/source comparison."""
import hashlib
import time
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.parquet as pq
from .common import DATA, CACHE, REPORTS, digest, read_json, save_json, stamp, log


def vector_hashes(x):
    # Float64, original feature order, little endian, signed zero normalised.
    canonical = np.ascontiguousarray(x, dtype="<f8").copy()
    if not np.isfinite(canonical).all():
        raise ValueError("Nonfinite feature: abort rather than silently change rows.")
    canonical[canonical == 0] = 0.0
    return np.frombuffer(
        b"".join(hashlib.sha256(row).digest() for row in canonical),
        dtype="V32",
    ).copy()


def prepare():
    complete = CACHE / "complete.json"
    if complete.exists():
        log("Prepared cache already complete; reusing recorded local dataset.")
        return read_json(complete)
    started = time.perf_counter()
    CACHE.mkdir(parents=True, exist_ok=True)
    devices = pd.read_csv(DATA / "device_info.csv")
    summary = pd.read_csv(DATA / "data_summary.csv")
    summary.columns = summary.columns.str.strip()
    summary["File Name"] = summary["File Name"].str.strip()
    feature_names = pd.read_csv(DATA / "features.csv")["Feature Name"].tolist()
    assert len(feature_names) == 115 and len(set(feature_names)) == 115
    sources, device_records = [], []
    subtypes = ["benign", "gafgyt.combo", "gafgyt.junk", "gafgyt.scan",
                "gafgyt.tcp", "gafgyt.udp", "mirai.ack", "mirai.scan",
                "mirai.syn", "mirai.udp", "mirai.udpplain"]
    sid = 0
    for device in devices.sort_values("DeviceName").itertuples(index=False):
        did, name = int(device.DeviceID), device.DeviceName
        folder = CACHE / str(did)
        marker = folder / "complete.json"
        if marker.exists():
            record = read_json(marker)
            sources.extend(record["sources"])
            device_records.append(record["device"])
            sid = max(s["source_id"] for s in sources) + 1
            log(f"Reuse prepared device {did}: {name}")
            continue
        subset = summary[summary["File Name"].str.startswith(f"{did}.")]
        expected = int(subset["Data Count"].sum())
        folder.mkdir(exist_ok=True)
        arrays = {
            "X": np.lib.format.open_memmap(folder / "X.npy", mode="w+", dtype="<f8", shape=(expected, 115)),
            "y": np.lib.format.open_memmap(folder / "y.npy", mode="w+", dtype="u1", shape=(expected,)),
            "source": np.lib.format.open_memmap(folder / "source.npy", mode="w+", dtype="i2", shape=(expected,)),
            "row": np.lib.format.open_memmap(folder / "row.npy", mode="w+", dtype="i4", shape=(expected,)),
            "subtype": np.lib.format.open_memmap(folder / "subtype.npy", mode="w+", dtype="u1", shape=(expected,)),
            "hash": np.lib.format.open_memmap(folder / "hash.npy", mode="w+", dtype="V32", shape=(expected,)),
        }
        offset, benign, local_sources = 0, 0, []
        minimum, maximum = np.full(115, np.inf), np.full(115, -np.inf)
        for entry in subset.sort_values("File Name").to_dict("records"):
            path = DATA / entry["File Name"]
            subtype = path.name[len(str(did)) + 1:-4]
            if subtype not in subtypes:
                raise ValueError(f"Unknown filename {path.name}")
            label, code = int(subtype != "benign"), subtypes.index(subtype)
            reader = pacsv.open_csv(path,
                read_options=pacsv.ReadOptions(block_size=16 * 1024 * 1024),
                convert_options=pacsv.ConvertOptions(column_types={c: pa.float64() for c in feature_names}))
            if reader.schema.names != feature_names:
                raise ValueError(f"Feature order mismatch: {path.name}")
            out = folder / (path.stem + ".parquet")
            n = 0
            writer = None
            try:
                for batch in reader:
                    x = batch.to_pandas().to_numpy(dtype=np.float64)
                    if not np.isfinite(x).all():
                        raise ValueError(f"Nonfinite data: {path.name}")
                    h = vector_hashes(x)
                    end = offset + len(x)
                    if end > expected:
                        raise ValueError("More rows than local summary: allocation refused")
                    arrays["X"][offset:end] = x
                    arrays["y"][offset:end] = label
                    arrays["source"][offset:end] = sid
                    arrays["row"][offset:end] = np.arange(n + 1, n + len(x) + 1)
                    arrays["subtype"][offset:end] = code
                    arrays["hash"][offset:end] = h
                    minimum = np.minimum(minimum, x.min(axis=0))
                    maximum = np.maximum(maximum, x.max(axis=0))
                    table = pa.Table.from_batches([batch])
                    table = table.append_column("source_id", pa.array(np.full(len(x), sid, dtype=np.int16)))
                    table = table.append_column("source_row", pa.array(np.arange(n + 1, n + len(x) + 1, dtype=np.int32)))
                    table = table.append_column("binary_target", pa.array(np.full(len(x), label, dtype=np.uint8)))
                    if writer is None:
                        writer = pq.ParquetWriter(out, table.schema, compression="zstd")
                    writer.write_table(table)
                    offset, n = end, n + len(x)
            finally:
                if writer:
                    writer.close()
            if n != int(entry["Data Count"]):
                raise ValueError(f"Row count mismatch: {path.name}: {n}")
            benign += n if label == 0 else 0
            source = dict(source_id=sid, filename=path.name, device_id=did,
                          subtype=subtype, label=label, rows=n, bytes=path.stat().st_size,
                          sha256=digest(path), parquet=str(out.relative_to(CACHE)),
                          parquet_bytes=out.stat().st_size)
            local_sources.append(source)
            sid += 1
        assert offset == expected
        for a in arrays.values():
            a.flush()
        del arrays
        device_record = dict(device_id=did, name=name, rows=expected, benign=benign,
                             attack=expected - benign,
                             constant_features=[feature_names[i] for i in np.flatnonzero(minimum == maximum)])
        save_json(marker, {"device": device_record, "sources": local_sources})
        sources.extend(local_sources)
        device_records.append(device_record)
        log(f"Prepared device {did}: {name}, {expected:,} rows")
    log("Building cross-device exact-vector membership index")
    hashes = np.concatenate([np.load(CACHE / str(d["device_id"]) / "hash.npy", mmap_mode="r")
                             for d in device_records])
    unique, inverse = np.unique(hashes, return_inverse=True)
    membership = np.zeros(len(unique), dtype=np.uint16)
    start = 0
    for d in device_records:
        end = start + d["rows"]
        np.bitwise_or.at(membership, inverse[start:end], np.uint16(1 << (d["device_id"] - 1)))
        start = end
    start = 0
    for d in device_records:
        end = start + d["rows"]
        np.save(CACHE / str(d["device_id"]) / "presence.npy", membership[inverse[start:end]])
        start = end
    result = dict(created_utc=stamp(), source="Kaggle local copy, accepted on user instruction",
                  source_url=None, external_verification="skipped_user_requested",
                  features=feature_names, subtypes=subtypes, sources=sources, devices=device_records,
                  total_rows=len(hashes), unique_vectors=len(unique),
                  duplicate_rows=len(hashes) - len(unique),
                  cross_device_vectors=int(np.count_nonzero((membership & (membership - 1)) != 0)),
                  nonfinite_values=0, prepare_seconds=time.perf_counter() - started,
                  hash_policy="SHA256 over ordered little-endian float64 bytes; -0 normalised; NaN/Inf rejected")
    save_json(complete, result)
    save_json(REPORTS / "data_inventory.json", result)
    log(f"Data ready: {len(hashes):,} rows, {len(unique):,} unique vectors")
    return result
