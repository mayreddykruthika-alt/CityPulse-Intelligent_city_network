
import psutil


def get_network_usage():
    counters = psutil.net_io_counters()

    return {
        "bytes_sent": counters.bytes_sent,
        "bytes_received": counters.bytes_recv,
        "packets_sent": counters.packets_sent,
        "packets_received": counters.packets_recv,
        "errors_in": counters.errin,
        "errors_out": counters.errout,
        "dropped_in": counters.dropin,
        "dropped_out": counters.dropout
    }


def calculate_bandwidth(previous, current, interval_seconds):
    if interval_seconds <= 0:
        raise ValueError("Interval must be greater than zero")

    sent = (
        current["bytes_sent"] - previous["bytes_sent"]
    )

    received = (
        current["bytes_received"] - previous["bytes_received"]
    )

    sent_kbps = max(0, sent) * 8 / interval_seconds / 1000
    received_kbps = max(0, received) * 8 / interval_seconds / 1000

    return {
        "upload_kbps": round(sent_kbps, 2),
        "download_kbps": round(received_kbps, 2)
    }


def calculate_utilization(traffic_mbps, capacity_mbps):
    if capacity_mbps <= 0:
        raise ValueError("Capacity must be greater than zero")

    utilization = (traffic_mbps / capacity_mbps) * 100

    return round(min(utilization, 100), 2)
