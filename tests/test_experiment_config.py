from models.experiment import ExperimentConfig


def test_default_protocol_has_no_enabled_tms_pulses():
    config = ExperimentConfig()

    assert not config.pulse_rest.enabled
    assert not config.pulse_prep.enabled
    assert not config.pulse_task.enabled
