# Validation Report (Training Project)

## Method

Static audit of the supplied 30 November **main** workflow JSON, separately exported Error Handler JSON and two CSV exports, combined with the user's previously shared screenshots from manual and scheduled tests. No live n8n instance was connected for independent execution in this review; the public template has **not** been imported/retested after redaction.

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

- Number of exported data points: **43**.
- Vibration limit: **7.1 mm/s**, constant in the exported dashboard data.
- HIGH points: **21** (**48.8%**); NORMAL points: **22** (**51.2%**).
- Range: **4.3 to 9.8 mm/s**.
- State snapshot: Pump P-101 was **NORMAL** at `2026-11-30T09:56:02.421+01:00`.

The dataset includes manually generated tests and some scheduled runs. **Do not infer sample duration, independent event counts, or physical equipment reliability metrics from these mixed records.**

## Acceptance criteria for a future production extension

Real sensor acquisition requires engineering specifications, instrumentation validation, clock synchronization, sensor-failure detection, explicit fault/recovery hysteresis, durable alarm delivery and audit trail, concurrent execution protection, controlled deployment and security review. This prototype satisfies none of these industrial validation obligations by itself.

### Separate Error Handler snapshot

The later exported handler consists of `Error Trigger → Gmail`, and the recipient/credential metadata are removed from the public copy. The emailed details of the controlled failure were independently shown in the 1 December screenshots. The main export did not include `errorWorkflow` linkage; the reviewer of a restored instance must reselect it manually.
