
const institutions = [
  "Hospital",
  "Police Station",
  "Fire Department",
  "Traffic Control",
  "College",
  "Government",
];

export default function NetworkGraph() {
  return (
    <div className="network-graph">
      <div className="core-node">CITYPULSE CORE NETWORK</div>

      <div className="network-connections">
        {institutions.map((name, index) => (
          <div className="network-node" key={name}>
            <div className="connection-line"></div>
            <div className="institution-node">
              <span>{String(index + 1).padStart(2, "0")}</span>
              {name}
              <small>Network Node</small>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
