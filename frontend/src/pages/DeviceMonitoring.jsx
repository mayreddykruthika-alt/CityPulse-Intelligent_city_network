import { useState } from "react";
import { addDevice, deleteDevice, errorText, getDevices, getTopology } from "../services/api";
import { useApi, useLive } from "../live/LiveContext";
import StatusBadge from "../components/StatusBadge";
import { Card, ErrorNote, Table, useDataSource } from "../components/ui";

const BLANK = { name: "", device_type: "", institution: "", ip_address: "" };
const FIELDS = { name: "Name", device_type: "Type", institution: "Institution", ip_address: "IP Address" };

export default function DeviceMonitoring() {
  const devices = useApi(getDevices);
  const topology = useApi(getTopology);
  const { bump } = useLive();
  const [form, setForm] = useState(BLANK);
  const [error, setError] = useState("");
  const monitored = new Set((topology.data?.nodes || []).map((n) => n.id));

  async function run(action) {
    try {
      await action();
      setError("");
      bump();
      return true;
    } catch (problem) {
      setError(errorText(problem));
      return false;
    }
  }

  async function register(event) {
    event.preventDefault();
    if (await run(() => addDevice(form))) setForm(BLANK);
  }

  function remove(device) {
    if (window.confirm(`Delete "${device.name}" from the CityPulse database?`)) {
      run(() => deleteDevice(device.id));
    }
  }

  return (
    <>
      <Card title="Device Management" description="Devices across institutions" badge={useDataSource()}>
        <ErrorNote text={devices.error || error} />
        <Table
          head={["Name", "Type", "Institution", "IP Address", "Status", ""]}
          empty="No devices registered yet."
          rows={(devices.data || []).map((d) => [
            d.name, d.device_type, d.institution, d.ip_address,
            <StatusBadge status={d.status} />,
            monitored.has(d.name)
              ? <small>monitored</small>
              : <button className="secondary-button" onClick={() => remove(d)}>Delete</button>,
          ])}
        />
      </Card>

      <Card title="Register a device" description="A record only. Devices added by hand are not monitored, so their status stays Unknown.">
        <form onSubmit={register}>
          <div className="route-form">
            {Object.entries(FIELDS).map(([key, label]) => (
              <label key={key}>
                {label}
                <input required value={form[key]} onChange={(e) => setForm({ ...form, [key]: e.target.value })} />
              </label>
            ))}
          </div>
          <button className="primary-button">Add device</button>
        </form>
      </Card>
    </>
  );
}
