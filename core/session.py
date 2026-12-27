import csv
import json
import tomllib
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from config import settings
from models.experiment import ExperimentStatus

ROOT = Path("sessions")


class Session:
    def __init__(self, config, app):
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        self.path = ROOT / f"{stamp}-{uuid4().hex[:8]}"
        self.path.mkdir(parents=True)
        self.sequence = []
        self.exp = app.state.experiment
        self.save("protocol", config.model_dump())
        project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
        self.save(
            "hardware",
            {
                "neurotask": project["project"]["version"],
                "drivers": [
                    settings.TRIGGER_DRIVER,
                    settings.TMS_DRIVER,
                    settings.NAVIGATION_DRIVER,
                ],
                "packages": {
                    name: version(name)
                    for name in ("magicpy", "pyserial", "python-socketio")
                },
                "tms_requested": self.exp["tms"],
                "tms_intensity_requested": self.exp.get("tms_intensity"),
                "tms_connected": app.state.tms.is_connected,
                "navigation_connected": app.state.navigation.is_connected(),
            },
        )
        self.stream = (self.path / "events.tsv").open("x", encoding="utf-8", newline="")
        self.writer = csv.writer(self.stream, delimiter="\t", lineterminator="\n")
        self.writer.writerow(["onset", "event", "trial", "phase", "target", "marker"])
        self.start = perf_counter()

    def save(self, name, data):
        (self.path / f"{name}.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def event(self, kind, phase=None, marker=None):
        stim = phase.stimulus if phase else None
        self.writer.writerow(
            [
                f"{perf_counter() - self.start:.6f}",
                kind,
                self.exp["current_step"] + 1 if stim else None,
                stim.phase if stim else None,
                stim.target if stim else None,
                marker,
            ]
        )

    async def execute(self, run, app):
        app.state.recording = self
        result = "failed"
        try:
            self.event("started")
            await run(app)
            result = (
                "canceled"
                if self.exp["status"] == ExperimentStatus.canceled
                else "finished"
            )
        finally:
            app.state.recording = None
            self.exp["is_running"] = False
            with self.stream:
                self.event(result)
            self.save("sequence", self.sequence)
