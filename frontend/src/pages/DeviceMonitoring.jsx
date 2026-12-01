
import { useEffect, useState } from "react";
import { getDevices } from "../services/api";
import StatusBadge from "../components/StatusBadge";

export default function DeviceMonitoring() {
  const [devices, setDevices] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    getDevices()
      .then((response) => setDevices(Array.isArray(response.data) ? response.data : []))
      .catch(() => setError("Could not load devices."));
  }, []);

  return (
    <section className="content-card">
      <h2>Device Monitoring</h2>
      <p className="section-description">Registered devices across institutions</p>

      {error && <p className="error-message">{error}</p>}

      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Type</th>
              <th>Institution</th>
              <th>IP Address</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {devices.map((device) => (
              <tr key={device.id}>
                <td>{device.name}</td>
                <td>{device.device_type}</td>
                <td>{device.institution}</td>
                <td>{device.ip_address}</td>
                <td><StatusBadge status={device.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {!devices.length && !error && <p className="empty-message">No devices registered yet.</p>}
    </section>
  );
}
