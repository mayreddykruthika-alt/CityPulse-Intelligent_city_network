
def analyze_traffic(upload_kbps, download_kbps):
    total_traffic = upload_kbps + download_kbps

    if total_traffic < 100:
        traffic_level = "Low"
    elif total_traffic < 500:
        traffic_level = "Moderate"
    else:
        traffic_level = "High"

    return {
        "upload_kbps": upload_kbps,
        "download_kbps": download_kbps,
        "total_traffic_kbps": round(total_traffic, 2),
        "traffic_level": traffic_level
    }
