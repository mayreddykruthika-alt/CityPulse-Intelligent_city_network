import axios from "axios";

export const BACKEND_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const api = axios.create({
  baseURL: `${BACKEND_URL}/api`,
  timeout: 10000,
});

export const getDashboard = () => api.get("/dashboard");
export const getDevices = () => api.get("/devices");
export const getMetrics = () => api.get("/metrics");
export const getIncidents = () => api.get("/incidents");

export const addDevice = (device) => api.post("/devices", null, {
  params: device,
});
export const deleteDevice = (id) => api.delete(`/devices/${id}`);

export const addIncident = (incident) => api.post("/incidents", null, {
  params: incident,
});

export const getRoutes = () => api.get("/routes");

export const findShortestRoute = (source, destination) =>
  api.post("/routes/shortest", { source, destination });

export const simulateFailure = (source, destination) =>
  api.post("/simulation/failure", { source, destination });

// Live network
export const getStatus = () => api.get("/integration/status");
export const syncNow = () => api.post("/integration/sync", null, { timeout: 30000 });
export const getTopology = () => api.get("/topology");
export const getZones = () => api.get("/zones");
export const analyzePath = (source, destination) =>
  api.get("/paths/analyze", { params: { source, destination } });
export const getBottlenecks = () => api.get("/bottlenecks");
export const addLinkMetrics = (sample) => api.post("/metrics/links", sample);
export const classifyTraffic = (source_ip, destination_ip) =>
  api.get("/traffic/classify", { params: { source_ip, destination_ip } });
export const simulateTraffic = (demand) => api.post("/traffic/simulate", demand);
// A path trace waits for Packet Tracer, so it needs a longer timeout
export const testConnectivity = (source, destination) =>
  api.post("/connectivity/test", { source, destination }, { timeout: 40000 });
export const getTimeline = (id) => api.get(`/incidents/${id}/timeline`);
export const closeIncident = (id) => api.post(`/incidents/${id}/close`);
export const resolveIncident = (id) => api.patch(`/incidents/${id}/resolve`);
export const getRecovery = () => api.get("/recovery");
export const markRecoveryApplied = (id) => api.post(`/recovery/${id}/applied`);
export const getMobility = () => api.get("/mobility");
export const getHistory = () => api.get("/history/observations");
export const getLogs = () => api.get("/logs");

export const errorText = (error) =>
  error.response?.data?.detail
    ? String(error.response.data.detail)
    : "Could not connect to the backend. Check that the API is running.";

export default api;
