import { useState } from "react";
import {
  Activity, AlertTriangle, ArrowLeftRight, Building2, Clock, Gauge, LayoutDashboard,
  Monitor, Network, Plug, Route, ScrollText, Search, Settings, ShieldPlus, Siren,
  Split, Waypoints,
} from "lucide-react";

import Sidebar from "./components/Sidebar";
import Navbar from "./components/Navbar";

import Dashboard from "./pages/Dashboard";
import NetworkTopology from "./pages/NetworkTopology";
import DeviceMonitoring from "./pages/DeviceMonitoring";
import Zones from "./pages/Zones";
import TrafficIntelligence from "./pages/TrafficIntelligence";
import PriorityMonitoring from "./pages/PriorityMonitoring";
import TrafficMonitoring from "./pages/TrafficMonitoring";
import PathIntelligence from "./pages/PathIntelligence";
import Bottlenecks from "./pages/Bottlenecks";
import Mobility from "./pages/Mobility";
import IncidentManagement from "./pages/IncidentManagement";
import IncidentTimeline from "./pages/IncidentTimeline";
import RootCause from "./pages/RootCause";
import Recovery from "./pages/Recovery";
import ConnectionStatus from "./pages/ConnectionStatus";
import SystemLogs from "./pages/SystemLogs";
import RouteOptimization from "./pages/RouteOptimization";
import SettingsPage from "./pages/Settings";

const page = (name, icon, component) => ({ name, icon, component });

const navigation = [
  { section: "NETWORK", items: [
    page("City Overview", LayoutDashboard, Dashboard),
    page("Live Topology", Network, NetworkTopology),
    page("Device Management", Monitor, DeviceMonitoring),
    page("Zones", Building2, Zones),
  ] },
  { section: "TRAFFIC", items: [
    page("Traffic Intelligence", Split, TrafficIntelligence),
    page("Priority Monitoring", Siren, PriorityMonitoring),
    page("Performance", Activity, TrafficMonitoring),
    page("Path Intelligence", Waypoints, PathIntelligence),
    page("Bottlenecks", Gauge, Bottlenecks),
    page("Mobility", ArrowLeftRight, Mobility),
  ] },
  { section: "INCIDENTS", items: [
    page("Incident Detection", AlertTriangle, IncidentManagement),
    page("Incident Timeline", Clock, IncidentTimeline),
    page("Root Cause", Search, RootCause),
    page("Self-Healing", ShieldPlus, Recovery),
  ] },
  { section: "SYSTEM", items: [
    page("Packet Tracer Link", Plug, ConnectionStatus),
    page("System Logs", ScrollText, SystemLogs),
    page("Route Demo", Route, RouteOptimization),
    page("Settings", Settings, SettingsPage),
  ] },
];

const pages = navigation.flatMap((group) => group.items);

function App() {
  const [activePage, setActivePage] = useState(() => {
    const fromAddress = decodeURIComponent(window.location.hash.slice(1));
    return pages.some((p) => p.name === fromAddress) ? fromAddress : "City Overview";
  });

  function open(name) {
    window.location.hash = encodeURIComponent(name);
    setActivePage(name);
  }

  const Page = pages.find((p) => p.name === activePage).component;

  return (
    <div className="app-layout">
      <Sidebar navigation={navigation} activePage={activePage} setActivePage={open} />

      <main className="main-content">
        <Navbar activePage={activePage} />
        <div className="page-content">
          <Page />
        </div>
      </main>
    </div>
  );
}

export default App;
