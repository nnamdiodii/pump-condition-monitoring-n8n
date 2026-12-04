# Automated Pump Condition Monitoring & Alarm Management

**n8n · Google Sheets · Gmail · JavaScript expressions · Data Tables**  
**Project type:** industrial-automation-inspired, simulated, rule-based monitoring workflow.

> A practical automation portfolio project that simulates pump readings, logs conditions, remembers the previous alarm state, and sends notifications only when the operating state changes. It is **not** a physical monitoring, protective shutdown, AI inference, or predictive-maintenance deployment.

![Pump monitoring workflow](screenshots/workflow.png)

## Problem and objective

Repeatedly checking operating readings, manually logging them, and emailing every threshold exceedance are time-consuming. The workflow demonstrates an automated monitoring pipeline with a distinction between **measurements**, **alarm states**, and **alarm transitions**. It models Pump P-101 using a training-only vibration threshold of **7.1 mm/s**. The threshold is illustrative, not an engineering specification for a real machine.

## What the workflow does

1. Starts manually for controlled tests or via a scheduled trigger (five-minute demo configuration).
2. Generates one simulated pump record, including vibration, temperature, pressure, and equipment identity.
3. Checks whether `vibration_mm_s > limit_mm_s` (HIGH if true, NORMAL otherwise).
4. Logs the reading and classification to a Google Sheets worksheet.
5. Reads the previous state from an n8n Data Table.
6. Updates the stored state and sends a **HIGH alert** only on `NORMAL → HIGH`, or a **recovery notification** on `HIGH → NORMAL`.
7. Does not send another alarm/recovery email while the classification remains unchanged.
8. Uses a **separate Error Handler workflow** to send a diagnostic email after a failed production execution. A sanitized demonstration template is included here.

```mermaid
flowchart TD
  M([Manual Trigger]) --> E[Simulate pump parameters]
  S([Schedule Trigger]) --> E
  E --> D{Vibration > limit?}
  D -->|TRUE| H[Set HIGH alert fields]
  D -->|FALSE| N[Set NORMAL fields]
  H --> LH[(Append reading to Sheets)] --> RH[(Read previous state)]
  N --> LN[(Append reading to Sheets)] --> RN[(Read previous state)]
  RH --> CH{Previous state NORMAL?}
  RN --> CN{Previous state HIGH?}
  CH -->|YES| UH[Update stored state to HIGH] --> EH[Send HTML HIGH alert]
  CH -->|NO| XH[No repeat notification]
  CN -->|YES| UN[Update stored state to NORMAL] --> EN[Send HTML recovery message]
  CN -->|NO| XN[No repeat notification]
```

## Sample results

These statistics are a sample from the **complete ten-column monitoring log** (`data/pump_monitoring_full_log.csv`). The dashboard-only extract is retained separately as `data/pump_vibration_observations.csv`. 

| Metric | Value |
|:--|--:|
| Simulated vibration readings | **43** |
| HIGH readings | **21 (48.8%)** |
| NORMAL readings | **22 (51.2%)** |
| Maximum vibration | **9.8 mm/s** |
| Minimum vibration | **4.3 mm/s** |
| Configured vibration limit | **7.1 mm/s** |
| Exported observation period | **22–30 November 2026** |
| Complete monitoring records | **43/43 populated across all 10 fields** |
| Rule / alarm-flag inconsistencies | **0 / 0** |
| Temperature in all records | **76 °C (fixed simulation input)** |
| Pressure in all records | **4.5 bar (fixed simulation input)** |

### Complete telemetry and decision record

The full log contains **ten fields per sample**: `timestamp`, `equipment`, `vibration_mm_s`, `limit_mm_s`, `temperature_c`, `pressure_bar`, `priority`, `condition`, `recommended_action`, and `alarm_active`. Only `vibration_mm_s` is assessed against a configured limit; temperature and pressure are included as **fixed contextual simulation inputs**, not independently evaluated or trended sensor channels. The final four fields record the computed classification and action. All 43 records were complete, with 43 unique ISO 8601 timestamps and no mismatches between threshold decisions, priority and alarm flag.

This supports a more accurate scope description: **multi-parameter data logging with single-parameter, rule-based alarm evaluation**. The mixed manual/scheduled tests should not be mistaken for continuous uniformly sampled plant telemetry.

**HIGH readings are not unique alarm events.** Multiple HIGH observations can belong to the same continuously active alarm. The CSV does not contain a per-event notification history, so it cannot establish a count of sent emails.

![Google Sheets dashboard](screenshots/monitoring_dashboard.png)

## Alarm transitions at a glance

| Previous state | Current reading | Current state | Action |
|---|---:|---|---|
| NORMAL | 8.2 mm/s | HIGH | Save HIGH state + send new alert |
| HIGH | 9.1 mm/s | HIGH | Save measurement only |
| HIGH | 5.4 mm/s | NORMAL | Save NORMAL state + send recovery |
| NORMAL | 4.7 mm/s | NORMAL | Save measurement only |

Illustrative transition scenarios, confirmed by manual tests during implementation. They are **not a count of independently verified Gmail deliveries in the CSV**.

