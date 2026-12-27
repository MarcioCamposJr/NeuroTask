import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from models.experiment import ExperimentConfig

LOCAL = Path("protocols/local/last.json")


def load_defaults():
    path = LOCAL if LOCAL.is_file() else Path("default_config.json")
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def save_defaults(config: ExperimentConfig):
    data = config.model_dump()
    phases = {}
    for name in ("rest", "prep", "task"):
        timing = data.pop(name)
        pulse = data.pop("pulse_" + name)
        phases[name] = {
            "duration": timing["duration_seconds"],
            "jitter": timing["jitter_seconds"],
            "pulse": {
                "enabled": pulse["enabled"],
                "points": [
                    {"position": p["position_ms"], "jitter": p["jitter_ms"]}
                    for p in pulse["pulses"]
                ],
            },
        }
    phases["task"]["taskTypes"] = data.pop("mixed_task_types")
    data["phases"] = phases
    data["task"] = data.pop("task_type")
    LOCAL.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        mode="w", dir=LOCAL.parent, encoding="utf-8", delete=False
    ) as tmp:
        json.dump(data, tmp, ensure_ascii=False, indent=2)
    Path(tmp.name).replace(LOCAL)
