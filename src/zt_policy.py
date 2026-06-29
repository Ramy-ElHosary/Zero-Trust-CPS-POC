import numpy as np

# fraction of a measurement that remains observable under each action
OBS_WEIGHT = {
    "full":       1.0,
    "restricted": 0.5,
    "read_only":  0.2,
    "safe_mode":  0.1,
    "deny":       0.0,
}

DELTA = 0.40  # worm-spread reduction for denied nodes


def update_trust(rho):
    return 1.0 - rho


def binary_zt(trust, is_sensor=None):
    # standard zero trust: full access above the threshold, deny below it
    # threshold 0.8 matches the trust level where the SIS endemic equilibrium sits
    return ["deny" if t < 0.8 else "full" for t in trust]


def safety_aware_zt(trust, is_sensor):
    actions = []
    for i, t in enumerate(trust):
        if t >= 0.8:
            actions.append("full")
        elif t >= 0.6:
            actions.append("restricted")
        elif t >= 0.4:
            actions.append("read_only")
        elif t >= 0.2:
            actions.append("safe_mode")
        else:
            # sensor nodes keep at least safe_mode so the measurement stays visible
            actions.append("safe_mode" if is_sensor[i] else "deny")
    return actions


def apply_deny_hardening(B, actions, delta=DELTA):
    # reduce worm spread to/from denied nodes
    B_new = B.copy()
    for i, a in enumerate(actions):
        if a == "deny":
            B_new[i, :] *= (1.0 - delta)
            B_new[:, i] *= (1.0 - delta)
    return B_new
