# CityPulse — Phase 0: Findings, Architecture and Network Design

Status: **proposal, awaiting approval. No project code has been changed.**
Date: 2026-12-06. Packet Tracer installed: **9.0.1 (macOS)**.

---------------------------------------------------------------------------
## 1. Existing repository — what is there

Repo cloned from `mayreddykruthika-alt/CityPulse-Intelligent_city_network` (4 commits, ~2,200 lines).

| Layer | What exists | Real or dummy |
|---|---|---|
| Backend | FastAPI app (`backend/app/main.py`), routers: dashboard, devices, metrics, incidents, routes | Works as CRUD; **no data is ever written** except by manual POSTs |
| Database | SQLite + SQLAlchemy: `devices, network_links, network_metrics, incidents, recovery_logs` | Tables are created at startup; **nothing seeds or fills them**. `network_links` is never used |
| Routing | NetworkX graph in `routing/topology.py` (Core-1/2/3 triangle + 6 institutions, static weights), Dijkstra in `shortest_path.py`, alternate route in `alternate_route.py` | Real algorithm, but the **graph is hard-coded** and weights never change |
| Recovery | `routing/recovery.py` | Only computes an alternate path and writes `recovery_status="Simulated"`. No verification, no device action |
| Monitoring | `ping_monitor.py` (real `ping`), `bandwidth_monitor.py` (psutil of the **Mac's** NIC), `packet_monitor.py` (scapy), `device_monitor.py` | Functions exist but **no API or scheduler calls them**. Bandwidth is the host's, not the city network's |
| Analysis | threshold helpers (congestion, failure, performance, traffic) | Reasonable pure functions; reusable as-is |
| Frontend | React + Vite, 7 pages, Recharts, axios, `@xyflow/react` installed | Dashboard/Devices/Traffic/Incidents read the API and poll every 10 s. **Topology graph is a static div list** (xyflow unused). Route page has hard-coded node list |
| Packet Tracer | `network/packet_tracer/citypulse_topology.pkt` (identical to the one on your Desktop), `network_diagram.png` is a **0-byte file** | `.pkt` is binary/encrypted; I cannot read it. Config files are *plans*, not configs ("will be added later") |
| Tests | 3 test files | `test_routing.py` and `test_monitoring.py` test NetworkX/helpers directly, not the app. `test_api.py` hits the live SQLite file |
| Docs | abstract, problem statement, architecture, test cases | Honest: they state PT and the app are **not connected** |

### Problems found
1. **No Packet Tracer ↔ Python link of any kind** (the main gap).
2. Database is empty; dashboard shows zeros until someone POSTs data by hand.
3. `simulate_recovery` passes the failed link as both the failed link *and* the source/destination, so it only finds a detour between the two ends of that one link, not for real traffic flows. Recovery is never verified.
4. Links have no latency/loss/utilisation, so "weighted metrics" path selection does not exist yet.
5. `backend/requirements.txt` is saved as **UTF-16** (BOM `ff fe`). `pip` may reject or mis-read it; must be re-saved as UTF-8.
6. README/venv instructions are Windows PowerShell; need macOS equivalents.
7. `@app.on_event("startup")` is deprecated in current FastAPI (use lifespan).
8. Naive timestamps (`datetime.utcnow`), no schemas, parameters passed as query strings on POST.
9. SQLite file path is inside the repo (`database/citypulse.db`), not git-ignored guarantee not verified.
10. The UI-demo screenshot on your Desktop is a third-party product (Aryaka) — I will treat it only as a layout *inspiration* (hub-and-spoke topology map + status counters), not copy branding.

### Worth keeping
Dijkstra/NetworkX approach, the Core-1/2/3 triangle topology (I keep that exact naming), the threshold analysers, the React page/component structure, the dark/clean styling, ping helper, the `/api` URL prefix.

---------------------------------------------------------------------------
## 2. Packet Tracer 9.0.1 integration — what I verified on your Mac

Packet Tracer is running (PID 8831) with these local listeners:

| Port | Evidence | What it is (verified vs. inferred) |
|---|---|---|
| **58000** (127.0.0.1) | HTTP 200, HTML titled "Network Controller", JSON error bodies | **Verified:** PT's built-in *Network Controller* REST server, Cisco-DNA-Center-style (`/api/v1/...`) |
| 8001 (127.0.0.1) | Returns "You have successfully logged in to Cisco Packet Tracer" | Verified: NetAcad **login callback**, irrelevant to us |
| 39000 (all interfaces) | Accepts TCP, sends no banner. PT binary contains "Allow Remote Applications", `--pt-ipc-port`, `IPC_VERSION` | **Inferred:** PT's IPC port for external applications. Protocol is **undocumented**; I have not spoken to it and will not guess |
| 38000 (all interfaces) | PT binary string table | **Inferred:** Multiuser (PTMP) default port. Not useful for us |

### Why your browser showed `{"response": false, "version": "1.0"}`
That is just the controller answering an unauthenticated request. It proves the server is alive, nothing more — as you suspected.

### What the controller told me (read-only probes, no credentials sent)
* `POST /api/v1/ticket` with an empty body → `TICKET_BAD_USER: "User account is not found. Create a user account before requesting a ticket."`
* `GET /api/v1/network-device` → `REST_API_EXTERNAL_ACCESS: "Network Controller not set up. Connect to this Network Controller using a simulated web browser inside Cisco Packet Tracer to create an administrative account."`

**Meaning:** there are **no default credentials to find**. The admin account must be created by *you*, once, from a PC's simulated browser inside PT, pointed at a **Network Controller device placed in your topology**. After that we get a ticket (token) through `POST /api/v1/ticket` and call endpoints with it. I will not guess or brute-force anything.

### Endpoints present in the PT binary (62 strings, saved in `documentation/research/pt_controller_endpoint_strings.txt`)
Useful to us: `/network-device`, `/network-device/ip-address/:ip`, `/host`, `/host/ip-address/:ip`, `/topology/physical-topology`, `/network-health`, `/assurance/health`, `/flow-analysis` (path trace between two IPs), `/discovery`, `/global-credential/cli`, `/policy`, `/ticket`, `/user`.
These are **names only**. Request/response shapes and which ones actually work in PT 9.0.1 are **unverified** until the account exists.

### Honest capability assessment

| Need | Mechanism | Confidence | Notes |
|---|---|---|---|
| **A: PT → CityPulse** device list, reachability, host IPs, topology, health | Controller REST (58000), polled by Python | **High** that it exists; shapes unverified | Polling, not push. We turn changes into events by diffing snapshots |
| A: link/interface up/down in real time | Controller topology diff + ping/traceroute probes | Medium | Poll interval ~3-5 s. No push events exist as far as I can verify |
| **B: CityPulse → PT** connectivity test | Controller `flow-analysis` (path trace) if it works; otherwise ping from a PT PC | Medium | Needs a spike test |
| B: change device config (e.g. `no shutdown` on a standby link) | **No config-write endpoint found** in the controller list | **Not available via controller** | Options below |
| B alt 1 | SSH/Telnet from the Mac into a PT router/switch via a **Cloud-PT bridged to a Mac network interface** | Medium-low on Apple Silicon | Works for many users on Windows; macOS NIC bridging (esp. Wi-Fi) is often unreliable. **Needs a 10-minute experiment** |
| B alt 2 | PT IPC (39000) / script modules | Unknown | Undocumented. I will only try it if alt 1 fails and you agree; no guessing of protocol |
| B fallback (always works) | **Guided recovery:** CityPulse computes the alternate path, generates the exact CLI, you paste it into the PT router, CityPulse then *verifies* by polling + probing | High | Labelled "Recommended action — manually applied", never "auto-recovered" |

**Conclusion:** genuine **Direction A** (PT → Python → dashboard) is very likely achievable through the Network Controller. Genuine automated **Direction B** is *not confirmed*; it depends on the bridged-SSH experiment. The design supports all three levels and the dashboard will label each result as `LIVE (controller)`, `ADAPTER (probe)`, `SIMULATED`, or `HISTORICAL`, and each recovery as `AUTO-EXECUTED` or `MANUAL-APPLIED` — never a fake success.

---------------------------------------------------------------------------
## 3. Proposed architecture

```
 Cisco Packet Tracer 9.0.1
   ├─ Network Controller device ──REST :58000──┐   (Direction A, polling)
   └─ Cloud-PT ─bridged NIC── SSH/Telnet ──────┤   (Direction B, if experiment passes)
                                                ▼
 ┌────────────────── Python Integration Layer (backend/app/integration) ──────────────────┐
 │ PacketTracerAdapter (interface)                                                         │
 │   ├─ ControllerAdapter   (REST, ticket auth)                                            │
 │   ├─ CliAdapter          (SSH/Telnet via Cloud-PT, optional)                            │
 │   ├─ ManualAdapter       (operator pastes CLI / confirms)                               │
 │   └─ MockAdapter         (tests + clearly-labelled demo mode)                           │
 │ NetworkDiscoveryService · TopologySyncService · DeviceStatusMonitor · LinkStatusMonitor │
 │ ConnectivityTestingService · NetworkCommandService · EventProcessingService ·           │
 │ RecoveryVerificationService                                                             │
 └──────────────────────────────┬──────────────────────────────────────────────────────────┘
                                ▼  normalised events/snapshots (pure data, no PT types)
 ┌────────────────── Engine (backend/app/engine) — pure Python, no PT, no DB ─────────────┐
 │ topology graph · traffic classifier · congestion · link-cost + Dijkstra + k-paths ·     │
 │ bottleneck · mobility · incident detector · root-cause · self-healing planner           │
 └──────────────────────────────┬──────────────────────────────────────────────────────────┘
                                ▼
 FastAPI (REST + WebSocket /ws)  ──►  MongoDB (Motor, async) `citypulse_db`  ──►  React dashboard
```

Rules: the engine never imports the adapter or Mongo (unit-testable alone); every record carries `source` ∈ `live|adapter|simulated|historical`; Mongo via **Motor** (FastAPI is async); config only through `.env`.

### MongoDB
`mongod` 8.0.28 is installed (Homebrew) but **not running**. SQLite → Mongo: I will write a *read-only* one-off migration script (SQLite is currently empty of real data, so this is mostly a formality) and leave the `.db` file untouched.

### Python version
System `python3` is 3.14.7; Homebrew also has 3.12. I recommend a **3.12 venv** (safest wheels for pydantic/motor/scapy on Apple Silicon).

---------------------------------------------------------------------------
## 4. New Packet Tracer city network — design

> **SUPERSEDED by Section 7 (Option B, lean collapsed-core), chosen by the user on 2026-12-07.** Section 4 is kept only as the rejected "Option A" for reference.

### 4.1 Design principles
Three layers (core / distribution / access) · one zone per institution · VLAN per role · inter-VLAN routing on distribution multilayer switches (SVIs) · OSPF single area · **two kinds of redundancy**: automatic (core triangle) and *CityPulse-controlled* (standby links that are administratively shut until recovery) · DHCP + DNS centrally in the NOC · ACLs for zone policy · basic QoS.

### 4.2 Logical topology
```
                         ┌──────── NOC zone 7 (on DS-2) ────────┐
                         │ NOC-SRV(DHCP/DNS) NOC-PC  NetCtrl  Cloud│
                         └───────────────┬──────────────────────┘
   CORE      Core-1 ◄──────────► Core-2 ◄──────────► Core-3
                │  ╲                │                ╱  │
                │   ╰───────── (triangle) ─────────╯    │
   DISTRIB    DS-1 ·· standby ·· DS-2 ·· standby ·· DS-3
              /   \              /  |  \            /   \
   ACCESS  Hosp  Police       Fire Traffic NOC   College  Govt
```
`——` active, `··` administratively-down standby link (enabled by CityPulse recovery).

### 4.3 Packet Tracer devices (verify names in your PT; models marked * I am confident about)

| Qty | Role | Model (Packet Tracer) | Category in PT |
|---|---|---|---|
| 3 | Core routers `Core-1..3` | **Cisco 2911*** (3× GigE) | Network Devices → Routers |
| 3 | Distribution L3 switches `DS-1..3` | **Cisco 3650-24PS*** | Network Devices → Switches |
| 7 | Access switches `ACC-HOSP/POL/FIRE/TRAF/COLL/GOV/NOC` | **Cisco 2960-24TT*** | Network Devices → Switches |
| 6 | Institution PCs | PC-PT* | End Devices |
| 6 | Institution servers | Server-PT* | End Devices |
| 1 | Mobile emergency unit `AMB-01` | Laptop-PT* (wired) | End Devices |
| 1 | `NOC-SRV` (DHCP, DNS) | Server-PT* | End Devices |
| 1 | `NOC-PC` | PC-PT* | End Devices |
| 1 | `NOC-CTRL` | **Network Controller** (PT 9 end-device; exact palette name to confirm on screen) | End Devices |
| 1 | `NOC-CLOUD` | Cloud-PT (host bridge experiment) | Network Devices → WAN Emulation |
| **30** | total | | |

Cables: **copper straight-through** between unlike devices (router↔switch, switch↔PC/server); **copper cross-over** between like devices (router↔router, DS↔DS). Per-link cable is in the table below and repeated in the tutorial.

Naming: `Core-n`, `DS-n`, `ACC-<ZONE>`, `<ZONE>-PC`, `<ZONE>-SRV`, `AMB-01`, `NOC-*`. Hostnames in config match the PT label and the backend device `name`.

### 4.4 Zones, VLANs, addressing (rule: VLAN `Zx` ⇄ subnet `10.Z.x.0/24`)

| Zone | Z | Behind | VLAN users | VLAN servers | VLAN mgmt |
|---|---|---|---|---|---|
| Hospital | 1 | DS-1 | 11 → 10.1.1.0/24 | 12 → 10.1.2.0/24 | 19 → 10.1.9.0/24 |
| Police | 2 | DS-1 | 21 → 10.2.1.0/24 | 22 → 10.2.2.0/24 | 29 → 10.2.9.0/24 |
| Fire | 3 | DS-2 | 31 → 10.3.1.0/24 | 32 → 10.3.2.0/24 | 39 → 10.3.9.0/24 |
| Traffic Mgmt | 4 | DS-2 | 41 → 10.4.1.0/24 | 42 → 10.4.2.0/24 | 49 → 10.4.9.0/24 |
| College | 5 | DS-3 | 51 → 10.5.1.0/24 | 52 → 10.5.2.0/24 | 59 → 10.5.9.0/24 |
| Government | 6 | DS-3 | 61 → 10.6.1.0/24 | 62 → 10.6.2.0/24 | 69 → 10.6.9.0/24 |
| NOC | 7 | DS-2 | 71 → 10.7.1.0/24 (ops PCs, controller) | 72 → 10.7.2.0/24 (DHCP/DNS/Cloud) | 79 → 10.7.9.0/24 |

Gateway = `.1` (SVI on the DS switch). Servers static (`.10`), user VLANs DHCP from `NOC-SRV` (10.7.2.10) via `ip helper-address`. Access-switch management IP `.2` in the mgmt VLAN. DNS: `NOC-SRV` hosts `hospital.city`, `police.city`, … A-records.

Point-to-point /30s (10.254.0.0/24) and loopbacks (OSPF router-id):

| Link | Subnet | Ends |
|---|---|---|
| Core-1 ↔ Core-2 | 10.254.0.0/30 | .1 / .2 |
| Core-2 ↔ Core-3 | 10.254.0.4/30 | .5 / .6 |
| Core-3 ↔ Core-1 | 10.254.0.8/30 | .9 / .10 |
| Core-1 ↔ DS-1 | 10.254.0.12/30 | .13 / .14 |
| Core-2 ↔ DS-2 | 10.254.0.16/30 | .17 / .18 |
| Core-3 ↔ DS-3 | 10.254.0.20/30 | .21 / .22 |
| DS-1 ↔ DS-2 *(standby)* | 10.254.0.24/30 | .25 / .26 |
| DS-2 ↔ DS-3 *(standby)* | 10.254.0.28/30 | .29 / .30 |

Loopback0: Core-1..3 = 10.255.0.1–3/32, DS-1..3 = 10.255.0.11–13/32.

### 4.5 Cabling table

| # | From (device port) | To (device port) | Cable | Mode |
|---|---|---|---|---|
| 1 | Core-1 Gi0/0 | Core-2 Gi0/0 | Crossover | routed |
| 2 | Core-2 Gi0/1 | Core-3 Gi0/0 | Crossover | routed |
| 3 | Core-3 Gi0/1 | Core-1 Gi0/1 | Crossover | routed |
| 4 | Core-1 Gi0/2 | DS-1 Gi1/0/24 | Straight | routed |
| 5 | Core-2 Gi0/2 | DS-2 Gi1/0/24 | Straight | routed |
| 6 | Core-3 Gi0/2 | DS-3 Gi1/0/24 | Straight | routed |
| 7 | DS-1 Gi1/0/23 | DS-2 Gi1/0/22 | Crossover | routed, **shutdown** (standby) |
| 8 | DS-2 Gi1/0/23 | DS-3 Gi1/0/22 | Crossover | routed, **shutdown** (standby) |
| 9 | DS-1 Gi1/0/1 | ACC-HOSP Gi0/1 | Straight | trunk |
| 10 | DS-1 Gi1/0/2 | ACC-POL Gi0/1 | Straight | trunk |
| 11 | DS-2 Gi1/0/1 | ACC-FIRE Gi0/1 | Straight | trunk |
| 12 | DS-2 Gi1/0/2 | ACC-TRAF Gi0/1 | Straight | trunk |
| 13 | DS-2 Gi1/0/3 | ACC-NOC Gi0/1 | Straight | trunk |
| 14 | DS-3 Gi1/0/1 | ACC-COLL Gi0/1 | Straight | trunk |
| 15 | DS-3 Gi1/0/2 | ACC-GOV Gi0/1 | Straight | trunk |
| 16-27 | each ACC Fa0/1 → `<ZONE>-PC` (users VLAN), Fa0/2 → `<ZONE>-SRV` (servers VLAN) | | Straight | access |
| 28 | ACC-HOSP Fa0/3 | AMB-01 (mobile; later moved to ACC-TRAF Fa0/3) | Straight | access (users VLAN) |
| 29-32 | ACC-NOC Fa0/1 NOC-SRV, Fa0/2 NOC-PC, Fa0/3 NOC-CTRL, Fa0/4 NOC-CLOUD | | Straight | access |

Exact port names (esp. the 3650 `Gi1/0/x` and Cloud-PT ports) will be confirmed against what PT shows when you hover over the device; if a name differs I'll adapt the tutorial.

### 4.6 Routing, redundancy, services, security
* **OSPF process 1, area 0**, all /30 links as point-to-point; loopbacks as router-id; user-VLAN SVIs `passive-interface`. Link cost set explicitly (`ip ospf cost`) so CityPulse's link-cost model and OSPF agree.
* **Automatic redundancy:** Core-1/2/3 triangle → loss of any single core link re-converges via the third router in seconds (no CityPulse action needed; CityPulse *detects, explains and records* it).
* **CityPulse-controlled recovery:** loss of a DS uplink (e.g. Core-1↔DS-1) isolates Hospital+Police; recovery = `no shutdown` on the DS-1↔DS-2 standby link (both ends), OSPF re-converges, CityPulse **verifies with pings** before marking recovered.
* **DHCP/DNS:** DHCP pools on `NOC-SRV` for the 7 user VLANs; `ip helper-address 10.7.2.10` on SVIs. This is what makes the **mobility** demo real: moving `AMB-01` to `ACC-TRAF` yields a new VLAN, new subnet/gateway, new DHCP lease.
* **ACLs (zone policy):** College (5) may not reach Hospital/Police/Fire servers; Government may reach all servers; emergency zones (1,2,3) reach each other and Traffic freely; NOC reaches everything; everyone reaches NOC DHCP/DNS.
* **QoS:** ACL-based class-maps → `EMERGENCY` (zones 1,2,3 + AMB-01), `INSTITUTIONAL` (gov/traffic servers), `NORMAL` (college/gov users), default `BACKGROUND`; policy-map on core/DS uplinks with `priority`/`bandwidth` where PT supports it (I will tell you honestly if PT 9.0.1 rejects a command). Matches CityPulse's four traffic classes.
* **Failure scenarios built in:** (1) Core-1↔Core-2 down → OSPF auto-reroute; (2) Core-1↔DS-1 down → CityPulse-guided standby activation; (3) Core-2 power/failed → reroute via triangle (DS-2 isolated → standby); (4) access trunk down; (5) congestion via PT traffic generator / large pings on one link.

---------------------------------------------------------------------------
## 5. Roadmap (your priority order)

| Phase | What | Needs you in PT? |
|---|---|---|
| **1. PT network** (stages 0-6) | 0 devices & cabling → 1 access VLANs/trunks → 2 DS SVIs + routed links → 3 OSPF → 4 DHCP/DNS → 5 ACL + QoS → 6 failure drills. Config text saved to `network/configurations/`; tests after each stage | **Yes, stage by stage; I stop and wait** |
| **2. Integration spike** | Create Network Controller admin in PT → I probe the real endpoints → experiment Cloud-PT SSH → decide adapter level; write `documentation/integration_findings.md` | Yes (a few clicks) |
| **3. Engine + MongoDB** | Pure-Python engine, Mongo (Motor) repositories, indexes, schemas, SQLite migration script, `.env.example`, unit tests | Mongo start only |
| **4. Integration layer + API** | Adapters/services, event processing, WebSocket, new REST modules | No |
| **5. Dashboard** | 16 sections, React Flow topology, source badges, connection states | No |
| **6. Scenarios & docs** | 9 test scenarios, scripts, README for macOS | Yes, to run failures |

---------------------------------------------------------------------------
## 6. Open questions for you
1. Approve the topology (3 core routers + 3 DS L3 switches + 7 access switches, ~30 devices)? In particular the **standby links** (more demonstrable healing) vs. making every uplink active/active.
2. Please send a **screenshot of your teammate's existing PT topology** (optional; I cannot read the `.pkt`). I'll reuse anything good.
3. Confirm your PT palette has a **Network Controller** device (End Devices) and a **Cloud-PT** (Network Devices → WAN Emulation); a screenshot of those two categories is enough.

---------------------------------------------------------------------------
## 7. APPROVED DESIGN — Option B: lean collapsed-core (16 devices)

Reuses the teammate's idea (3-router triangle, one switch per two institutions) and adds what was missing: VLANs, inter-VLAN routing, DHCP/DNS, NOC, ACL/QoS, a controlled standby link.

### 7.1 Devices
| Qty | Name | Model |
|---|---|---|
| 3 | Core-1, Core-2, Core-3 | Cisco 2911 |
| 3 | SW-HOSP-POL, SW-FIRE-TRAF, SW-COLL-GOV | Cisco 2960-24TT |
| 6 | HOSP-PC, POL-PC, FIRE-PC, TRAF-PC, COLL-PC, GOV-PC | PC-PT |
| 1 | AMB-01 (mobile emergency unit) | Laptop-PT |
| 1 | NOC-SRV (DHCP + DNS) | Server-PT |
| 1 | NOC-PC (browser used to create the controller admin) | PC-PT |
| 1 | NOC-CTRL | Network Controller |
Cloud-PT (host bridge) is deferred to the integration spike (Phase 2). Per-institution servers are optional, added later if wanted.

### 7.2 Zones, VLANs, subnets (VLAN = 10 x zone, subnet = 10.zone.0.0/24, gateway .1)
| Zone | VLAN | Subnet | Gateway | Router / sub-interface | Switch |
|---|---|---|---|---|---|
| Hospital | 10 | 10.1.0.0/24 | .1 | Core-1 Gi0/2.10 | SW-HOSP-POL |
| Police | 20 | 10.2.0.0/24 | .1 | Core-1 Gi0/2.20 | SW-HOSP-POL |
| Fire | 30 | 10.3.0.0/24 | .1 | Core-2 Gi0/2.30 | SW-FIRE-TRAF |
| Traffic Mgmt | 40 | 10.4.0.0/24 | .1 | Core-2 Gi0/2.40 | SW-FIRE-TRAF |
| NOC | 70 | 10.7.0.0/24 | .1 | Core-2 Gi0/2.70 | SW-FIRE-TRAF |
| College | 50 | 10.5.0.0/24 | .1 | Core-3 Gi0/2.50 | SW-COLL-GOV |
| Government | 60 | 10.6.0.0/24 | .1 | Core-3 Gi0/2.60 | SW-COLL-GOV |
| Mgmt | 99 | 10.99.N.0/24 (N = core 1..3), router .1, switch .2 | | Core-N Gi0/2.99 | each switch |

Static: NOC-SRV 10.7.0.10, NOC-CTRL 10.7.0.20. Everything else DHCP from NOC-SRV via `ip helper-address 10.7.0.10`.

### 7.3 Core links (/30, OSPF process 1 area 0, loopbacks 10.255.0.N/32)
| Link | Ports | Subnet | State |
|---|---|---|---|
| Core-1 <-> Core-2 | Gi0/0 <-> Gi0/0 | 10.254.0.0/30 | active |
| Core-2 <-> Core-3 | Gi0/1 <-> Gi0/0 | 10.254.0.4/30 | active |
| Core-3 <-> Core-1 | Gi0/1 <-> Gi0/1 | 10.254.0.8/30 | **standby: shutdown by default**, enabled by CityPulse recovery (highest cost, matches backend weight 5) |

Active topology is a line Core-1 - Core-2 - Core-3 with the NOC in the middle. Failure of Core-1<->Core-2 or Core-2<->Core-3 isolates an edge router -> detect -> compute alternate -> `no shutdown` the standby link -> OSPF converges -> verify by ping. (Optional demo: leave the third link active to show automatic OSPF re-routing.)

### 7.4 Cabling
| # | From | To | Cable |
|---|---|---|---|
| 1-3 | Core triangle as in 7.3 | | Cross-over |
| 4 | Core-1 Gi0/2 | SW-HOSP-POL Gi0/1 | Straight |
| 5 | Core-2 Gi0/2 | SW-FIRE-TRAF Gi0/1 | Straight |
| 6 | Core-3 Gi0/2 | SW-COLL-GOV Gi0/1 | Straight |
| 7-9 | SW-HOSP-POL Fa0/1 HOSP-PC (VLAN10), Fa0/2 POL-PC (VLAN20), Fa0/3 AMB-01 (VLAN10) | | Straight |
| 10-14 | SW-FIRE-TRAF Fa0/1 FIRE-PC (30), Fa0/2 TRAF-PC (40), Fa0/3 *spare: AMB-01 moves here, VLAN 40*, Fa0/4 NOC-SRV (70), Fa0/5 NOC-CTRL (70), Fa0/6 NOC-PC (70) | | Straight |
| 15-16 | SW-COLL-GOV Fa0/1 COLL-PC (50), Fa0/2 GOV-PC (60) | | Straight |

### 7.5 Services and policy
OSPF with router-id = loopback; DHCP on NOC-SRV; DNS names `hospital.city` etc.; ACLs: College blocked from Hospital/Police/Fire; emergency zones (1,2,3), Traffic and NOC reach each other; QoS classes EMERGENCY / INSTITUTIONAL / NORMAL / BACKGROUND on router uplinks where PT accepts the commands.
Mobility demo: AMB-01 on SW-HOSP-POL Fa0/3 (VLAN 10, 10.1.0.x) -> moved to SW-FIRE-TRAF Fa0/3 (VLAN 40, 10.4.0.x): new subnet, gateway, DHCP lease.

### 7.6 Stages
0 devices/cabling -> 1 switch VLANs/trunks -> 2 router sub-interfaces + OSPF -> 3 DHCP/DNS -> 4 ACL + QoS -> 5 controller admin + failure drills.
