import IncidentPicker from "../components/IncidentPicker";
import { Empty, SourceBadge, Table, words } from "../components/ui";

const CERTAINTY = {
  single_cause: "One failure explains everything seen.",
  ambiguous: "More than one failure would look exactly like this. Check each one.",
  unexplained: "No single failure explains this. There may be several faults.",
};

export default function RootCause() {
  return (
    <IncidentPicker title="Root-Cause Diagnosis" description="Worked out by elimination from which devices stopped responding.">
      {({ incident }) => {
        const d = incident.details;
        if (!d?.candidates) return <p className="result-box">{incident.description || "No diagnosis for this incident."}</p>;
        return (
          <>
            <p><SourceBadge kind={incident.source === "simulated" ? "simulated" : "inferred"} /></p>
            <p className="result-box">{d.summary}{"\n\n"}{CERTAINTY[d.certainty]}</p>
            <p>Affected zones: {d.affected_zones.join(", ") || "none"}</p>
            <h3>Possible causes</h3>
            <Table
              head={["Kind", "What", "How to confirm it"]}
              empty="No single candidate."
              rows={d.candidates.map((c) => [words(c.kind), c.target, c.how_to_confirm])}
            />
            <h3>Evidence</h3>
            {d.evidence.length
              ? <ul>{d.evidence.map((line) => <li key={line}>{line}</li>)}</ul>
              : <Empty>None recorded.</Empty>}
          </>
        );
      }}
    </IncidentPicker>
  );
}
