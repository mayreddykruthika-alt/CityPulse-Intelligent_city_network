
import StatusBadge from "./StatusBadge";

export default function IncidentTable({ incidents = [] }) {
  if (!incidents.length) {
    return <p className="empty-message">No incidents recorded.</p>;
  }

  return (
    <div className="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>Incident</th>
            <th>Severity</th>
            <th>Affected Device</th>
            <th>Status</th>
          </tr>
        </thead>

        <tbody>
          {incidents.map((incident) => (
            <tr key={incident.id}>
              <td>{incident.title}</td>
              <td><StatusBadge status={incident.severity} /></td>
              <td>{incident.affected_device || "Not specified"}</td>
              <td><StatusBadge status={incident.status} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
