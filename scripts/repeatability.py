"""Check semantic output hashes across independent processes."""
import json
import subprocess
import sys
from pathlib import Path

code = "from veritas.engine import verify; print(verify({'response_id':'repeat','response':'Acme reported revenue of 8 million euros in 2025.','sources':[{'id':'annual','text':'Acme reported revenue of 8 million euros in 2025.'}]})['result_hash'])"
hashes = [subprocess.check_output([sys.executable, "-c", code], text=True).strip().splitlines()[-1] for _ in range(2)]
result = {"processes": 2, "hashes": hashes, "identical": hashes[0] == hashes[1]}
Path("results/repeatability.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps(result, indent=2))
