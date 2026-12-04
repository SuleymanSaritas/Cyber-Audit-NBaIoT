import hashlib
import json
from pathlib import Path

archive = Path("/content/gpu_results.tar.gz")
with archive.open("rb") as stream:
    digest = hashlib.file_digest(stream, "sha256").hexdigest()
parts = 0
with archive.open("rb") as stream:
    while data := stream.read(64 * 1024 * 1024):
        Path(f"/content/gpu_result_part_{parts:03d}").write_bytes(data)
        parts += 1
info = dict(sha256=digest, bytes=archive.stat().st_size, parts=parts)
Path("/content/gpu_download_manifest.json").write_text(json.dumps(info))
print(info)
