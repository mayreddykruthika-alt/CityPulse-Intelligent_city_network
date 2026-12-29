import { useState } from "react";
import { errorText, syncNow } from "../services/api";
import { useLive } from "../live/LiveContext";
import { Card, ConnectionPill, ErrorNote, SourceBadge, Table, formatTime, useDataSource } from "../components/ui";

const HELP = [
  ["Connected", "CityPulse is reading the Packet Tracer controller."],
  ["Connecting", "A connection attempt is in progress."],
  ["Disconnected", "Open the .pkt file in Packet Tracer and check that NOC-CTRL has Access Enabled."],
  ["Authentication Failed", "Check the controller username and password in backend/.env, then restart the backend."],
  ["Synchronization Error", "The controller answered with something unexpected. See System Logs."],
  ["Backend Offline", "Start the CityPulse backend."],
];

export default function ConnectionStatus() {
  const { status, bump, refresh } = useLive();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const source = useDataSource();

  async function sync() {
    setBusy(true);
    try {
      await syncNow();
      setError("");
    } catch (problem) {
      setError(errorText(problem));
    }
    refresh();
    bump();
    setBusy(false);
  }

  return (
    <>
      <Card title="Packet Tracer Connection" description="CityPulse reads the Network Controller (NOC-CTRL) inside Packet Tracer.">
        <p><ConnectionPill /></p>
        <div className="settings-row"><span>Detail</span><strong>{status?.detail || "—"}</strong></div>
        <div className="settings-row"><span>Last successful read</span><strong>{formatTime(status?.last_sync)}</strong></div>
        <div className="settings-row"><span>Checked every</span><strong>{status?.poll_seconds || "—"} seconds</strong></div>
        <div className="settings-row"><span>Data now shown</span><SourceBadge kind={source} /></div>
        <br />
        <button className="primary-button" onClick={sync} disabled={busy}>{busy ? "Reading…" : "Read now"}</button>
        <ErrorNote text={error} />
      </Card>

      <Card title="What each status means">
        <Table head={["Status", "Meaning / what to do"]} rows={HELP} />
      </Card>
    </>
  );
}
