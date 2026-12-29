
import {
  ResponsiveContainer, LineChart, Line,
  XAxis, YAxis, CartesianGrid, Tooltip
} from "recharts";

export default function TrafficChart({ data = [] }) {
  const chartData = data.map((item, index) => ({
    time: item.recorded_at
      ? new Date(item.recorded_at).toLocaleTimeString()
      : `Sample ${index + 1}`,
    utilization: Number(item.utilization || 0),
    latency: Number(item.latency || 0),
  }));

  return (
    <div className="chart-container">
      {chartData.length === 0 ? (
        <p className="empty-message">No traffic metrics recorded yet.</p>
      ) : (
        <ResponsiveContainer width="100%" height={280}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="time" />
            <YAxis />
            <Tooltip />
            <Line
              isAnimationActive={false}
              type="monotone"
              dataKey="utilization"
              name="Utilization (%)"
              stroke="#3987d8"
              strokeWidth={3}
            />
            <Line
              isAnimationActive={false}
              type="monotone"
              dataKey="latency"
              name="Latency (ms)"
              stroke="#8b72d9"
              strokeWidth={2}
            />
          </LineChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}
