
import NetworkGraph from "../components/NetworkGraph";

export default function NetworkTopology() {
  return (
    <section className="content-card">
      <h2>Network Topology</h2>
      <p className="section-description">
        Six institutional networks connected through the CityPulse core network.
      </p>
      <NetworkGraph />
    </section>
  );
}
