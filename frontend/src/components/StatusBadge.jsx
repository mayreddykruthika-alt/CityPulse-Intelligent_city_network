
export default function StatusBadge({ status }) {
  const value = String(status || "Unknown").toLowerCase();

  let className = "status-badge";

  if (["online", "active", "resolved", "healthy", "info"].includes(value)) {
    className += " success";
  } else if (["offline", "critical", "high", "open"].includes(value)) {
    className += " danger";
  } else {
    className += " warning";
  }

  return <span className={className}>{status || "Unknown"}</span>;
}
