
from datetime import datetime


def get_current_time():
    return datetime.now().isoformat(timespec="seconds")


def calculate_packet_loss(sent, received):
    if sent <= 0:
        return 0

    lost = sent - received

    return round((lost / sent) * 100, 2)


def get_severity(value, warning_threshold, critical_threshold):
    if value >= critical_threshold:
        return "Critical"

    if value >= warning_threshold:
        return "Warning"

    return "Normal"
