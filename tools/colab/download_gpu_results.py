import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from colab_cli.common import state
from colab_cli.contents import ContentsClient

parser = argparse.ArgumentParser()
parser.add_argument("destination")
parser.add_argument("--session", required=True)
args = parser.parse_args()
destination = Path(args.destination)
destination.mkdir(parents=True, exist_ok=True)
session = state.get_session(state.resolve_session(args.session))
client = ContentsClient(session)
client.download("/content/gpu_download_manifest.json", str(destination / "download_manifest.json"))
manifest = json.loads((destination / "download_manifest.json").read_text())


def download(index):
    out = destination / f"part_{index:03d}"
    ContentsClient(session).download(f"/content/gpu_result_part_{index:03d}", str(out))
    return index


with ThreadPoolExecutor(max_workers=3) as pool:
    for future in as_completed([pool.submit(download, i) for i in range(manifest["parts"])]):
        print("Downloaded result part", future.result() + 1, "/", manifest["parts"], flush=True)
archive = destination / "gpu_results.tar.gz"
with archive.open("wb") as output:
    for i in range(manifest["parts"]):
        with (destination / f"part_{i:03d}").open("rb") as source:
            while data := source.read(8 * 1024 * 1024):
                output.write(data)
with archive.open("rb") as source:
    assert hashlib.file_digest(source, "sha256").hexdigest() == manifest["sha256"]
print("GPU result archive SHA256 verified", flush=True)
