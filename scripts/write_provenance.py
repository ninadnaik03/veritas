"""Identify the current implementation without inventing historical commits."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
files = sorted((root / "src/veritas").glob("*.py"))
digest = hashlib.sha256()
for path in files:
    digest.update(path.relative_to(root).as_posix().encode())
    digest.update(path.read_bytes())
snapshot = digest.hexdigest()
run_path = root / "results/hardening/summary.json"
run = json.loads(run_path.read_text(encoding="utf-8"))
run["code_snapshot"] = {"method": "SHA-256 over sorted src/veritas/*.py path and bytes", "sha256": snapshot}
run_path.write_text(json.dumps(run, indent=2), encoding="utf-8")
record = {"original_95pct": "Historical implementation revision unavailable; saved artifact only",
          "confirmation_first_78_5pct": "Historical implementation revision unavailable; archived predictions and summary",
          "confirmation_corrected_88_8pct": "Historical implementation revision unavailable; archived predictions and summary",
          "hardening_93_5pct": run["code_snapshot"]}
(root / "results/experiment_provenance.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
print("Current source snapshot", snapshot[:16])
