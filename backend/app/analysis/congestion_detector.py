
def detect_congestion(utilization, threshold=80):
    if utilization < 0:
        raise ValueError("Utilization cannot be negative")

    if utilization >= threshold:
        status = "High Congestion"
        severity = "Critical"
    elif utilization >= 60:
        status = "Moderate Congestion"
        severity = "Warning"
    else:
        status = "Normal"
        severity = "Low"

    return {
        "utilization": utilization,
        "status": status,
        "severity": severity
    }
