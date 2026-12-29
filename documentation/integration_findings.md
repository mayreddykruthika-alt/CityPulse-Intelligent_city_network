# Packet Tracer integration findings (verified by experiment)

Packet Tracer 9.0.1, topology citypulse_v2.pkt. Probe script: `backend/tools/pt_probe.py` (GET only).

## 2026-12-07 - authentication and first read
- NOC-CTRL: Config > REAL WORLD > Controller > Access Enabled, port 58000.
- Admin account created from NOC-PC browser (http://10.7.0.20). Credentials live only in backend/.env.
- `POST /api/v1/ticket` {username,password} -> HTTP 201, fields serviceTicket, idleTimeout, sessionTimeout.
- Ticket sent as header `X-Auth-Token`.
- HTTP 200 for: network-device, host, topology/physical-topology, network-health,
  assurance/health, assurance/health-issues, discovery, flow-analysis.
- All were EMPTY (no devices added to the controller yet). Field shapes still unverified.

## Not yet verified
Device/host/link data shapes, update latency after a link failure, flow-analysis path trace,
any write/config capability (none found so far).

## 2026-12-07 - six devices added (Provisioning > Network Device)
- Switches (2960): Managed. Gives hostname, model, interface count, uptime, reachability and
  neighbour links (connectedInterfaceName / connectedNetworkDeviceName), including toward the routers.
- Routers (2911): collectionStatus "Unsupported", reachabilityFailureReason NOT_VALIDATED, but
  reachabilityStatus "Reachable" and ipAddresses are returned. Cause not established.
- Hosts: name, IP, MAC, type, access switch + port, pingStatus. (Enough for mobility detection.)
- physical-topology: nodes only (3 switches), links empty -> build links from device neighbour lists.
- Baseline: documentation/research/snapshots/01_baseline.json

## 2026-12-07 - failure experiment 1: shutdown Core-1 Gi0/0 (standby link off)
- Controller marked 10.255.0.1 and SW-HOSP-POL "Unreachable" ("Unable to ping to device."),
  HOSP-PC / POL-PC / AMB-01 pingStatus FAILURE, network-health 100 -> 66, numUnreachable 2.
- Neighbour lists and host ports keep their last known values while unreachable (stale data:
  CityPulse must not treat them as proof a link is up).
- Detection latency: not measured. Snapshot: research/snapshots/02_core1_core2_down.json

## 2026-12-07 - recovery experiment 1: standby link enabled by hand (manually applied)
- `no shutdown` on Core-1 Gi0/1 and Core-3 Gi0/1 while Core-1 Gi0/0 still down.
- Controller: all devices reachable, all hosts pingStatus SUCCESS, health 100/100, numUnreachable 0.
  Verified recovery. Snapshot: research/snapshots/03_standby_enabled.json
- Router-to-router links are not reported by the controller: link state must be INFERRED from
  device reachability against the designed topology.

## 2026-12-08 - QoS (network/configurations/stage4/QoS_all_routers.txt)
- PT 9.0.1 accepts class-map/policy-map on 2911; `show policy-map interface Gi0/0` counts matches.
- Core-1 Gi0/0: EMERGENCY 94 pkts. Core-3 Gi0/0: EMERGENCY 4, INSTITUTIONAL 90, NORMAL 49,
  class-default 191. Core-2 output not reviewed.
- Queue/drop counters all 0 (no congestion). Preferential treatment under load NOT demonstrated;
  any congestion demo in CityPulse must be labelled simulated.

## 2026-12-08 - Phase 4: path trace and live backend
- `POST /api/v1/flow-analysis` {sourceIP, destIP} (format taken from the controller's own web
  client) -> 201 {flowAnalysisId}; `GET /flow-analysis/{id}` -> status COMPLETED and hop list.
  HOSP-PC -> GOV-PC: Core-1, Core-2, Core-3 (switch hop shown as UNKNOWN). DELETE returned 500.
  Behaviour while a link is down: NOT YET TESTED.
- Backend monitor connected, 15 devices live, no incidents on a healthy network.

## 2026-12-08 - live failure test through CityPulse (Core-1 Gi0/0 shut)
- Incident opened automatically from live data; final diagnosis: link Core-1--Core-2 or Core-1,
  Critical, Hospital + Police; recommended enabling Core-1--Core-3.
- Controller updated devices in steps (AMB-01 first, +15 s Core-1 and SW, +10 s HOSP/POL),
  producing two intermediate diagnoses -> added PT_SETTLE_SECONDS (default 20).
- flow-analysis returns COMPLETED for broken paths too (NOC-PC -> HOSP-PC ended at Core-2):
  success must be judged from the last hop. Detection latency: not measured.
- Recovery verified live: standby Core-1--Core-3 enabled by hand; all 5 devices responded and the
  incident became Mitigated 103 s after the action was recorded (includes typing time). Path traces
  NOC-PC/GOV-PC -> HOSP-PC then reached the target through Core-3 -> Core-1.
- A "not verified" event was logged 2 s after recording, before any command was typed ->
  failures are now recorded only after a 120 s grace period.
- Network restored (Core-1 Gi0/0 up, standby shut on Core-1 and Core-3, saved): all devices
  online, traces go Core-2 -> Core-1 again; incident 1 closed by the operator.

## Dashboard check (Phase 5)
- All 18 pages loaded against the live backend with no console errors; live path trace and the
  priority simulation worked from the UI.
- Failure, recovery, close, ambulance move, simulated congestion, device add/delete and backend
  offline were checked in the UI by REPLAYING captured states into a temporary database.
  A live failure and a live AMB-01 move watched on the dashboard are still to be done (Phase 6).
