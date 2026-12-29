import { useState } from "react";
import { analyzePath, errorText, getTopology, testConnectivity } from "../services/api";
import { useApi } from "../live/LiveContext";
import { Card, ErrorNote, Select, SourceBadge, Table } from "../components/ui";
import { CLASS_LABELS } from "../services/classes";

export default function PathIntelligence() {
  const topology = useApi(getTopology);
  const [source, setSource] = useState("HOSP-PC");
  const [destination, setDestination] = useState("GOV-PC");
  const [analysis, setAnalysis] = useState(null);
  const [trace, setTrace] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const names = (topology.data?.nodes || []).map((n) => n.id).sort();

  async function run(request, store) {
    setBusy(true);
    setError("");
    store(null);
    try {
      store((await request(source, destination)).data);
    } catch (problem) {
      setError(errorText(problem));
    }
    setBusy(false);
  }

  const choose = (setter) => (value) => {
    setter(value);
    setAnalysis(null);
    setTrace(null);
  };

  return (
    <>
      <Card title="Path Intelligence" description="Weighted Dijkstra over the city design, skipping links an incident blames.">
        <div className="route-form">
          <Select label="Source" value={source} onChange={choose(setSource)} options={names} />
          <Select label="Destination" value={destination} onChange={choose(setDestination)} options={names} />
        </div>
        <div className="button-row">
          <button className="primary-button" disabled={busy} onClick={() => run(analyzePath, setAnalysis)}>
            Analyze best path
          </button>
          <button className="secondary-button" disabled={busy} onClick={() => run(testConnectivity, setTrace)}>
            Trace in Packet Tracer
          </button>
        </div>
        {busy && <p className="empty-message">Working…</p>}
        <ErrorNote text={error || topology.error} />
      </Card>

      {trace && (
        <Card title="Packet Tracer path trace" description={trace.note} badge="live">
          <p className={trace.reached ? "success-banner" : "incident-banner"}>
            {trace.reached ? "Destination reached." : `Not reached. The path stops at ${trace.stopped_at || "the source"}.`}
            {" "}Traffic class: {CLASS_LABELS[trace.class]}.
          </p>
          <p className="path-line">{trace.hops.map((h) => (h.name === "UNKNOWN" ? "(switch)" : h.name)).join("  →  ")}</p>
        </Card>
      )}

      {analysis && (
        <Card title="Path analysis" description={analysis.explanation} badge="design">
          {analysis.best && (
            <>
              <p className="path-line">{analysis.best.nodes.join("  →  ")}</p>
              <p>
                Score {analysis.best.score}. Narrowest hop: {analysis.bottleneck.link} with{" "}
                {analysis.bottleneck.available_mbps} Mbps free.
              </p>
              <Table
                head={["Hop", "OSPF cost", "Latency", "Utilization", "Loss", "Score"]}
                rows={analysis.best.hops.map((h) => [
                  h.link, h.breakdown.base, h.breakdown.latency_ms, h.breakdown.utilization_pct,
                  h.breakdown.loss_pct, h.score,
                ])}
              />
              <p><SourceBadge kind="simulated" /> Latency, utilization and loss come only from values you enter.
                Routers themselves choose paths by OSPF cost.</p>
              <h3>Alternatives</h3>
              <Table
                head={["Path", "Score"]}
                empty="No alternative path with the current links."
                rows={analysis.alternatives.map((p) => [p.nodes.join(" → "), p.score])}
              />
            </>
          )}
        </Card>
      )}
    </>
  );
}
