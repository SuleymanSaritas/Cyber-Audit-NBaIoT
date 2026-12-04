"""Deduplicate original float64 vectors for transport; retain every logical row."""
import tarfile
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from cyber_audit.common import CACHE, ARTIFACTS, REPORTS, CONFIG, digest, read_json, save_json

inventory = read_json(CACHE / "complete.json")
devices = inventory["devices"]
base = ARTIFACTS / "gpu_transfer" / "compact"
base.mkdir(parents=True, exist_ok=True)
hashes = np.concatenate([np.load(CACHE / str(d["device_id"]) / "hash.npy", mmap_mode="r") for d in devices])
_, first, inverse = np.unique(hashes, return_index=True, return_inverse=True)
order = np.argsort(first)
first = first[order]
old_to_new = np.empty(len(order), dtype=np.int32)
old_to_new[order] = np.arange(len(order), dtype=np.int32)
inverse = old_to_new[inverse]
del hashes, old_to_new, order
features = np.lib.format.open_memmap(base / "unique_features.npy", mode="w+", dtype="float32",
                                    shape=(len(first), len(inventory["features"])))
start = 0
for d in devices:
    did, end = d["device_id"], start + d["rows"]
    pos = np.flatnonzero((first >= start) & (first < end))
    x = np.load(CACHE / str(did) / "X.npy", mmap_mode="r")
    for offset in range(0, len(pos), 50000):
        selected = pos[offset:offset + 50000]
        features[selected] = x[first[selected] - start].astype(np.float32)
    np.save(base / f"rowmap_{did}.npy", inverse[start:end])
    start = end
features.flush()
parts = []
for start in range(0, len(first), 100000):
    x = features[start:start + 100000]
    table = pa.table({name: pa.array(x[:, i]) for i, name in enumerate(inventory["features"])})
    path = base / f"unique_{start:08d}.parquet"
    pq.write_table(table, path, compression="zstd", compression_level=5)
    parts.append(path)
archive = base.parent / "compact_public_data.tar"
with tarfile.open(archive, "w") as tar:
    tar.add(CACHE / "complete.json", arcname="inventory.json")
    tar.add(CONFIG, arcname="baseline_protocol.json")
    for path in parts:
        tar.add(path, arcname="unique/" + path.name)
    for d in devices:
        did = str(d["device_id"])
        tar.add(base / f"rowmap_{did}.npy", arcname=f"data/{did}/rowmap.npy")
        for name in ["y", "source", "row", "subtype", "presence"]:
            tar.add(CACHE / did / f"{name}.npy", arcname=f"data/{did}/{name}.npy")
    for path in (ARTIFACTS / "core").glob("device_*/seed_*/inner_selection.json"):
        tar.add(path, arcname="selection/" + path.relative_to(ARTIFACTS / "core").as_posix())
manifest = dict(bytes=archive.stat().st_size, sha256=digest(archive), logical_rows=inventory["total_rows"],
                unique_vectors=len(first), feature_transport_dtype="float32",
                hash_identity="original float64 SHA256, preserved through rowmap",
                no_test_rows_removed=True, credentials_included=False)
save_json(REPORTS / "gpu_compact_manifest.json", manifest)
print(manifest, flush=True)
