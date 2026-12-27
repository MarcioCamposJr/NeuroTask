import asyncio
import json
import random
from unittest.mock import AsyncMock, Mock, call

from fastapi import FastAPI

from experiments import fingertapping as task
from models.experiment import ExperimentConfig


def test_seeded_mixed_session_without_tms(monkeypatch):
    config = ExperimentConfig(
        movement_type="Misto",
        mixed_task_types=["Mão Direita", "Mão Esquerda", "Bilateral Simultâneo"],
        num_trials=6,
        randomize=True,
        seed=42,
    )

    assert not config.pulse_rest.enabled
    assert not config.pulse_prep.enabled
    assert not config.pulse_task.enabled

    monkeypatch.setattr(task, "random", random.Random())
    sequence = task.generate_sequence(
        config.movement_type,
        config.num_trials,
        config.mixed_task_types,
        config.randomize,
        config.seed,
    )
    assert sequence == [2, 3, 1, 3, 1, 1]

    app = FastAPI()
    app.state.experiment = {"tms": False}
    markers = Mock()
    pulse = AsyncMock()
    display = AsyncMock(return_value=True)
    monkeypatch.setattr(task, "trigger", markers)
    monkeypatch.setattr(task.tms, "single_pulse", pulse)
    monkeypatch.setattr(task.navigation.navigation, "is_connected", lambda: False)
    monkeypatch.setattr(task.websocket_helpers, "broadcast_state", display)
    # Advance one full phase per tick without waiting for wall time.
    monkeypatch.setattr(task, "elepesed_time", AsyncMock(return_value=(0, 0)))

    asyncio.run(task.start_exp(config, sequence, app))

    frames = [json.loads(c.args[1]) for c in display.await_args_list]
    assert [frame["p"] for frame in frames] == ["rest", "prep", "task"] * 6 + [
        "finished"
    ]
    assert [frame["t"] for frame in frames if frame["p"] == "task"] == sequence
    expected = [1, 2, 4, 1, 2, 5, 1, 2, 3, 1, 2, 5, 1, 2, 3, 1, 2, 3]
    assert markers.pulse_default_trigger.call_args_list == [
        call(code=c) for c in expected
    ]
    markers.pulse_tms_trigger.assert_not_called()
    pulse.assert_not_called()
    assert not app.state.experiment["is_running"]
