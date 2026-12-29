
import { useState } from "react";
import { findShortestRoute, simulateFailure } from "../services/api";

const nodes = [
  "Hospital", "Police", "Fire", "Traffic",
  "College", "Government", "Core-1", "Core-2", "Core-3"
];

export default function RouteOptimization() {
  const [source, setSource] = useState("Hospital");
  const [destination, setDestination] = useState("Government");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  async function handleFindRoute() {
    try {
      const response = await findShortestRoute(source, destination);
      setResult(response.data);
      setError("");
    } catch {
      setError("Route calculation failed. Check the selected node names and backend.");
    }
  }

  async function handleFailureSimulation() {
    try {
      const response = await simulateFailure(source, destination);
      setResult(response.data);
      setError("");
    } catch {
      setError("Failure simulation failed. Check the backend response.");
    }
  }

  return (
    <section className="content-card">
      <h2>Route Optimization</h2>
      <p className="section-description">
        Demo on a simplified static graph, not live data. For the real network use Path Intelligence.
      </p>

      <div className="route-form">
        <label>
          Source
          <select value={source} onChange={(e) => setSource(e.target.value)}>
            {nodes.map((node) => <option key={node}>{node}</option>)}
          </select>
        </label>

        <label>
          Destination
          <select value={destination} onChange={(e) => setDestination(e.target.value)}>
            {nodes.map((node) => <option key={node}>{node}</option>)}
          </select>
        </label>
      </div>

      <div className="button-row">
        <button className="primary-button" onClick={handleFindRoute}>
          Find Shortest Route
        </button>
        <button className="secondary-button" onClick={handleFailureSimulation}>
          Simulate Link Failure
        </button>
      </div>

      {error && <p className="error-message">{error}</p>}

      {result && (
        <pre className="result-box">
          {JSON.stringify(result, null, 2)}
        </pre>
      )}
    </section>
  );
}
