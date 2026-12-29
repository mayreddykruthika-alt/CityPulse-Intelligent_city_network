import { useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { errorText, simulateTraffic } from "../services/api";
import { Card, ErrorNote, Table } from "../components/ui";
import { CLASS_LABELS } from "../services/classes";

const CONGESTED = { capacity_mbps: 100, emergency: 40, institutional: 40, normal: 40, background: 60 };
const NAMES = { capacity_mbps: "Link capacity", ...CLASS_LABELS };

export default function PriorityMonitoring() {
  const [form, setForm] = useState(CONGESTED);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  async function run(event) {
    event.preventDefault();
    try {
      const numbers = Object.fromEntries(Object.entries(form).map(([k, v]) => [k, Number(v)]));
      setResult((await simulateTraffic(numbers)).data);
      setError("");
    } catch (problem) {
      setError(errorText(problem));
    }
  }

  return (
    <Card
      title="Priority Monitoring"
      description="Shows who gets bandwidth when one link is overloaded. This is a calculation using the router policy shares. Packet Tracer does not report real traffic volumes."
      badge="simulated"
    >
      <form onSubmit={run}>
        <div className="route-form">
          {Object.entries(NAMES).map(([key, label]) => (
            <label key={key}>
              {label} (Mbps)
              <input type="number" min={key === "capacity_mbps" ? 1 : 0} required value={form[key]}
                onChange={(e) => setForm({ ...form, [key]: e.target.value })} />
            </label>
          ))}
        </div>
        <button className="primary-button">Run simulation</button>
      </form>
      <ErrorNote text={error} />

      {result && (
        <>
          <p className={result.congested ? "incident-banner" : "result-box"}>
            Offered load {result.offered_mbps} Mbps on a {result.capacity_mbps} Mbps link
            ({result.offered_load_pct}%). {result.congested ? "The link is congested." : "No congestion."}
          </p>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={result.classes}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar isAnimationActive={false} dataKey="demand_mbps" name="Requested" fill="#b9c8dc" />
                <Bar isAnimationActive={false} dataKey="allocated_mbps" name="Received" fill="#3987d8" />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <Table
            head={["Class", "Requested", "Received", "Dropped"]}
            rows={result.classes.map((c) => [c.label, c.demand_mbps, c.allocated_mbps, c.dropped_mbps])}
          />
        </>
      )}
    </Card>
  );
}
