
import { useEffect, useState } from "react";
import {
  Server, Wifi, WifiOff, Activity
} from "lucide-react";

import { getDashboard, getMetrics, getIncidents } from "../services/api";
import StatCard from "../components/StatCard";
import TrafficChart from "../components/TrafficChart";
import IncidentTable from "../components/IncidentTable";
import NetworkGraph from "../components/NetworkGraph";

export default function Dashboard() {
  const [dashboard, setDashboard] = useState({});
  const [metrics, setMetrics] = useState([]);
  const [incidents, setIncidents] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadData() {
      try {
        const [dashboardRes, metricsRes, incidentsRes] = await Promise.all([
          getDashboard(),
          getMetrics(),
          getIncidents(),
        ]);

        setDashboard(dashboardRes.data || {});
        setMetrics(Array.isArray(metricsRes.data) ? metricsRes.data : []);
        setIncidents(Array.isArray(incidentsRes.data) ? incidentsRes.data : []);
        setError("");
      } catch {
        setError("Could not connect to the backend. Check that the API is running.");
      }
    }

    loadData();
    const timer = setInterval(loadData, 10000);
    return () => clearInterval(timer);
  }, []);

  return (
    <>
      <div className="welcome-section">
        <div>
          <h1>Network Overview</h1>
          <p>Monitor and manage smart-city network infrastructure.</p>
        </div>
        <span className="live-indicator">Live dashboard</span>
      </div>

      {error && <div className="error-message">{error}</div>}

      <div className="stats-grid">
        <StatCard title="Total Devices" value={dashboard.total_devices} subtitle="Registered devices" icon={Server} />
        <StatCard title="Active Devices" value={dashboard.active_devices} subtitle="Currently online" icon={Wifi} />
        <StatCard title="Offline Devices" value={dashboard.offline_devices} subtitle="Require attention" icon={WifiOff} />
        <StatCard title="Network Health" value={dashboard.network_health != null ? `${dashboard.network_health}%` : "—"} subtitle="Overall network score" icon={Activity} />
      </div>

      <section className="content-card">
        <h3>City Network Topology</h3>
        <p className="section-description">Overview of connected institutional networks</p>
        <NetworkGraph />
      </section>

      <section className="content-card">
        <h3>Network Performance</h3>
        <p className="section-description">Recent utilization and latency measurements</p>
        <TrafficChart data={metrics} />
      </section>

      <section className="content-card">
        <h3>Recent Incidents</h3>
        <IncidentTable incidents={incidents.slice(0, 5)} />
      </section>
    </>
  );
}
