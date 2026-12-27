from . import finger_tapping, resting_state

PARADIGMS = {
    "finger_tapping": finger_tapping.prepare,
    "resting_state": resting_state.prepare,
}
