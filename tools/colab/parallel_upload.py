"""Three bounded upload streams, each with ordered Jupyter chunks."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from colab_cli.common import state
from colab_cli.contents import ContentsClient

parser = argparse.ArgumentParser()
parser.add_argument("local")
parser.add_argument("--session", required=True)
parser.add_argument("--workers",type=int,default=3)
args = parser.parse_args()
path = Path(args.local)
session = state.get_session(state.resolve_session(args.session))
part_size, chunk_size = 64 * 1024 * 1024, 16 * 1024 * 1024


def upload_part(index):
    start = index * part_size
    length = min(part_size, path.stat().st_size - start)
    remote = f"/content/gpu_part_{index:03d}"
    client = ContentsClient(session)
    done, chunk = 0, 1
    with path.open("rb") as f:
        f.seek(start)
        while done < length:
            data = f.read(min(chunk_size, length - done))
            done += len(data)
            client._request("PUT", remote, json_data={
                "name": remote.rsplit("/", 1)[-1], "path": remote,
                "type": "file", "format": "base64",
                "content": base64.b64encode(data).decode("ascii"),
                "chunk": -1 if done == length else chunk})
            chunk += 1
    return index, length


count = (path.stat().st_size + part_size - 1) // part_size
with ThreadPoolExecutor(max_workers=args.workers) as pool:
    futures = [pool.submit(upload_part, i) for i in range(count)]
    for future in as_completed(futures):
        i, size = future.result()
        print(f"Uploaded part {i+1}/{count}: {size:,} bytes", flush=True)
