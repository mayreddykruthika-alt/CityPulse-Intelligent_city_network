
import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000/api",
  timeout: 10000,
});

export const getDashboard = () => api.get("/dashboard");
export const getDevices = () => api.get("/devices");
export const getMetrics = () => api.get("/metrics");
export const getIncidents = () => api.get("/incidents");

export const addDevice = (device) => api.post("/devices", null, {
  params: device,
});

export const addIncident = (incident) => api.post("/incidents", null, {
  params: incident,
});

export const getRoutes = () => api.get("/routes");

export const findShortestRoute = (source, destination) =>
  api.post("/routes/shortest", { source, destination });

export const simulateFailure = (source, destination) =>
  api.post("/simulation/failure", { source, destination });

export default api;
