from enum import Enum
from math import isfinite
from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

LEGACY_MOVEMENTS = {
    "Mão Direita": "right_hand",
    "Mão Esquerda": "left_hand",
    "Bilateral Simultâneo": "bilateral_simultaneous",
    "Misto": "mixed",
    "Unilateral": "right_hand",
    "Bilateral": "alternating",
}


class ExperimentStatus(str, Enum):
    running = "running"
    paused = "paused"
    canceled = "canceled"
    finished = "finished"


FingerTappingStatus = ExperimentStatus


class StatusPayload(BaseModel):
    status: ExperimentStatus


StatusFingerTappingPayload = StatusPayload


class PhaseConfig(BaseModel):
    """Timing configuration for a protocol phase."""

    duration_seconds: float = 5.0
    jitter_seconds: float = 0.0


class PulsePoint(BaseModel):
    """Single TMS pulse with temporal position and jitter."""

    position_ms: float = 500
    jitter_ms: float = 0


class PulseConfig(BaseModel):
    """TMS pulse configuration for a specific protocol phase."""

    enabled: bool = False
    pulses: List[PulsePoint] = [PulsePoint()]


class TriggerCodes(BaseModel):
    """Trigger codes sent to ESP32 for each protocol state (1-16)."""

    rest: int = 1
    prep: int = 2
    task_right: int = 3
    task_left: int = 4
    task_bilateral: int = 5
    tms_pulse: int = 10


class RestingBlock(BaseModel):
    condition: Literal["eyes_open", "eyes_closed"]
    duration_seconds: float = Field(gt=0, allow_inf_nan=False)
    marker: int = Field(ge=1, le=15)


class ExperimentConfig(BaseModel):
    """Generic experiment protocol configuration."""

    task_type: str = "finger_tapping"
    resting_block: RestingBlock | None = None
    num_trials: int = Field(10, ge=1)

    @model_validator(mode="after")
    def check_paradigm(self):
        if self.task_type == "resting_state":
            if not self.resting_block or self.num_trials != 1:
                raise ValueError("Resting state requires one configured block")
        if self.task_type == "motor_imagery":
            if self.num_trials % 2:
                raise ValueError("Balanced imagery requires an even trial count")
            for phase in (self.rest, self.prep, self.task):
                if (
                    not isfinite(phase.duration_seconds)
                    or phase.duration_seconds <= 0
                    or phase.jitter_seconds
                ):
                    raise ValueError("Imagery phases require positive fixed durations")
        if self.task_type in ("motor_imagery", "resting_state"):
            if any(
                p.enabled for p in (self.pulse_rest, self.pulse_prep, self.pulse_task)
            ):
                raise ValueError("This paradigm supports EEG only")
        return self

    randomize: bool = False
    seed: Optional[int] = None

    rest: PhaseConfig = PhaseConfig(duration_seconds=5.0)
    prep: PhaseConfig = PhaseConfig(duration_seconds=3.0, jitter_seconds=0.0)
    task: PhaseConfig = PhaseConfig(duration_seconds=5.0)

    pulse_rest: PulseConfig = PulseConfig()
    pulse_prep: PulseConfig = PulseConfig()
    pulse_task: PulseConfig = PulseConfig()

    movement_type: str = "right_hand"
    mixed_task_types: List[str] = []

    @field_validator("movement_type", "mixed_task_types")
    @classmethod
    def normalize_movements(cls, value):
        if isinstance(value, list):
            return [LEGACY_MOVEMENTS.get(item, item) for item in value]
        return LEGACY_MOVEMENTS.get(value, value)

    # TMS intensity (0-100% MSO)
    tms_intensity: int = 50

    # Trigger codes for EEG markers
    trigger_codes: TriggerCodes = TriggerCodes()


FingerTappingConfig = ExperimentConfig


class ExperimentState(BaseModel):
    is_running: bool
    total_trial: int
    idx_trial: int
    time_remaining: float
    time_remaining_trial: float
    status: ExperimentStatus


FingerTappingState = ExperimentState


class ExperimentStimulus(BaseModel):
    is_running: bool
    color: str
    instruction: str
    phase: str = "rest"
    visual: str = "hands"
    target: int = 0  # 1=Right, 2=Left, 3=Bilateral


FingerTappingStimulus = ExperimentStimulus
