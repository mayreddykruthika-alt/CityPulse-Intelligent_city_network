import { BACKEND_URL } from "../services/api";


export default function SettingsPage() {
  return (
    <section className="content-card">
      <h2>Settings</h2>
      <p className="section-description">CityPulse application information</p>

      <div className="settings-row">
        <span>Application</span>
        <strong>CityPulse</strong>
      </div>
      <div className="settings-row">
        <span>Version</span>
        <strong>1.0.0</strong>
      </div>
      <div className="settings-row">
        <span>Backend API</span>
        <strong>{BACKEND_URL}</strong>
      </div>
      <div className="settings-row">
        <span>Database</span>
        <strong>SQLite</strong>
      </div>
      <div className="settings-row">
        <span>Network algorithm</span>
        <strong>Dijkstra shortest path</strong>
      </div>
    </section>
  );
}
