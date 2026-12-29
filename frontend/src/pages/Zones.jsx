import { getZones } from "../services/api";
import { useApi } from "../live/LiveContext";
import { Card, ErrorNote, Table, useDataSource } from "../components/ui";
import { CLASS_LABELS } from "../services/classes";

export default function Zones() {
  const { data, error } = useApi(getZones);

  return (
    <Card title="City Zones" description="Each institution has its own VLAN and subnet." badge={useDataSource()}>
      <ErrorNote text={error} />
      <Table
        head={["Zone", "VLAN", "Subnet", "Gateway", "Traffic class", "Hosts online", "Hosts"]}
        rows={(data || []).map((z) => [
          z.name, z.vlan, z.subnet, z.gateway, CLASS_LABELS[z.priority],
          `${z.online} / ${z.total}`, z.hosts.join(", ") || "none seen",
        ])}
      />
    </Card>
  );
}
