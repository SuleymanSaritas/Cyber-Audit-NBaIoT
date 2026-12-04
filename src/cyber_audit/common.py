from pathlib import Path
import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
WORKSPACE = ROOT.parents[1]
DATA = Path(os.environ.get("CYBER_AUDIT_DATA_DIR") or WORKSPACE / "archive" / "dataset").expanduser()
CACHE = Path(os.environ.get("CYBER_AUDIT_CACHE_DIR") or ROOT / "data" / "processed").expanduser()
ARTIFACTS = Path(os.environ.get("CYBER_AUDIT_ARTIFACTS_DIR") or ROOT / "artifacts").expanduser()
REPORTS = ROOT / "reports"
CONFIG = ROOT / "config" / "protocol_v1.json"


def stamp():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def save_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
    os.replace(temporary, path)


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def log(message):
    print(f"[{stamp()}] {message}", flush=True)
