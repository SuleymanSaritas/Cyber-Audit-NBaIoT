"""Bounded-memory Jupyter Contents API upload using the authenticated official CLI."""
import argparse
import base64
import json
import time
from pathlib import Path
from colab_cli.common import state
from colab_cli.contents import ContentsClient

parser = argparse.ArgumentParser()
parser.add_argument("local")
parser.add_argument("remote")
parser.add_argument("--session", required=True)
args = parser.parse_args()
client = ContentsClient(state.get_session(state.resolve_session(args.session)))
path = Path(args.local)
size, done, chunk = path.stat().st_size, 0, 1
started = time.monotonic()
with path.open("rb") as source:
    while data := source.read(16 * 1024 * 1024):
        done += len(data)
        payload = {"name": args.remote.rsplit("/", 1)[-1], "path": args.remote,
                   "type": "file", "format": "base64",
                   "content": base64.b64encode(data).decode("ascii"),
                   "chunk": -1 if done == size else chunk}
        client._request("PUT", args.remote, json_data=payload)
        if chunk % 8 == 0 or done == size:
            print(json.dumps({"uploaded_bytes": done, "total_bytes": size,
                              "seconds": round(time.monotonic() - started, 1)}), flush=True)
        chunk += 1
