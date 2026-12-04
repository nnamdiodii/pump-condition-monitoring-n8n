# Full Monitoring Logger — Evidence and Scope

## Why this dataset is included

The original portfolio package included a three-column dashboard extract sufficient for the vibration line chart. The complete file is [`data/pump_monitoring_full_log.csv`](../data/pump_monitoring_full_log.csv). The complete CSV now provides the **ten-field, end-to-end output** from the monitoring workflow. It documents both the simulated input/context measurements and the derived decisions recorded on every execution.

| Field | Role | What the export establishes |
|---|---|---|
| `timestamp` | Execution timestamp | 43 nonempty unique ISO 8601 timestamps with local offsets |
| `equipment` | Identity | Pump P-101 throughout |
| `vibration_mm_s` | Variable simulated input | 4.3–9.8 mm/s |
| `limit_mm_s` | Rule parameter | 7.1 mm/s in every row |
| `temperature_c` | Fixed simulated context | 76 °C throughout; **no separate threshold** |
| `pressure_bar` | Fixed simulated context | 4.5 bar throughout; **no separate threshold** |
| `priority` | Derived state | 21 HIGH, 22 NORMAL |
| `condition` | Derived explanation | Excessive Vibration / Vibration within configured limit |
| `recommended_action` | Derived instruction | Inspect pump / Continue monitoring |
| `alarm_active` | Derived Boolean | TRUE when HIGH, FALSE when NORMAL |

## Validation performed

- 43 records; every record has all ten fields populated.
- 43 unique, parseable timestamps; records are chronologically ordered.
- No mismatches for the `vibration_mm_s > limit_mm_s` condition versus `priority`.
- No mismatches for `priority` versus `alarm_active`.
- No mismatches for `priority` versus `condition` and `recommended_action`.
- `temperature_c` and `pressure_bar` each have **one** distinct value across all records.

## Interpretation limits

- **This is a multi-parameter logger but a single-parameter alarm evaluator.** Merely logging pressure/temperature does not prove temperature- or pressure-based fault detection.
- These are simulated values; no physical pump, sensor, PLC, fieldbus or SCADA interface has been validated.
- The log combines manual and scheduled tests with uneven intervals. Do not compute operational uptime, physical fault frequency, MTBF, downtime, or reliability from these samples.
- HIGH rows count observations, not distinct emailed HIGH transitions. A state/event log would be needed for an independently verifiable notification count.
- The dashboard's latest-15 chart is a view of the historical CSV, not a sensor ingestion service.
- The 30 November JSON snapshot used a fixed vibration test value; the sanitized public demo reintroduces the earlier random simulator. Its behavior must be retested after import.

## Future link to ceramic membrane monitoring

The architecture can be extended to real sensor data acquired through PLCs or supported gateways, for example vibration, temperature, pressure, permeate flow, turbidity, or operating-cycle data. Such extension requires a properly specified acquisition interface, time synchronization, sensor-quality checks, process-specific rules, and validation; none is demonstrated by this CSV.
