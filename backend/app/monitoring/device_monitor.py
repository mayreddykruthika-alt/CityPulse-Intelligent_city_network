
from app.monitoring.ping_monitor import ping_device


def check_device(ip_address):
    result = ping_device(ip_address, count=2)

    return {
        "ip_address": ip_address,
        "status": result["status"],
        "latency": result["latency"],
        "packet_loss": result["packet_loss"]
    }
