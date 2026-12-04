"""Report categories/counts only; never print candidate secrets or read OAuth token."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[4]
skip = {".venv", ".git", "data", "archive", "artifacts", "__pycache__", "node_modules"}
extensions = {".py", ".ps1", ".sh", ".json", ".md", ".txt", ".ipynb", ".yaml", ".yml"}
rules = {
    "literal_password_assignment": re.compile(r"""(?im)^\s*["']?(?:password|passwd|google_password)["']?\s*[:=]\s*["'][^"'\r\n]+["']"""),
    "google_access_token_shape": re.compile(r"ya29\.[A-Za-z0-9_-]{30,}"),
    "google_refresh_token_shape": re.compile(r"1//[A-Za-z0-9_-]{50,}"),
}
counts = {k: 0 for k in rules}
scanned = 0
for path in root.rglob("*"):
    if any(part in skip for part in path.relative_to(root).parts):
        continue
    if not path.is_file() or path.suffix.lower() not in extensions or path.stat().st_size > 2_000_000:
        continue
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    scanned += 1
    for name, pattern in rules.items():
        counts[name] += bool(pattern.search(text))
result = {
    "scope": "ProjectMaster text/code/report files up to 2 MB; data/artifacts/environments excluded",
    "scanned_files": scanned,
    "files_with_candidate_patterns": counts,
    "oauth_file_content_read": False,
    "password_known_to_agent": False,
    "limitation": "Pattern check, not proof about browser password storage or the entire computer",
}
output = Path(__file__).resolve().parents[2] / "reports" / "credential_check.json"
output.write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps(result, indent=2))
