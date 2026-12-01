
import { useState } from "react";
import {
  LayoutDashboard, Network, Activity, Monitor,
  AlertTriangle, Route, Settings
} from "lucide-react";

import Sidebar from "./components/Sidebar";
import Navbar from "./components/Navbar";

import Dashboard from "./pages/Dashboard";
import NetworkTopology from "./pages/NetworkTopology";
import TrafficMonitoring from "./pages/TrafficMonitoring";
import DeviceMonitoring from "./pages/DeviceMonitoring";
import IncidentManagement from "./pages/IncidentManagement";
import RouteOptimization from "./pages/RouteOptimization";
import SettingsPage from "./pages/Settings";

const navigation = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "Network Topology", icon: Network },
  { name: "Traffic Monitoring", icon: Activity },
  { name: "Device Monitoring", icon: Monitor },
  { name: "Incident Management", icon: AlertTriangle },
  { name: "Route Optimization", icon: Route },
  { name: "Settings", icon: Settings },
];

function App() {
  const [activePage, setActivePage] = useState("Dashboard");

  const pages = {
    Dashboard: <Dashboard />,
    "Network Topology": <NetworkTopology />,
    "Traffic Monitoring": <TrafficMonitoring />,
    "Device Monitoring": <DeviceMonitoring />,
    "Incident Management": <IncidentManagement />,
    "Route Optimization": <RouteOptimization />,
    Settings: <SettingsPage />,
  };

  return (
    <div className="app-layout">
      <Sidebar
        navigation={navigation}
        activePage={activePage}
        setActivePage={setActivePage}
      />

      <main className="main-content">
        <Navbar activePage={activePage} />
        <div className="page-content">
          {pages[activePage]}
        </div>
      </main>
    </div>
  );
}

export default App;
