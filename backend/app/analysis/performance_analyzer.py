
def analyze_performance(latency, packet_loss, utilization):
    score = 100

    if latency is not None:
        if latency >= 200:
            score -= 40
        elif latency >= 100:
            score -= 20
        elif latency >= 50:
            score -= 10

    if packet_loss >= 50:
        score -= 40
    elif packet_loss >= 10:
        score -= 20
    elif packet_loss > 0:
        score -= 5

    if utilization >= 90:
        score -= 20
    elif utilization >= 80:
        score -= 10

    score = max(0, score)

    if score >= 80:
        status = "Healthy"
    elif score >= 50:
        status = "Warning"
    else:
        status = "Critical"

    return {
        "performance_score": score,
        "status": status
    }
