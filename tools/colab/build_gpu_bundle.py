"""Package only public analytical data, split metadata and baseline settings."""
import json
import tarfile
from pathlib import Path
from cyber_audit.common import ROOT, CACHE, ARTIFACTS, REPORTS, CONFIG, save_json, digest

output = ARTIFACTS / "gpu_transfer"
output.mkdir(parents=True, exist_ok=True)
archive = output / "public_data.tar"
files = [CACHE / "complete.json"]
for folder in sorted(p for p in CACHE.iterdir() if p.is_dir()):
    files.extend(folder.glob("*.parquet"))
    files.extend(folder / f"{name}.npy" for name in ["y", "source", "row", "subtype", "presence"])
with tarfile.open(archive, "w") as tar:
    for path in files:
        tar.add(path, arcname="data/" + str(path.relative_to(CACHE)).replace("\\", "/"))
    tar.add(CONFIG, arcname="baseline_protocol.json")
    for path in (ARTIFACTS / "core").glob("device_*/seed_*/inner_selection.json"):
        relative = path.relative_to(ARTIFACTS / "core")
        tar.add(path, arcname="selection/" + str(relative).replace("\\", "/"))
save_json(REPORTS / "gpu_transfer_manifest.json", {
    "file": str(archive.relative_to(ROOT)), "bytes": archive.stat().st_size,
    "sha256": digest(archive), "public_data_only": True, "oauth_credentials_included": False,
    "files": len(files) + 28})
print(json.dumps({"bytes": archive.stat().st_size, "sha256": digest(archive)}))
