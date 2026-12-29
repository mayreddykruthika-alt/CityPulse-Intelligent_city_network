
# CityPulse System Architecture

> Sections 1-5 describe the first prototype. The integrated system as built is described in
> the project README, `00_phase0_findings_and_design.md` (section 7) and `integration_findings.md`.

## 1. Overview

CityPulse follows a layered architecture consisting of the network simulation layer, monitoring layer, analysis layer, routing layer, backend API, database and frontend dashboard.

## 2. Architecture Layers

### Network Layer
- Cisco Packet Tracer network topology.
- Six institutional networks.
- Three core routers.
- Network links and connected devices.

### Monitoring Layer
- Device availability monitoring.
- Ping-based latency measurement.
- Packet loss measurement.
- Bandwidth and traffic monitoring.
- Packet inspection.

### Analysis Layer
- Traffic analysis.
- Congestion detection.
- Failure detection.
- Network performance evaluation.

### Routing and Recovery Layer
- Network topology representation using graphs.
- Dijkstra shortest-path calculation.
- Alternate route calculation after a link failure.
- Recovery event logging.

### Backend Layer
- Python.
- FastAPI.
- Uvicorn.
- REST API endpoints.

### Database Layer
- SQLite.
- SQLAlchemy.
- Devices table.
- Network links table.
- Network metrics table.
- Incidents table.
- Recovery logs table.

### Frontend Layer
- React.
- Vite.
- Axios.
- Recharts.
- Lucide React.

## 3. Data Flow

1. Network devices and links are represented in the network layer.
2. Monitoring modules collect network measurements.
3. Analysis modules evaluate the collected measurements.
4. Failure detection identifies abnormal conditions.
5. Routing algorithms calculate alternate paths.
6. The backend exposes the results through REST APIs.
7. SQLite stores device, metric, incident and recovery data.
8. React displays the information in the CityPulse dashboard.

## 4. Routing Algorithm

Dijkstra's shortest-path algorithm is used to find the minimum-cost path between two network nodes.

The initial graph uses link weights to represent routing cost. When a link failure is simulated, the failed link is excluded from the graph and an alternate path is calculated.

## 5. Important Implementation Note

The Python monitoring application and Cisco Packet Tracer are separate components in the initial prototype. Data exchange and live monitoring integration will be developed progressively.

The initial recovery feature demonstrates alternate-route calculation and recovery logging. It does not automatically reconfigure Cisco routers.
