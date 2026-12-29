import StatusBadge from "./StatusBadge";
import { formatTime } from "./ui";

export default function IncidentTable({ incidents = [] }) {
  if (!incidents.length) {
    return <p className="empty-message">No incidents recorded.</p>;
  }

  return (
    <div className="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>Incident</th>
            <th>Severity</th>
            <th>Affected Device</th>
            <th>Detected</th>
            <th>Status</th>
          </tr>
        </thead>

        <tbody>
          {incidents.map((incident) => (
            <tr key={incident.id}>
              <td>{incident.id}</td>
              <td>{incident.title}</td>
              <td><StatusBadge status={incident.severity} /></td>
              <td>{incident.affected_device || "Not specified"}</td>
              <td>{formatTime(incident.created_at)}</td>
              <td><StatusBadge status={incident.status} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
