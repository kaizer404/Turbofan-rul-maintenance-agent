# Direction each sensor moves as HPC degrades: +1 up, -1 down.
# FILL THIS IN from the check above (sensor_11 is the one to verify).
SIGNATURE = {
    "sensor_3": +1, "sensor_4": +1, "sensor_9": +1, "sensor_14": +1,
    "sensor_7": -1, "sensor_11": +1, "sensor_12": -1,
}

CRITICAL_THRESHOLD = 20

def is_critical(rul: float, ci_low: float) -> bool:
    return ci_low <= CRITICAL_THRESHOLD

def urgency(ci_low: float) -> str:
    if ci_low <= 10: return "critical"
    if ci_low <= 20: return "high"
    if ci_low <= 40: return "medium"
    return "low"

def failure_mode(sensor_changes: dict) -> str:
    matches = sum(
        1 for s, d in SIGNATURE.items()
        if sensor_changes.get(s, 0) * d > 0
    )
    return "hpc_degradation" if matches >= 4 else "unclear"