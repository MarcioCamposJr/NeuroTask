import asyncio
import random
from collections.abc import Iterable
from dataclasses import dataclass
from time import time

from fastapi import FastAPI

from models.experiment import (
    ExperimentStatus,
    ExperimentStimulus,
    PulseConfig,
)
from utils import websocket_helpers
from utils.experimental_helpers import elepesed_time

SLEEP_INTERVAL = 0.001


def _compute_fire_times(pulse_config: PulseConfig, tms_enabled: bool):
    """Pre-compute sorted list of fire times (seconds) for a phase."""
    if not pulse_config or not pulse_config.enabled or not tms_enabled:
        return []
    fire_times = []
    for p in pulse_config.pulses:
        t = (p.position_ms + random.uniform(-p.jitter_ms, p.jitter_ms)) / 1000.0
        fire_times.append(max(0, t))
    fire_times.sort()
    return fire_times


@dataclass(frozen=True)
class Phase:
    stimulus: ExperimentStimulus
    duration_seconds: float
    marker: int
    pulses: PulseConfig
    marker_before_display: bool = False


async def run_trials(
    app: FastAPI,
    trials: Iterable[list[Phase]],
    trial_count: int,
    total_seconds: float,
    tms_trigger_code: int,
    finished: ExperimentStimulus,
):
    exp = app.state.experiment
    exp["is_running"] = True
    exp["total_trial"] = trial_count
    exp["status"] = ExperimentStatus.running
    exp["remaining_duration"] = 0
    exp["time_remaining"] = 0
    exp["exp_start_time"] = time()

    recording = getattr(app.state, "recording", None)
    total_remaining = total_seconds
    for idx, phases in enumerate(trials):
        exp["current_step"] = idx
        if recording:
            recording.sequence.append(
                [
                    {
                        "phase": p.stimulus.phase,
                        "target": p.stimulus.target,
                        "visual": p.stimulus.visual,
                        "duration_seconds": p.duration_seconds,
                        "marker": p.marker,
                    }
                    for p in phases
                ]
            )
            recording.stream.flush()
        for phase in phases:
            if phase.duration_seconds > 0:
                total_remaining = await _run_phase(
                    app, phase, total_remaining, tms_trigger_code
                )
            if exp["status"] == ExperimentStatus.canceled:
                break
        if exp["status"] == ExperimentStatus.canceled:
            break

    exp.update(finished.model_dump())
    await websocket_helpers.broadcast_state(
        app, websocket_helpers.build_payload(finished)
    )
    exp["is_running"] = False


async def _run_phase(
    app: FastAPI, phase: Phase, total_remaining: float, tms_trigger_code: int
):
    exp = app.state.experiment
    recording = getattr(app.state, "recording", None)
    navigation = app.state.navigation
    trigger = app.state.trigger
    duration = phase.duration_seconds
    stimulus = phase.stimulus

    if phase.marker_before_display:
        if recording:
            recording.event("marker_requested", phase, phase.marker)
        trigger.pulse_default_trigger(code=phase.marker)
        fire_times = _compute_fire_times(phase.pulses, exp.get("tms", False))
    else:
        exp["trigger"] = False

    exp.update(
        visual=stimulus.visual,
        color=stimulus.color,
        instruction=stimulus.instruction,
        phase=stimulus.phase,
        target=stimulus.target,
    )
    payload = websocket_helpers.build_payload(stimulus)
    if recording:
        recording.event("display_requested", phase)
    ready = await websocket_helpers.broadcast_state(app, payload)
    if not phase.marker_before_display:
        while not ready and not exp["trigger"]:
            if exp["status"] == ExperimentStatus.canceled:
                return total_remaining
            _, total_remaining = await elepesed_time(
                SLEEP_INTERVAL, duration, total_remaining
            )
        if recording:
            recording.event("marker_requested", phase, phase.marker)
        trigger.pulse_default_trigger(code=phase.marker)
        fire_times = _compute_fire_times(phase.pulses, exp.get("tms", False))

    fired_count = 0
    remaining = duration

    while remaining > 0 and exp["status"] != ExperimentStatus.canceled:
        while exp["status"] == ExperimentStatus.paused or (
            navigation.is_connected() and not navigation.is_on_target()
        ):
            await asyncio.sleep(SLEEP_INTERVAL)
            if exp["status"] == ExperimentStatus.canceled:
                return total_remaining
        if exp["status"] == ExperimentStatus.canceled:
            break

        remaining, total_remaining = await elepesed_time(
            SLEEP_INTERVAL, remaining, total_remaining
        )
        exp["remaining_duration"] = max(0, remaining)
        exp["time_remaining"] = max(0, total_remaining)

        # Fire pulses at their scheduled times
        if fired_count < len(fire_times):
            active_elapsed = duration - remaining
            if active_elapsed >= fire_times[fired_count]:
                if exp["status"] != ExperimentStatus.canceled:
                    if recording:
                        recording.event("tms_marker_requested", phase, tms_trigger_code)
                    trigger.pulse_tms_trigger(code=tms_trigger_code)
                    if recording:
                        recording.event("pulse_requested", phase)
                    await asyncio.shield(app.state.tms.single_pulse())
                    fired_count += 1
    return total_remaining
