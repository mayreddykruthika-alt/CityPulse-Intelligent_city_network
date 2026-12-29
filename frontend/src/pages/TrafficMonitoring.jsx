import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { getBottlenecks, getHistory, getMetrics } from "../services/api";
import { useApi } from "../live/LiveContext";
import TrafficChart from "../components/TrafficChart";
import { Card, Empty, ErrorNote, Table, formatTime } from "../components/ui";

export default function TrafficMonitoring() {
  const metrics = useApi(getMetrics);
  const history = useApi(getHistory);
  const bottlenecks = useApi(getBottlenecks);
  const changes = (history.data || []).map((h) => ({ ...h, time: formatTime(h.taken_at) }));

  return (
    <>
      <Card title="Unreachable devices over time" description="One point for each change the controller reported." badge="historical">
        <ErrorNote text={history.error} />
        {changes.length ? (
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={changes}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="time" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Line isAnimationActive={false} type="stepAfter" dataKey="unreachable_count" name="Unreachable devices" stroke="#d9534f" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : <Empty>No history yet.</Empty>}
      </Card>

      <Card title="Link measurements" description="Latest values entered on the Bottlenecks page." badge="simulated">
        <Table
          head={["Link", "Utilization %", "Latency ms", "Loss %"]}
          empty="No link measurements entered. Packet Tracer does not provide them."
          rows={Object.entries(bottlenecks.data?.metrics || {}).map(([link, m]) => [
            link, m.utilization_pct, m.latency_ms, m.loss_pct,
          ])}
        />
      </Card>

      <Card title="Stored metric records" description="Network utilization and latency records in the database" badge="historical">
        <ErrorNote text={metrics.error} />
        <TrafficChart data={[...(metrics.data || [])].reverse()} />
        <p>Recorded measurements: {metrics.data?.length || 0}</p>
      </Card>
    </>
  );
}
