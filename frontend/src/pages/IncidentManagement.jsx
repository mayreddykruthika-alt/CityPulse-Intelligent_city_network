import { useState } from "react";
import { errorText, getIncidents, resolveIncident } from "../services/api";
import { useApi, useLive } from "../live/LiveContext";
import IncidentTable from "../components/IncidentTable";
import { Card, ErrorNote, Table } from "../components/ui";

export default function IncidentManagement() {
  const { data, error } = useApi(getIncidents);
  const { bump } = useLive();
  const [problem, setProblem] = useState("");
  const incidents = data || [];
  // Outages are closed on the Self-Healing page; only records without a diagnosis are closed here
  const manual = incidents.filter((i) => i.status === "Open" && !i.kind);

  async function resolve(id) {
    try {
      await resolveIncident(id);
      bump();
    } catch (failure) {
      setProblem(errorText(failure));
    }
  }

  return (
    <>
      <Card title="Incident Detection" description="Network failures, congestion alerts and recovery incidents, newest first.">
        <ErrorNote text={error || problem} />
        <IncidentTable incidents={incidents} />
      </Card>

      {!!manual.length && (
        <Card title="Manually reported incidents">
          <Table
            head={["#", "Incident", ""]}
            rows={manual.map((i) => [
              i.id, i.title,
              <button className="secondary-button" onClick={() => resolve(i.id)}>Mark resolved</button>,
            ])}
          />
        </Card>
      )}
    </>
  );
}
