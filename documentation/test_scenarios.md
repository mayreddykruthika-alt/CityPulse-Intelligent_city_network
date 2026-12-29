# CityPulse demonstration scenarios

Results are filled in only after the scenario was actually run.

| # | Scenario | Steps | Expected | Result (2026-12-08) |
|---|---|---|---|---|
| 1 | Normal connectivity | City Overview; trace paths on Path Intelligence | All devices online; traces reach | **Passed**: 15/15 online; 5 traces reached |
| 2 | Link failure | `shutdown` Core-1 Gi0/0 | Incident for Hospital and Police on the dashboard | **Passed** live: one incident, correct diagnosis at once |
| 3 | Alternate path | Enable standby Core-1--Core-3 | Traffic goes via Core-3 | **Passed** live: GOV-PC to HOSP-PC went Core-3 then Core-1 |
| 4 | Self-healing with verification | Self-Healing page, press "I am applying", type commands | Status "verified", incident "Mitigated" | **Passed** live with the dashboard button: verified 91 s after pressing it |
| 5 | Congestion (simulated) | Bottlenecks: Core-1--Core-2, 95% and 150 ms; then reset | Simulated incident opens, then resolves | **Passed** (path score rose to 241.5) |
| 6 | Prioritization (simulated) | Priority Monitoring, default values (180 Mbps on 100) | Emergency receives all it asks | **Passed**: emergency 40/40, institutional 40/40, normal 20/40, background 0/60 |
| 7 | Mobility | Move AMB-01 to SW-FIRE-TRAF Fa0/3, renew DHCP | Hospital to Traffic, checks pass | **Passed** live: 10.1.0.101 to 10.4.0.101, both checks passed; a short AMB-01 incident opened while unplugged and resolved itself |
| 8 | Incident timeline | Incident Timeline after scenarios 2-4 | Events in order | **Passed**: detected, recommended, applied, verified, in order |
| 9 | Persistence after restart | Restart the backend | History still there | **Passed**: incidents, events, recoveries unchanged |
