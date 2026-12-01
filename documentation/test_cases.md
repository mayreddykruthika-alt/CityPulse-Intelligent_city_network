
# CityPulse Test Cases

| Test ID | Feature | Test Scenario | Expected Result |
|---|---|---|---|
| TC01 | Backend | Start FastAPI application | Backend starts successfully |
| TC02 | Dashboard | Request dashboard information | Dashboard data is returned |
| TC03 | Device Monitoring | Retrieve registered devices | Device list is displayed |
| TC04 | Connectivity | Ping a reachable device | Device is identified as online |
| TC05 | Connectivity | Ping an unreachable device | Device is identified as offline |
| TC06 | Latency | Measure response time | Latency is recorded |
| TC07 | Packet Loss | Simulate packet loss | Packet loss is detected |
| TC08 | Congestion | Increase link utilization | Congestion warning is generated |
| TC09 | Failure Detection | Disable a network link in a test scenario | Failure is identified |
| TC10 | Routing | Calculate shortest path | Shortest path is returned |
| TC11 | Recovery | Simulate a link failure | Alternate path is calculated if one exists |
| TC12 | Database | Store an incident | Incident is saved |
| TC13 | Dashboard | Load network metrics | Metrics are displayed |

## Evaluation Metrics

- Device availability.
- Average latency.
- Packet loss percentage.
- Bandwidth utilization.
- Number of detected incidents.
- Alternate route availability.
- Recovery calculation result.

## Testing Note

Results must be recorded during actual execution. Expected results are not evidence that a test has passed.
