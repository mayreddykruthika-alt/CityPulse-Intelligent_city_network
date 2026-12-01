
def detect_failure(device_status, packet_loss, latency):
    problems = []

    if device_status == "Offline":
        problems.append("Device is unreachable")

    if packet_loss >= 50:
        problems.append("Critical packet loss")
    elif packet_loss >= 10:
        problems.append("High packet loss")

    if latency is not None and latency >= 100:
        problems.append("High network latency")

    if problems:
        status = "Failure Detected"
    else:
        status = "Normal"

    return {
        "status": status,
        "problems": problems,
        "failure_detected": len(problems) > 0
    }
