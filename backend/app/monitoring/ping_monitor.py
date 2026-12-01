
import platform
import re
import subprocess


def ping_device(ip_address, count=4):
    if count < 1:
        raise ValueError("Ping count must be at least 1")

    system = platform.system().lower()

    if system == "windows":
        command = ["ping", "-n", str(count), "-w", "1000", ip_address]
    else:
        command = ["ping", "-c", str(count), "-W", "1", ip_address]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=count * 3 + 5
        )

        output = result.stdout + result.stderr

        times = re.findall(
            r"time[=<]\s*(\d+(?:\.\d+)?)\s*ms",
            output,
            re.IGNORECASE
        )

        received = len(times)
        packet_loss = ((count - received) / count) * 100

        average_latency = (
            sum(float(value) for value in times) / received
            if received else None
        )

        return {
            "ip_address": ip_address,
            "sent": count,
            "received": received,
            "packet_loss": round(packet_loss, 2),
            "latency": (
                round(average_latency, 2)
                if average_latency is not None else None
            ),
            "status": "Online" if received > 0 else "Offline"
        }

    except (subprocess.TimeoutExpired, OSError) as error:
        return {
            "ip_address": ip_address,
            "sent": count,
            "received": 0,
            "packet_loss": 100,
            "latency": None,
            "status": "Offline",
            "error": str(error)
        }
