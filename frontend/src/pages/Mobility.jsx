import { getMobility, getTopology } from "../services/api";
import { useApi } from "../live/LiveContext";
import { Card, Empty, ErrorNote, Table, formatTime, useDataSource } from "../components/ui";
import { CLASS_LABELS } from "../services/classes";

export default function Mobility() {
  const events = useApi(getMobility);
  const topology = useApi(getTopology);
  const ambulance = topology.data?.nodes.find((n) => n.id === "AMB-01");

  return (
    <>
      <Card title="Ambulance AMB-01" description="Where the mobile unit is connected now." badge={useDataSource()}>
        <ErrorNote text={events.error} />
        {ambulance ? (
          <Table
            head={["Status", "Zone", "IP address", "Plugged into"]}
            rows={[[ambulance.status, ambulance.zone || "unknown", ambulance.ip || "—", ambulance.location || "—"]]}
          />
        ) : <Empty>Not seen yet.</Empty>}
      </Card>

      <Card title="Movement history" description="Recorded when a device appears on another switch port or gets a new address, then checked." badge="historical">
        {events.data && !events.data.length && (
          <Empty>No movement yet. Move AMB-01's cable in Packet Tracer and renew its address to see one.</Empty>
        )}
        {(events.data || []).map((event) => {
          const d = event.details;
          return (
            <div className="record" key={event.id}>
              <strong>{event.device}: {d.from_zone || "unknown"} → {d.to_zone || "unknown"}</strong>
              <small>{formatTime(event.at)}</small>
              <p>{d.from_location} ({d.old_ip}) → {d.to_location} ({d.new_ip})</p>
              <p>Priority: {CLASS_LABELS[d.old_priority] || "—"} → {CLASS_LABELS[d.new_priority] || "—"}</p>
              {d.checks.map((c) => (
                <p key={c.check} className={c.passed ? "check-pass" : "check-fail"}>
                  {c.passed ? "✓ Passed" : "✗ Failed"}: {c.detail}
                </p>
              ))}
              {d.path_to_noc && <p>Path to the NOC: {d.path_to_noc.join(" → ")}</p>}
            </div>
          );
        })}
      </Card>
    </>
  );
}
