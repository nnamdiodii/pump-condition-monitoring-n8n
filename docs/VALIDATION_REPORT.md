# Validation Report (Training Project)

## Method

Static audit of the supplied 30 November **main** workflow JSON, separately exported Error Handler JSON and the original dashboard CSV, the complete ten-column monitoring CSV, and the state-table export, combined with the user's previously shared screenshots from manual and scheduled tests. No live n8n instance was connected for independent execution in this review; the public template has **not** been imported/retested after redaction.

## Test evidence matrix

| Case | Expected outcome | Evidence in conversation | Assessment |
|---|---|---|---|
| Vibration > 7.1 | HIGH branch executes | IF TRUE and HIGH email screenshots, 8.2 / 9.8 mm/s | Observed |
| Vibration ≤ 7.1 | NORMAL branch executes | IF FALSE, 4.5 / 5.4 mm/s | Observed |
| Every processed reading logged | New Google Sheets row | Screenshots of A–J log; Dashboard CSV timestamps/vibration | Observed in tests |
| Scheduled polling | ~5-minute starts | Executions at 07:20:57, 07:25:57, 07:30:57 (25 Nov) | Observed in screenshots; export snapshot needs correction |
| NORMAL→HIGH | Update state and HIGH email | 8.2 mm/s and formatted HIGH alert | Observed |
| HIGH→HIGH | Suppress repeated email | 9.1 mm/s, IF FALSE, no new email reported | Observed in controlled test |
| HIGH→NORMAL | Update state and send recovery | 5.4 / 6.7 mm/s and recovery email | Observed |
| NORMAL→NORMAL | Suppress repeat recovery | 4.7 mm/s, IF FALSE | Observed |
| Error execution | Send error handler email | Stop and Error test, expected failure text received (1 Dec) | Observed in test workflow; matching 2-node export supplied separately |
| Imported public demos (main + handler) | Recreate functionality on separate n8n | Not tested after redaction | Pending |
| Failed Gmail delivery during state change | Alarm retry/recovery | No durable retry mechanism in exported graph | Not covered |

## CSV analysis

Full-source dataset: [`data/pump_monitoring_full_log.csv`](../data/pump_monitoring_full_log.csv). Chart-only extract: [`data/pump_vibration_observations.csv`](../data/pump_vibration_observations.csv).

- Complete log: **43 rows × 10 columns = 430 populated field values**; no missing values in the required ten fields.
- Chart-only dataset: **43 rows × 3 columns** (timestamp, vibration, vibration limit).
- Timestamp integrity: **43 distinct, parseable ISO 8601 timestamps**, in chronological order.
- Rule consistency: **0 mismatches** between `vibration > 7.1` and HIGH/NORMAL priority; **0 mismatches** between priority and `alarm_active`.
- Number of exported data points: **43**.
- Vibration limit: **7.1 mm/s**, constant in the exported dashboard data.
- HIGH points: **21** (**48.8%**); NORMAL points: **22** (**51.2%**).
- Range: **4.3 to 9.8 mm/s**.
- Temperature: **76 °C for all 43 rows**, a fixed contextual simulated parameter, not evaluated for alarms.
- Pressure: **4.5 bar for all 43 rows**, a fixed contextual simulated parameter, not evaluated for alarms.
- Equipment ID: **Pump P-101** in all rows.
- State snapshot: Pump P-101 was **NORMAL** at `2026-11-30T09:56:02.421+01:00`.

The complete ten-field dataset contains both manually generated tests and some scheduled runs. **Do not infer sample duration, independent event counts, or physical equipment reliability metrics from these mixed records.**

## Acceptance criteria for a future production extension

Real sensor acquisition requires engineering specifications, instrumentation validation, clock synchronization, sensor-failure detection, explicit fault/recovery hysteresis, durable alarm delivery and audit trail, concurrent execution protection, controlled deployment and security review. This prototype satisfies none of these industrial validation obligations by itself.

### Separate Error Handler snapshot

The later exported handler consists of `Error Trigger → Gmail`, and the recipient/credential metadata are removed from the public copy. The emailed details of the controlled failure were independently shown in the 1 December screenshots. The main export did not include `errorWorkflow` linkage; the reviewer of a restored instance must reselect it manually.