| HIGH alarm | Recovery notification |
|:--:|:--:|
| ![HIGH email](screenshots/high_alert_email.png) | ![Recovery email](screenshots/recovery_email.png) |

## Workflow failure detection & operator response

The project also includes a **separate Error Handler** (`Error Trigger → Gmail`). It is linked to the monitoring workflow so that failed *scheduled/production* executions can generate a diagnostic message; error notifications are separate from pump HIGH/recovery alerts.

A controlled failure test used a temporary `Error Handler Verification Test` workflow with `Schedule Trigger → Stop and Error`. The received email identified:

- **Workflow:** `Error Handler Verification Test`
- **Failed node:** `Stop and Error`
- **Error message:** `TEST FAILURE - Pump Monitoring Error Handler Verification`

![Redacted error-handler notification from controlled failure test](screenshots/error_handler_notification.png)

*Captured confirmation of an intentionally generated failure in the original n8n instance. Sender details have been redacted for public sharing.*

**What this proves:** the original Error Handler was invoked and successfully sent a diagnostic email after that scheduled test execution failed. It does **not** demonstrate automatic fault correction or email retry guarantees. The sanitized public workflow exports have not been independently re-run after redaction. See [error-handling configuration and limitations](docs/ERROR_HANDLING.md) and [validation evidence](docs/VALIDATION_REPORT.md).

## Implementation and reproduction

The file [`workflows/pump_monitoring_public_demo.json`](workflows/pump_monitoring_public_demo.json) is a **redacted, corrected demonstration template derived from the main workflow**. It cannot run until you configure your own Google Sheets, Data Table, Gmail credentials, and destination address. Its modifications and current verification limits are disclosed in [`docs/AUDIT_FINDINGS.md`](docs/AUDIT_FINDINGS.md).

The companion [`workflows/pump_monitoring_error_handler_public_demo.json`](workflows/pump_monitoring_error_handler_public_demo.json) is a **redacted copy of the separate two-node Error Trigger → Gmail workflow**. It preserves the original error-report expressions but deliberately removes credentials and the personal email recipient. For setup, failure-test evidence and delivery limitations, see [`docs/ERROR_HANDLING.md`](docs/ERROR_HANDLING.md). This companion file was **statically checked, not imported and executed after redaction**.

For the evidence supplied by the complete logger and the limits of temperature/pressure interpretation, see [`docs/FULL_LOG_ASSESSMENT.md`](docs/FULL_LOG_ASSESSMENT.md). Download the [full ten-column simulated monitoring log](data/pump_monitoring_full_log.csv) or the [three-column chart extract](data/pump_vibration_observations.csv).

Read [`docs/RESTORE_AND_RUN.md`](docs/RESTORE_AND_RUN.md) before importing. See [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md) for all field definitions and [`docs/VALIDATION_REPORT.md`](docs/VALIDATION_REPORT.md) for the evidence and test scope.

## Engineering lessons

- **Data mapping:** Expressions such as `{{ $('HIGH ALERT').first().json.equipment }}` retrieve values from a named upstream node.
- **Decision logic:** IF-node TRUE/FALSE is a *comparison result*, whereas HIGH/NORMAL is the *machine state*.
- **State persistence:** Google Sheets keeps historical readings; the Data Table stores the latest operating state.
- **Traceability:** Every execution can produce a log entry, even if the state remains unchanged.
- **Alarm fatigue:** Notifying on transitions instead of every HIGH reading reduces repeated email alerts.
- **Reliability:** A secondary Error Trigger workflow can report production execution failures, although message-delivery reliability still has limitations.

## Connection to my current project on ceramic membrane predictive maintenance

The reusable pattern is **sensor data acquisition → validated timestamps → condition classification → reliable logging → events/notifications → analysis**. In my ongoing research project on **Predictive Maintenance for Ceramic Membrane Systems**, physical sensor/PLC signals (for example conductivity, pH, temperature, turbidity, pressure, permeate flow, backwash cycles etc) would replace the simulator. Fouling-trend estimation and eventual predictive models would require proper sensor integration, process-context features, longitudinal validation, and additional reliability controls. Those functions are **future work** and are not implemented here.

## Known limitations

- All values are simulated; temperature **76 °C** and pressure **4.5 bar** remain fixed throughout the complete log and are not used in the alarm classification.
- The 7.1 mm/s threshold is a demonstration rule; no real machine alarm limit has been validated.
- Independent random samples in the public demo do not represent physical degradation or persistent equipment faults.
- Google Sheets runs before state management: Sheets failure can prevent further alarm processing.
- State is updated before Gmail: if Gmail fails, a notification can be lost without a built-in retry/acknowledgment mechanism.
- No concurrency locking, missing-table-row recovery, sensor-health validation, or PLC fail-safe integration.
- The main-workflow data predates the later Error Handler setup and does not encode the external `Error workflow` linkage; reselect the error workflow manually after import. A separate sanitized error-handler JSON is included.

**Project status:** core workflow verified through guided tests; public demo template prepared from simulated data and statically checked, **not imported and retested on a separate n8n instance**.
