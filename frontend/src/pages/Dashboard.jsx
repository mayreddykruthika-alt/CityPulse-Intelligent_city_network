import { Server, Wifi, WifiOff, Activity } from "lucide-react";

import { getDashboard, getMetrics, getIncidents } from "../services/api";
import { useApi } from "../live/LiveContext";
import StatCard from "../components/StatCard";
import TrafficChart from "../components/TrafficChart";
import IncidentTable from "../components/IncidentTable";
import NetworkGraph from "../components/NetworkGraph";
import { Card, ErrorNote, SourceBadge, useDataSource } from "../components/ui";

export default function Dashboard() {
  const dashboardRes = useApi(getDashboard);
  const metricsRes = useApi(getMetrics);
  const incidentsRes = useApi(getIncidents);
  const source = useDataSource();

  const dashboard = dashboardRes.data || {};
  const incidents = incidentsRes.data || [];
  const active = incidents.filter((i) => i.status !== "Resolved");

  return (
    <>
      <div className="welcome-section">
        <div>
          <h1>Network Overview</h1>
          <p>Monitor and manage smart-city network infrastructure.</p>
        </div>
        <SourceBadge kind={source} />
      </div>

      <ErrorNote text={dashboardRes.error} />
      {active.map((incident) => (
        <div className="incident-banner" key={incident.id}>
          <strong>{incident.status === "Mitigated" ? "Running on backup: " : "Active incident: "}</strong>
          {incident.title}. {incident.description}
        </div>
      ))}

      <div className="stats-grid">
        <StatCard title="Total Devices" value={dashboard.total_devices} subtitle="Registered devices" icon={Server} />
        <StatCard title="Active Devices" value={dashboard.active_devices} subtitle="Online at last check" icon={Wifi} />
        <StatCard title="Offline Devices" value={dashboard.offline_devices} subtitle="Require attention" icon={WifiOff} />
        <StatCard title="Network Health" value={dashboard.network_health != null ? `${dashboard.network_health}%` : "—"} subtitle="Share of devices online" icon={Activity} />
      </div>

      <Card title="City Network Topology" description="Institutional networks and the core routers" badge={source}>
        <NetworkGraph height={440} />
      </Card>

      <Card title="Network Performance" description="Stored utilization and latency records" badge="historical">
        <TrafficChart data={[...(metricsRes.data || [])].reverse()} />
      </Card>

      <Card title="Recent Incidents">
        <IncidentTable incidents={incidents.slice(0, 5)} />
      </Card>
    </>
  );
}
