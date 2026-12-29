import IncidentPicker from "../components/IncidentPicker";
import { Table, formatTime, words } from "../components/ui";

export default function IncidentTimeline() {
  return (
    <IncidentPicker title="Incident Timeline" description="Everything that happened, in order. Stored in the database.">
      {({ events }) => (
        <Table
          head={["Time", "Event", "What happened"]}
          empty="No events were recorded for this incident."
          rows={events.map((e) => [formatTime(e.at), words(e.event), e.message])}
        />
      )}
    </IncidentPicker>
  );
}
