import { useState } from "react";
import { addLinkMetrics, errorText, getBottlenecks, getTopology } from "../services/api";
import { useApi, useLive } from "../live/LiveContext";
import { Card, ErrorNote, Select, Table, words } from "../components/ui";

export default function Bottlenecks() {
  const bottlenecks = useApi(getBottlenecks);
  const topology = useApi(getTopology);
  const { bump } = useLive();
  const [link, setLink] = useState("Core-1--Core-2");
  const [values, setValues] = useState({ utilization_pct: 95, latency_ms: 150, loss_pct: 0 });
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const links = (topology.data?.links || []).map((l) => l.id);

  async function send(sample) {
    try {
      const { data } = await addLinkMetrics({ link_id: link, ...sample });
      setMessage(data.problems.length
        ? `Recorded. ${link} is now over its limits, so a SIMULATED incident was opened.`
        : `Recorded. ${link} is within limits.`);
      setError("");
      bump();
    } catch (problem) {
      setError(errorText(problem));
    }
  }

  const submit = (event) => {
    event.preventDefault();
    send(Object.fromEntries(Object.entries(values).map(([k, v]) => [k, Number(v)])));
  };

  return (
    <>
      <Card title="Degraded links" description="Limits: utilization 80%, latency 100 ms, loss 10%." badge="simulated">
        <ErrorNote text={bottlenecks.error} />
        <Table
          head={["Link", "Measure", "Value", "Limit"]}
          empty="No link is over its limits."
          rows={(bottlenecks.data?.degraded || []).map((p) => [p.link, words(p.metric), p.value, p.threshold])}
        />
      </Card>

      <Card title="Single points of failure" description="Losing any of these links would split the city network." badge="design">
        <Table
          head={["Link"]}
          rows={(bottlenecks.data?.single_points_of_failure || []).map((l) => [l])}
          empty="None."
        />
      </Card>

      <Card title="Enter a link measurement" description="Use this to demonstrate congestion. Nothing is changed in Packet Tracer." badge="simulated">
        <form onSubmit={submit}>
          <div className="route-form">
            <Select label="Link" value={link} onChange={setLink} options={links} />
            {[["utilization_pct", "Utilization %", 100], ["latency_ms", "Latency ms"], ["loss_pct", "Loss %", 100]].map(([key, label, max]) => (
              <label key={key}>
                {label}
                <input type="number" min="0" max={max} required value={values[key]}
                  onChange={(e) => setValues({ ...values, [key]: e.target.value })} />
              </label>
            ))}
          </div>
          <div className="button-row">
            <button className="primary-button">Record measurement</button>
            <button type="button" className="secondary-button"
              onClick={() => send({ utilization_pct: 0, latency_ms: 0, loss_pct: 0 })}>
              Reset this link to normal
            </button>
          </div>
        </form>
        <ErrorNote text={error} />
        {message && <p className="result-box">{message}</p>}
      </Card>
    </>
  );
}
