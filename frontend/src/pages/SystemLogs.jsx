import { useState } from "react";
import { getLogs } from "../services/api";
import { useApi } from "../live/LiveContext";
import StatusBadge from "../components/StatusBadge";
import { Card, ErrorNote, Select, Table, formatTime } from "../components/ui";

export default function SystemLogs() {
  const { data, error } = useApi(getLogs);
  const [category, setCategory] = useState("all");
  const logs = data || [];
  const categories = ["all", ...new Set(logs.map((l) => l.category))];

  return (
    <Card title="System Logs" description="Connection changes and commands sent to Packet Tracer." badge="historical">
      <ErrorNote text={error} />
      <div className="route-form">
        <Select label="Category" value={category} onChange={setCategory} options={categories} />
      </div>
      <Table
        head={["Time", "Level", "Category", "Message"]}
        rows={logs
          .filter((l) => category === "all" || l.category === category)
          .map((l) => [formatTime(l.at), <StatusBadge status={l.level} />, l.category, l.message])}
      />
    </Card>
  );
}
