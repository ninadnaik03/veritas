import json
import platform
from importlib.metadata import version
from pathlib import Path

from veritas.schemas import Config

root = Path(__file__).resolve().parents[1]
summary = json.loads((root / "results/summary.json").read_text(encoding="utf-8"))
manifest = {"dataset": summary["dataset"], "dataset_sha256": summary["dataset_sha256"],
            "command": "uv run python -m veritas.benchmark",
            "full_rerun_command": "uv run python -m veritas.benchmark --full-only",
            "defaults": Config().model_dump(), "seed": 17, "platform": platform.platform(),
            "python": platform.python_version(), "models": summary["models"],
            "dependencies": {name: version(name) for name in ["torch", "transformers", "sentence-transformers",
                                                                "scikit-learn", "numpy", "fastapi", "pydantic"]}}
(root / "results/experiment_config.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(json.dumps(manifest, indent=2))
