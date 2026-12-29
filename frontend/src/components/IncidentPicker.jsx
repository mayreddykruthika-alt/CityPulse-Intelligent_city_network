import { useState } from "react";
import { getIncidents, getTimeline } from "../services/api";
import { useApi } from "../live/LiveContext";
import { Card, Empty, ErrorNote, formatTime } from "./ui";

/* Choose an incident (newest by default) and hand its full record to the page. */
export default function IncidentPicker({ title, description, children }) {
  const incidents = useApi(getIncidents);
  const [chosen, setChosen] = useState(null);
  const id = chosen ?? incidents.data?.[0]?.id;
  const timeline = useApi(
    () => (id ? getTimeline(id) : Promise.resolve({ data: null })),
    String(id),
  );

  return (
    <Card title={title} description={description}>
      <ErrorNote text={incidents.error || timeline.error} />
      {incidents.data && !incidents.data.length && <Empty>No incidents recorded.</Empty>}
      {!!incidents.data?.length && (
        <div className="route-form">
          <label>
            Incident
            <select value={id} onChange={(e) => setChosen(Number(e.target.value))}>
              {incidents.data.map((i) => (
                <option key={i.id} value={i.id}>
                  #{i.id} {i.title} ({i.status}, {formatTime(i.created_at)})
                </option>
              ))}
            </select>
          </label>
        </div>
      )}
      {timeline.data && children(timeline.data)}
    </Card>
  );
}
