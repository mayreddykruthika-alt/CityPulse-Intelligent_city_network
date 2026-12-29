# CityPulse

## Intelligent City Network Resilience and Traffic Management

CityPulse monitors a smart-city network built in Cisco Packet Tracer, detects failures,
explains the likely cause, recommends a recovery and verifies that it worked.

Institutions: Hospital, Police, Fire, Traffic Control, College, Government (plus a NOC).

## What it does

1. **Network awareness** - live device and host status, zones, topology map.
2. **Traffic priority** - four classes, matching the QoS policy on the routers.
3. **Mobility** - detects the ambulance moving and checks its new address and connectivity.
4. **Path intelligence** - weighted Dijkstra, alternatives, bottlenecks, live path trace.
5. **Incidents** - detection, timeline and root-cause explanation.
6. **Recovery** - recommends the standby link and verifies the result.

## What is real and what is not

| Item | Source |
|---|---|
| Device and host reachability, addresses, switch ports, path trace | **Live** from the Packet Tracer Network Controller |
| Link up/down state and root cause | **Inferred** from reachability and the network design |
| Latency, utilization, loss, congestion, bandwidth allocation | **Simulated** (typed into the dashboard; Packet Tracer does not provide them) |
| Router reconfiguration | **Manual**: CityPulse shows the commands, a person types them |
| Router QoS | Configured on the routers; class matching checked, congestion not tested in Packet Tracer |

## How it fits together

```
Packet Tracer (NOC-CTRL controller, port 58000)
   -> FastAPI backend (reads every 5 s, port 8000) -> SQLite (database/citypulse.db)
   -> React dashboard (port 5173)
```

## Requirements

- Cisco Packet Tracer 9.0.1
- Python 3.12 (the version used in testing)
- Node.js 20 or newer
- Network file: `network/packet_tracer/citypulse_network.pkt`

## Setup on macOS

From the project folder:

```bash
python3.12 -m venv backend/venv
backend/venv/bin/python -m pip install -r backend/requirements.txt
cp backend/.env.example backend/.env
npm --prefix frontend install
```

## Setup on Windows (PowerShell)

From the project folder. Do not copy `backend\venv` or `frontend\node_modules` from a Mac.

```powershell
py -3.12 -m venv backend\venv
backend\venv\Scripts\python -m pip install -r backend\requirements.txt
copy backend\.env.example backend\.env
npm --prefix frontend install
```

## Connect Packet Tracer

1. Open `citypulse_network.pkt` and wait for the links to turn green.
2. Click **NOC-CTRL > Config > Controller** (under REAL WORLD) and tick **Access Enabled** (port 58000).
3. Put that controller's username and password in `backend/.env`
   (`PT_CONTROLLER_USERNAME`, `PT_CONTROLLER_PASSWORD`). Never commit this file.

## Run (two terminals)

Backend, macOS:

```bash
backend/venv/bin/python -m uvicorn app.main:app --app-dir backend --port 8000
```

Backend, Windows:

```powershell
backend\venv\Scripts\python -m uvicorn app.main:app --app-dir backend --port 8000
```

Dashboard (both):

```bash
npm --prefix frontend run dev
```

Open http://localhost:5173. The top bar should say **Packet Tracer: Connected**.
API documentation: http://127.0.0.1:8000/docs

## Tests

```bash
backend/venv/bin/python -m pytest testing
```

On Windows use `backend\venv\Scripts\python -m pytest testing`.
Demonstration scenarios and their results: `documentation/test_scenarios.md`.

## Troubleshooting

| Dashboard says | Do this |
|---|---|
| Backend Offline | Start the backend. |
| Disconnected | Open the .pkt file and tick Access Enabled on NOC-CTRL. |
| Authentication Failed | Fix the username or password in `backend/.env`, restart the backend. |
| Synchronization Error | See the System Logs page. |

A change in Packet Tracer appears after the controller notices it plus a 20 second settling
time (`PT_SETTLE_SECONDS`), so allow up to a minute.

## Limits

- Runs on one computer; there is no login on the dashboard.
- The controller lists routers as "Unsupported"; only their reachability is used.
- Reachability alone cannot always separate a broken link from a dead router; CityPulse says so.

## Project structure

`backend` (API, engine, integration), `frontend` (dashboard), `network` (Packet Tracer file and
device configurations), `database` (SQLite), `documentation`, `testing`.
