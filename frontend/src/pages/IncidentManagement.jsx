
import { useEffect, useState } from "react";
import { getIncidents } from "../services/api";
import IncidentTable from "../components/IncidentTable";

export default function IncidentManagement() {
  const [incidents, setIncidents] = useState([]);

  useEffect(() => {
    getIncidents()
      .then((response) => setIncidents(Array.isArray(response.data) ? response.data : []))
      .catch((error) => console.error("Incident loading failed:", error));
  }, []);

  return (
    <section className="content-card">
      <h2>Incident Management</h2>
      <p className="section-description">
        View network failures, congestion alerts and recovery incidents.
      </p>
      <IncidentTable incidents={incidents} />
    </section>
  );
}
