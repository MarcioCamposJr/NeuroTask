import asyncio
import json
import random
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi import FastAPI

from core import engine
from core import session as recording
from experiments import PARADIGMS
from experiments import finger_tapping as task
from hardware.navigation.interface import NavigationSystem
from hardware.tms.interface import TMSDevice
from hardware.triggers.interface import TriggerDevice
from models.experiment import ExperimentConfig, ExperimentStatus


@pytest.fixture
def session(monkeypatch):
    monkeypatch.setattr(task, "random", random.Random())
    app = FastAPI()
    app.state.experiment = {"tms": False}
    markers = Mock(spec_set=TriggerDevice)
    app.state.tms = Mock(spec_set=TMSDevice)
    display = AsyncMock(return_value=True)
    app.state.trigger = markers
    app.state.navigation = Mock(spec_set=NavigationSystem)
    app.state.navigation.is_connected.return_value = False
    monkeypatch.setattr(engine.websocket_helpers, "broadcast_state", display)
    # Advance one full phase per tick without waiting for wall time.
    monkeypatch.setattr(engine, "elepesed_time", AsyncMock(return_value=(0, 0)))

    return app, markers, app.state.tms.single_pulse, display


def test_seeded_mixed_session_without_tms(session, tmp_path, monkeypatch):
    config = ExperimentConfig(
        movement_type="Misto",
        mixed_task_types=["Mão Direita", "Mão Esquerda", "Bilateral Simultâneo"],
        num_trials=6,
        randomize=True,
        seed=42,
    )

    assert config.mixed_task_types == [
        "right_hand",
        "left_hand",
        "bilateral_simultaneous",
    ]
    assert not config.pulse_rest.enabled
    assert not config.pulse_prep.enabled
    assert not config.pulse_task.enabled

    run = PARADIGMS[config.task_type](config)

    app, markers, pulse, display = session
    events = []

    def show(app, payload):
        events.append(json.loads(payload)["p"])
        return True

    display.side_effect = show
    markers.pulse_default_trigger.side_effect = lambda code: events.append(code)
    monkeypatch.setattr(recording, "ROOT", tmp_path)
    app.state.tms.is_connected = False
    log = recording.Session(config, app)
    asyncio.run(log.execute(run, app))
    assert (
        json.loads((log.path / "protocol.json").read_text(encoding="utf8"))["seed"]
        == 42
    )
    trials = json.loads((log.path / "sequence.json").read_text())
    assert [trial[-1]["target"] for trial in trials] == [2, 3, 1, 3, 1, 1]
    rows = (log.path / "events.tsv").read_text().splitlines()
    assert rows[-1].split("\t")[1] == "finished"
    assert sum("marker_requested" in row for row in rows) == 18

    frames = [json.loads(c.args[1]) for c in display.await_args_list]
    assert [frame["t"] for frame in frames if frame["p"] == "task"] == [
        2,
        3,
        1,
        3,
        1,
        1,
    ]
    expected = []
    for task_marker in [4, 5, 3, 5, 3, 3]:
        expected.extend(["rest", 1, 2, "prep", "task", task_marker])
    assert events == expected + ["finished"]
    markers.pulse_tms_trigger.assert_not_called()
    pulse.assert_not_called()
    assert not app.state.experiment["is_running"]


@pytest.mark.parametrize("reason", ["operator", "off_target", "awaiting_observation"])
def test_cancel_while_paused_stops_before_preparation(session, monkeypatch, reason):
    app, markers, pulse, display = session
    state = app.state.experiment

    def pause_on_rest(app, payload):
        if reason == "operator" and json.loads(payload)["p"] == "rest":
            state["status"] = ExperimentStatus.paused
        return True

    async def cancel_during_pause(interval):
        if reason == "operator":
            assert state["status"] == ExperimentStatus.paused
        else:
            app.state.navigation.is_on_target.assert_called()
        state["status"] = ExperimentStatus.canceled

    app.state.navigation.is_connected.return_value = reason != "operator"
    app.state.navigation.is_on_target.return_value = (
        None if reason == "awaiting_observation" else False
    )
    display.side_effect = pause_on_rest
    monkeypatch.setattr(engine.asyncio, "sleep", cancel_during_pause)
    asyncio.run(task.start_exp(ExperimentConfig(num_trials=2), [1, 2], app))

    assert state["status"] == ExperimentStatus.canceled
    assert not state["is_running"]
    engine.elepesed_time.assert_not_awaited()
    markers.pulse_default_trigger.assert_called_once_with(code=1)
    pulse.assert_not_called()
    assert [json.loads(c.args[1])["p"] for c in display.await_args_list] == [
        "rest",
        "finished",
    ]


@pytest.mark.parametrize(
    "protocol, cues, codes",
    [
        (
            {
                "task_type": "resting_state",
                "num_trials": 1,
                "resting_block": {
                    "condition": "eyes_open",
                    "duration_seconds": 60,
                    "marker": 6,
                },
            },
            ["fixation"],
            [6],
        ),
        (
            {
                "task_type": "resting_state",
                "num_trials": 1,
                "resting_block": {
                    "condition": "eyes_closed",
                    "duration_seconds": 60,
                    "marker": 7,
                },
            },
            ["blank"],
            [7],
        ),
        (
            {"task_type": "motor_imagery", "num_trials": 2},
            ["fixation", "right", "imagery", "fixation", "left", "imagery"],
            [1, 3, 8, 1, 4, 9],
        ),
    ],
)
def test_eeg_only_cues_and_markers(session, protocol, cues, codes):
    app, markers, pulse, display = session
    app.state.experiment["tms"] = (
        True  # Simulate a previous session's operator setting.
    )
    config = ExperimentConfig(**protocol)
    asyncio.run(PARADIGMS[config.task_type](config)(app))
    frames = [json.loads(c.args[1]) for c in display.await_args_list]
    assert [frame["v"] for frame in frames] == [*cues, "blank"]
    assert [
        c.kwargs["code"] for c in markers.pulse_default_trigger.call_args_list
    ] == codes
    markers.pulse_tms_trigger.assert_not_called()
    pulse.assert_not_called()
