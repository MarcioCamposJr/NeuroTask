from functools import partial

from core.engine import Phase, run_trials
from models.experiment import ExperimentConfig, ExperimentStimulus, PulseConfig


def prepare(config: ExperimentConfig):
    block = config.resting_block
    cue = ExperimentStimulus(
        is_running=True,
        color="gray",
        instruction="",
        phase=block.condition,
        visual="fixation" if block.condition == "eyes_open" else "blank",
    )
    phase = Phase(cue, block.duration_seconds, block.marker, PulseConfig())
    return partial(
        run_trials,
        trials=[[phase]],
        trial_count=1,
        total_seconds=block.duration_seconds,
        tms_trigger_code=config.trigger_codes.tms_pulse,
        finished=ExperimentStimulus(
            is_running=False,
            color="gray",
            instruction="",
            phase="finished",
            visual="blank",
        ),
    )
