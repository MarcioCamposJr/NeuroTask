import random
from functools import partial

from core.engine import Phase, run_trials
from models.experiment import ExperimentConfig, ExperimentStimulus, PulseConfig


def prepare(config: ExperimentConfig):
    sides = [1, 2] * (config.num_trials // 2)
    if config.randomize:
        random.Random(config.seed).shuffle(sides)

    def phase(name, visual, target, seconds, marker):
        stimulus = ExperimentStimulus(
            is_running=True,
            color="gray",
            instruction="",
            phase=name,
            visual=visual,
            target=target,
        )
        return Phase(stimulus, seconds, marker, PulseConfig())

    def trials():
        for side in sides:
            right = side == 1
            yield [
                phase("fixation", "fixation", 0, config.rest.duration_seconds, 1),
                phase(
                    "cue",
                    "right" if right else "left",
                    side,
                    config.prep.duration_seconds,
                    3 if right else 4,
                ),
                phase(
                    "imagery",
                    "imagery",
                    side,
                    config.task.duration_seconds,
                    8 if right else 9,
                ),
            ]

    seconds = sum(p.duration_seconds for p in (config.rest, config.prep, config.task))
    return partial(
        run_trials,
        trials=trials(),
        trial_count=len(sides),
        total_seconds=seconds * len(sides),
        tms_trigger_code=config.trigger_codes.tms_pulse,
        finished=ExperimentStimulus(
            is_running=False,
            color="gray",
            instruction="",
            phase="finished",
            visual="blank",
        ),
    )
