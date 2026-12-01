
# CityPulse

## Intelligent City-Wide Network Management and Self-Healing Communication System

CityPulse is a smart-city network management platform designed to monitor network performance, detect failures and congestion, calculate alternate routes and display network conditions through a centralized dashboard.

## Project Features

- Network device monitoring.
- Latency and packet loss measurement.
- Bandwidth and traffic utilization monitoring.
- Network congestion detection.
- Network failure detection.
- Shortest-path calculation.
- Alternate route calculation.
- Simulated network recovery.
- Incident and recovery logging.
- Centralized React dashboard.

## Smart City Institutions

1. Hospital
2. Police Station
3. Fire Department
4. Traffic Control
5. College
6. Government

## Technology Stack

| Component | Technology |
|---|---|
| Network Simulation | Cisco Packet Tracer |
| Backend | Python, FastAPI |
| Frontend | React, Vite |
| Database | SQLite |
| Database Toolkit | SQLAlchemy |
| Routing | NetworkX |
| Packet Analysis | Scapy |
| System Monitoring | psutil |
| Charts | Recharts |

## Project Structure

- backend: API, monitoring, analysis, routing and database.
- frontend: React dashboard and components.
- network: Packet Tracer topology and scenarios.
- database: SQLite database.
- documentation: Project documentation.
- testing: Automated tests.

## Backend Setup

Open a terminal inside the backend folder.

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies if required:

```powershell
python -m pip install -r requirements.txt
```

Start the backend:

```powershell
python -m uvicorn app.main:app --reload
```

Backend address:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

## Frontend Setup

Open another terminal inside the frontend folder.

Install dependencies:

```powershell
npm install
```

Start the development server:

```powershell
npm run dev
```

Frontend address:

http://localhost:5173

## Running Tests

Open a terminal in the project root and run:

```powershell
python -m pytest testing -v
```

## Current Implementation Scope

The initial version focuses on the backend API, dashboard, monitoring modules, graph-based routing and simulated recovery.

Cisco Packet Tracer integration, live packet monitoring, real-time device measurements and actual router reconfiguration will be developed and tested progressively.

## Project Goal

To improve visibility and reliability of communication networks connecting essential smart-city institutions.
