from . import finger_tapping, motor_imagery, resting_state

PARADIGMS = {
    "motor_imagery": motor_imagery.prepare,
    "finger_tapping": finger_tapping.prepare,
    "resting_state": resting_state.prepare,
}
