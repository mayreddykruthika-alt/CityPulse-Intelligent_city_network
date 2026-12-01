
from collections import Counter


def analyze_packets(packet_sizes):
    if not packet_sizes:
        return {
            "total_packets": 0,
            "total_bytes": 0,
            "average_packet_size": 0
        }

    total_packets = len(packet_sizes)
    total_bytes = sum(packet_sizes)

    return {
        "total_packets": total_packets,
        "total_bytes": total_bytes,
        "average_packet_size": round(
            total_bytes / total_packets, 2
        )
    }


def analyze_protocols(protocol_names):
    counts = Counter(protocol_names)

    return {
        "total_packets": sum(counts.values()),
        "protocol_distribution": dict(counts)
    }


def capture_packets(interface=None, packet_count=10):
    from scapy.all import sniff

    packets = sniff(
        iface=interface,
        count=packet_count,
        timeout=10
    )

    packet_sizes = [len(packet) for packet in packets]

    return {
        "analysis": analyze_packets(packet_sizes),
        "captured_packets": len(packets)
    }
