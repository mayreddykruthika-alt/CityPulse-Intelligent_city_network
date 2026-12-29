import { useMemo, useState } from "react";
import { Background, Controls, Handle, Position, ReactFlow } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { Laptop, Monitor, Network, Router, Server, ShieldCheck } from "lucide-react";

import { getTopology } from "../services/api";
import { useApi } from "../live/LiveContext";
import { Empty, ErrorNote, formatTime, words } from "./ui";

const FIXED = {
  "Core-1": [170, 100], "Core-2": [520, 0], "Core-3": [870, 100],
  "SW-HOSP-POL": [170, 220], "SW-FIRE-TRAF": [520, 220], "SW-COLL-GOV": [870, 220],
};

const EDGE_STYLES = {
  up_inferred: { stroke: "#32a877", strokeWidth: 2 },
  down_inferred: { stroke: "#d9534f", strokeWidth: 4 },
  suspected: { stroke: "#e29a2d", strokeWidth: 4, strokeDasharray: "8 5" },
  standby_off: { stroke: "#a9b4c4", strokeWidth: 2, strokeDasharray: "4 6" },
  unknown: { stroke: "#a9b4c4", strokeWidth: 2 },
};

function iconFor(node) {
  if (node.type === "router") return Router;
  if (node.type === "switch") return Network;
  if (node.type === "controller") return ShieldCheck;
  if (node.id === "NOC-SRV") return Server;
  if (node.id === "AMB-01") return Laptop;
  return Monitor;
}

function DeviceNode({ data }) {
  const Icon = iconFor(data);
  return (
    <div className={`device-node ${data.status} ${data.type}`}>
      <Handle type="target" position={Position.Top} className="center-handle" />
      <Icon size={17} />
      <strong>{data.id}</strong>
      <small>{data.zone || data.type}</small>
      <Handle type="source" position={Position.Top} className="center-handle" />
    </div>
  );
}

const nodeTypes = { device: DeviceNode };

function layout(topology) {
  const perSwitch = {};
  return topology.nodes.map((node) => {
    let position = FIXED[node.id];
    if (!position) {
      // Hosts sit in two columns under the switch they are plugged into now
      const link = topology.links.find((l) => l.target === node.id);
      const [x] = FIXED[link?.source] || [520];
      const index = (perSwitch[link?.source] = (perSwitch[link?.source] ?? -1) + 1);
      position = [x + (index % 2 ? 70 : -70), 330 + Math.floor(index / 2) * 85];
    }
    return { id: node.id, type: "device", data: node, position: { x: position[0], y: position[1] } };
  });
}

export default function NetworkGraph({ height = 520 }) {
  const { data, error } = useApi(getTopology);
  const [selected, setSelected] = useState(null);

  const nodes = useMemo(() => (data ? layout(data) : []), [data]);
  const edges = useMemo(
    () =>
      (data?.links || []).map((link) => ({
        id: link.id,
        source: link.source,
        target: link.target,
        type: "straight",
        style: EDGE_STYLES[link.state],
        label: link.source.startsWith("Core") && link.target.startsWith("Core")
          ? `${link.standby ? "standby, " : ""}cost ${link.cost}` : undefined,
      })),
    [data],
  );

  if (!data) return error ? <ErrorNote text={error} /> : <Empty>Loading the network map…</Empty>;

  const detail = data.nodes.find((n) => n.id === selected);
  const links = data.links.filter((l) => l.source === selected || l.target === selected);

  return (
    <>
      <ErrorNote text={error} />
      <div className="flow-box" style={{ height }}>
        <ReactFlow
          nodes={nodes}
          edges={edges}
          nodeTypes={nodeTypes}
          onNodeClick={(_, node) => setSelected(node.id)}
          nodesDraggable={false}
          nodesConnectable={false}
          fitView
          minZoom={0.3}
        >
          <Background />
          <Controls showInteractive={false} />
        </ReactFlow>
      </div>

      <div className="legend">
        <span><i style={{ background: "#32a877" }}></i>Up</span>
        <span><i style={{ background: "#d9534f" }}></i>Down</span>
        <span><i style={{ background: "#e29a2d" }}></i>Suspected</span>
        <span><i style={{ background: "#a9b4c4" }}></i>Standby off / unknown</span>
        <span>Observed: {formatTime(data.observed_at)}</span>
      </div>
      <p className="section-description">{data.link_state_note} Click a device for details.</p>

      {detail && (
        <div className="result-box">
          <strong>{detail.id}</strong> — {detail.type}, {detail.status}
          {"\n"}IP address: {detail.ip || "not known"}
          {detail.zone && `\nZone: ${detail.zone}`}
          {detail.location && `\nPlugged into: ${detail.location}`}
          {links.map((l) => `\nLink ${l.id}: ${words(l.state)}`).join("")}
        </div>
      )}
    </>
  );
}
