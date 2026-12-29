import NetworkGraph from "../components/NetworkGraph";
import { Card, useDataSource } from "../components/ui";

export default function NetworkTopology() {
  return (
    <Card
      title="Live Topology"
      description="Six institutional networks and the NOC, connected through three core routers."
      badge={useDataSource()}
    >
      <NetworkGraph height={640} />
    </Card>
  );
}
