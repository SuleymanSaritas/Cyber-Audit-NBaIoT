"""Local analytical catalog over prepared Parquet files."""
import time
import duckdb
from .common import CACHE, REPORTS, read_json, save_json, stamp


def build_catalog():
    inventory = read_json(CACHE / "complete.json")
    connection = duckdb.connect(str(CACHE.parent / "audit.duckdb"))
    connection.execute("SET threads=4")
    connection.execute("SET memory_limit='1GB'")
    pattern = str(CACHE / "*" / "*.parquet").replace("\\", "/").replace("'", "''")
    connection.execute(f"CREATE OR REPLACE VIEW traffic AS SELECT * FROM read_parquet('{pattern}', filename=true)")
    started = time.perf_counter()
    counts = connection.execute(
        "SELECT source_id, COUNT(*) AS rows, SUM(binary_target) AS attack_rows "
        "FROM traffic GROUP BY source_id ORDER BY source_id").fetchall()
    elapsed = time.perf_counter() - started
    expected = {s["source_id"]: s for s in inventory["sources"]}
    assert len(counts) == len(expected) == 89
    for source_id, rows, attack_rows in counts:
        source = expected[source_id]
        assert rows == source["rows"] and attack_rows == rows * source["label"]
    connection.close()
    result = dict(status="passed", catalog="data/audit.duckdb", files=len(counts),
                  rows=sum(r[1] for r in counts), query_seconds=elapsed,
                  csv_bytes=sum(s["bytes"] for s in inventory["sources"]),
                  parquet_bytes=sum(s["parquet_bytes"] for s in inventory["sources"]),
                  scope="single reconciliatory query; not the full RQ5 engineering benchmark",
                  created_utc=stamp())
    save_json(REPORTS / "catalog_check.json", result)
    print(result, flush=True)
