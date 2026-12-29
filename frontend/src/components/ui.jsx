import { useLive } from "../live/LiveContext";

export function Card({ title, description, badge, children }) {
  return (
    <section className="content-card">
      <div className="card-head">
        <div>
          <h3>{title}</h3>
          {description && <p className="section-description">{description}</p>}
        </div>
        {badge && <SourceBadge kind={badge} />}
      </div>
      {children}
    </section>
  );
}

const SOURCES = {
  live: "LIVE from Packet Tracer",
  historical: "HISTORICAL (stored)",
  simulated: "SIMULATED",
  design: "DESIGN model",
  inferred: "INFERRED",
  none: "NO DATA YET",
};

export function SourceBadge({ kind }) {
  return <span className={`source-badge ${kind}`}>{SOURCES[kind] || kind}</span>;
}

/* Live data turns into historical data as soon as the controller is gone. */
export function useDataSource() {
  const { status } = useLive();
  if (status?.state === "backend_offline") return "historical";
  return status?.data_source || "none";
}

const STATES = {
  connected: ["Connected", "good"],
  connecting: ["Connecting", "wait"],
  disconnected: ["Disconnected", "bad"],
  authentication_failed: ["Authentication Failed", "bad"],
  synchronization_error: ["Synchronization Error", "bad"],
  backend_offline: ["Backend Offline", "bad"],
};

export function ConnectionPill() {
  const { status } = useLive();
  const [label, tone] = STATES[status?.state] || ["Checking", "wait"];
  return (
    <span className={`connection-pill ${tone}`} title={status?.detail}>
      <span className="pill-dot"></span>
      Packet Tracer: {label}
    </span>
  );
}

export function ErrorNote({ text }) {
  return text ? <p className="error-message">{text}</p> : null;
}

export function Empty({ children }) {
  return <p className="empty-message">{children}</p>;
}

export function Table({ head, rows, empty = "Nothing to show yet." }) {
  if (!rows.length) return <Empty>{empty}</Empty>;
  return (
    <div className="table-wrapper">
      <table>
        <thead>
          <tr>{head.map((h) => <th key={h}>{h}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((cells, i) => (
            <tr key={i}>{cells.map((cell, j) => <td key={j}>{cell}</td>)}</tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function Select({ label, value, onChange, options }) {
  return (
    <label>
      {label}
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        {options.map((option) => <option key={option}>{option}</option>)}
      </select>
    </label>
  );
}

// The database stores UTC without a time zone marker
export function formatTime(value) {
  if (!value) return "—";
  const zoned = /Z|[+-]\d\d:\d\d$/.test(value) ? value : `${value}Z`;
  return new Date(zoned).toLocaleString([], {
    day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit", second: "2-digit",
  });
}

export const words = (text) => String(text || "").replaceAll("_", " ");
