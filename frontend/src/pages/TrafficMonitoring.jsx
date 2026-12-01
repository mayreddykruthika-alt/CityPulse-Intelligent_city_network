
import { useEffect, useState } from "react";
import { getMetrics } from "../services/api";
import TrafficChart from "../components/TrafficChart";

export default function TrafficMonitoring() {
  const [metrics, setMetrics] = useState([]);

  useEffect(() => {
    getMetrics()
      .then((response) => setMetrics(Array.isArray(response.data) ? response.data : []))
      .catch((error) => console.error("Metrics loading failed:", error));
  }, []);

  return (
    <section className="content-card">
      <h2>Traffic Monitoring</h2>
      <p className="section-description">Network utilization and latency data</p>
      <TrafficChart data={metrics} />
      <p>Recorded measurements: {metrics.length}</p>
    </section>
  );
}
