import { useState } from "react";
import { classifyTraffic, errorText, getZones } from "../services/api";
import { useApi } from "../live/LiveContext";
import { Card, ErrorNote, Select, Table } from "../components/ui";
import { CLASS_LABELS, CLASS_TREATMENT } from "../services/classes";

export default function TrafficIntelligence() {
  const { data: zones, error } = useApi(getZones);
  const [source, setSource] = useState("Hospital");
  const [destination, setDestination] = useState("College");
  const [result, setResult] = useState("");
  const [problem, setProblem] = useState("");
  const names = (zones || []).map((z) => z.name);

  async function classify() {
    const gateway = (name) => zones.find((z) => z.name === name).gateway;
    try {
      const response = await classifyTraffic(gateway(source), gateway(destination));
      setResult(`${source} → ${destination}: ${CLASS_LABELS[response.data.class]}`);
      setProblem("");
    } catch (failure) {
      setProblem(errorText(failure));
    }
  }

  return (
    <>
      <Card title="Traffic Classes" description="How the routers separate traffic. A flow takes the higher class of its two ends." badge="design">
        <ErrorNote text={error} />
        <Table
          head={["Class", "Zones", "Router treatment"]}
          rows={Object.entries(CLASS_LABELS).map(([key, label]) => [
            label,
            (zones || []).filter((z) => z.priority === key).map((z) => z.name).join(", ") || "other traffic",
            CLASS_TREATMENT[key],
          ])}
        />
      </Card>

      <Card title="Classify a flow" description="Ask CityPulse which class traffic between two zones belongs to.">
        <div className="route-form">
          <Select label="From" value={source} onChange={setSource} options={names} />
          <Select label="To" value={destination} onChange={setDestination} options={names} />
        </div>
        <button className="primary-button" onClick={classify} disabled={!zones}>Classify</button>
        <ErrorNote text={problem} />
        {result && <p className="result-box">{result}</p>}
      </Card>
    </>
  );
}
