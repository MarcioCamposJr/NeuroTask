import random
from functools import partial

from fastapi import FastAPI

from core.engine import Phase, run_trials
from models.experiment import ExperimentConfig, ExperimentStimulus

dict_stimulus = {
    1: {"instruction": "Mão Direita", "color": "green"},
    2: {"instruction": "Mão Esquerda", "color": "blue"},
    3: {"instruction": "Mexa a Mão", "color": "green"},
}

# Map stimulus code to trigger code field name
STIMULUS_TO_TRIGGER_KEY = {
    1: "task_right",
    2: "task_left",
    3: "task_bilateral",
}


def prepare(config: ExperimentConfig):
    sequence = generate_sequence(
        config.movement_type,
        config.num_trials,
        config.mixed_task_types,
        config.randomize,
        config.seed,
    )
    return partial(start_exp, config, sequence)


async def start_exp(config: ExperimentConfig, sequence: list[int], app: FastAPI):
    trial_seconds = sum(
        phase.duration_seconds for phase in (config.rest, config.prep, config.task)
    )
    # Draw durations one trial at a time to preserve the seeded pulse jitter order.
    trials = (_build_trial(config, code) for code in sequence)
    await run_trials(
        app,
        trials,
        trial_count=len(sequence),
        total_seconds=trial_seconds * len(sequence),
        tms_trigger_code=config.trigger_codes.tms_pulse,
        finished=ExperimentStimulus(
            is_running=False, color="gray", instruction="Finalizado", phase="finished"
        ),
    )


def _build_trial(config: ExperimentConfig, task_code: int) -> list[Phase]:
    codes = config.trigger_codes
    stim = dict_stimulus.get(task_code, {"instruction": "Tarefa", "color": "green"})
    task_trigger_key = STIMULUS_TO_TRIGGER_KEY.get(task_code, "task_right")

    def stimulus(name, color, instruction):
        return ExperimentStimulus(
            is_running=True,
            phase=name,
            color=color,
            instruction=instruction,
            target=task_code,
        )

    def duration(phase, minimum=0.1):
        return max(
            minimum,
            phase.duration_seconds
            + random.uniform(-phase.jitter_seconds, phase.jitter_seconds),
        )

    return [
        Phase(
            stimulus("rest", "gray", "Descanse"),
            duration(config.rest),
            codes.rest,
            config.pulse_rest,
        ),
        Phase(
            stimulus("prep", "yellow", "Prepare-se"),
            duration(config.prep, minimum=0),
            codes.prep,
            config.pulse_prep,
            marker_before_display=True,
        ),
        Phase(
            stimulus("task", stim["color"], stim["instruction"]),
            duration(config.task),
            getattr(codes, task_trigger_key),
            config.pulse_task,
        ),
    ]


def generate_sequence(
    movement_type, num_trials, mixed_types=None, randomize=False, seed=None
):
    """Generate sequence of task stimulus codes (1, 2, 3)."""
    type_to_stimulus = {
        "Mão Direita": 1,
        "Mão Esquerda": 2,
        "Bilateral Simultâneo": 3,
    }

    if seed is not None:
        random.seed(seed)

    if movement_type == "Misto" and mixed_types and len(mixed_types) > 0:
        codes = [type_to_stimulus[t] for t in mixed_types if t in type_to_stimulus]
        if not codes:
            codes = [1]
        sequence = [random.choice(codes) for _ in range(num_trials)]
    elif movement_type in ("Unilateral", "Mão Direita"):
        sequence = [1] * num_trials
    elif movement_type == "Bilateral":
        pattern = [1, 2]
        sequence = (pattern * ((num_trials // len(pattern)) + 1))[:num_trials]
    elif movement_type == "Bilateral Simultâneo":
        sequence = [3] * num_trials
    elif movement_type == "Mão Esquerda":
        sequence = [2] * num_trials
    else:
        sequence = [1] * num_trials

    if randomize:
        random.shuffle(sequence)
    return sequence
