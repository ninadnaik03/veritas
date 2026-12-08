"""Build an auditable source-and-artifact ZIP without caches or secrets."""
import hashlib
import json
import re
import shutil
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
package = root / "submission/package/veritas"
archive = root / "submission/VERITAS_Submission.zip"
package.mkdir(parents=True, exist_ok=True)
directories = ["src", "frontend", "datasets", "results", "reports", "tests", "scripts", "docs", ".github", "submission/screenshots"]
singles = ["README.md", "LICENSE", "pyproject.toml", "uv.lock", "Makefile", "Dockerfile", "docker-compose.yml", ".env.example", ".gitignore", ".gitattributes", "submission/README.md"]
files = [root / x for x in singles]
for directory in directories:
    files += [p for p in (root / directory).rglob("*") if p.is_file()]
files = sorted(set(p for p in files if p.is_file() and not any(x in {"__pycache__", ".pytest_cache", ".ruff_cache", ".venv", "node_modules", "tmp"} for x in p.parts) and p.suffix not in {".pyc", ".log"}))
manifest = {}
for file in files:
    relative = file.relative_to(root)
    target = package / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(file, target)
    manifest[relative.as_posix()] = hashlib.sha256(file.read_bytes()).hexdigest()
for link in re.findall(r"\]\(([^)]+)\)", (package / "submission/README.md").read_text(encoding="utf-8")):
    if not (package / "submission" / link).resolve().is_file():
        raise RuntimeError(f"Missing submission link: {link}")
(package / "submission/MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=7) as z:
    for file in package.rglob("*"):
        if file.is_file():
            z.write(file, Path("veritas") / file.relative_to(package))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
print(f"Packaged {len(manifest)} files; ZIP {archive.stat().st_size} bytes")
