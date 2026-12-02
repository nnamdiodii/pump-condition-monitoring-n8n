# Technical Audit Findings — 02 December 2026

## Sources actually inspected

- Uploaded `Pump Condition Monitoring — V2 Scheduled_30.11.26.json`: 16 nodes and their saved connections/parameters (snapshot dated 30 November).
- Uploaded `Pump Monitoring - Error Handler.json` (separate export received 2 December): 2 nodes, Error Trigger connected to Gmail; the original marks `active=true`, uses `emailType=text`, and contains account-specific recipient/credential details. Screenshots from 1 December separately show the actual intentionally failed execution triggered a diagnostic email.
- Uploaded `Pump_Condition_Monitoring_Log - Dashboard.csv`: 43 timestamp/vibration/limit readings. **This is the Dashboard worksheet export**, not the complete multi-column `Sheet1` log.
- Uploaded `Pump_Alarm_State.csv`: 1 data record, equipment Pump P-101, `last_state=NORMAL`, `last_change_at=2026-11-30T09:56:02.421+01:00`.
- Screenshots shared in this conversation: successful branch tests, dashboard, HIGH and recovery emails, and Error Handler verification.

## Findings and disposition

| Finding | Evidence from 30 Nov JSON | What the public demo template does | Verification still needed |
|---|---|---|---|
| Fixed simulator input | `Edit Fields` has `vibration_mm_s` value `=6.7` | Uses the previously tested `Math.random()` range 4.0–10.0, rounded to one decimal | Run imported demo; confirm changing outputs and Numeric type |
| Schedule interval not explicit | Schedule Trigger is `{"field":"minutes"}` without `minutesInterval` | Sets `minutesInterval: 5` | Reopen node and confirm 5 minutes before publishing |
| NORMAL timestamp contains trailing space | `Append row in sheet1` mapped `timestamp` from `$json['timestamp ']` | Uses `$json.timestamp` | Execute NORMAL path; verify nonempty column A |
| Update filters lack explicit column key | Both Update nodes export `filters.conditions` with `keyValue` but not `keyName` | Makes key `id` and `condition=eq` explicit | Re-select `id` in both Update nodes and verify one-row updates; original may have relied on node defaults |
| Cloud-specific references | Original spreadsheet ID, internal table ID, project URLs, credential references, email address, instance metadata | Removes/replaces them with configuration placeholders | Reconnect credentials and the actual document/table before use |
| Data Table state is external | Workflow JSON references table, does not contain its row | Includes an independent CSV snapshot | Create/import table and row first |
| Separate Error Handler absent from 30 Nov main JSON | Main JSON settings lack an `errorWorkflow` field and no Error Trigger node is present | Includes the **separately exported 2-node handler** as a redacted second JSON, without claiming it was embedded in the main workflow | Import the handler, reconnect Gmail, and select it under main workflow settings |
| Runtime success not portable by JSON alone | Workflow `active=false`; references belong to original n8n instance | Leaves demo unpublished/inactive | Complete controlled manual tests before publish |

## Confirmed sample data checks

- 43 measurements: 21 HIGH, 22 NORMAL (`21+22=43`).
- Threshold classification used in the audit: **HIGH if value > 7.1**; equality 7.1 is NORMAL.
- Minimum observed vibration: 4.3 mm/s; maximum: 9.8 mm/s; arithmetic mean: 7.01 mm/s.
- First observation: `2026-11-22T22:07:29.401+01:00`. Last: `2026-11-30T10:11:59.186+01:00`.
- The dashboard CSV lacks the raw log's pressure, temperature, condition, recommended action and `alarm_active` columns. Their complete 43-row histories **cannot be audited using these three uploads**.
- Counts of distinct alarm transitions, emails delivered, or failure rates are **not independently recoverable** from this dashboard CSV.

## Security and privacy review

The original **main and Error Handler** JSON files contain private destination email addresses, credential metadata and instance-specific identifiers. The main export also has document/table IDs and project URLs. Do **not** publish that raw file. Both repository demonstration JSON files remove these identifiers and use nonfunctional placeholder recipients. The included screenshots contain no displayed email address or internal instance URL.

No plain-text OAuth access tokens were observed in the uploaded JSON. That does not make the entire original export suitable for public release.

## Residual production risks

- Gmail failure after Data Table transition can leave an unsent alarm whose state is already marked HIGH.
- A Google Sheets failure stops this branch before state evaluation.
- The lookup assumes an existing state row; a missing row can suppress downstream nodes.
- Multiple concurrent executions could read the same old state before either writes a change, generating duplicate alerts.
- This project does not diagnose physical faults, implement PLC trip logic, or use predictive AI.

## Additional audit: separately exported Error Handler

- Two nodes: `Error Trigger → Send a message` (Gmail).
- The error message references `workflow.name`, `execution.lastNodeExecuted`, `execution.error.message` (with trigger-level fallback), and `execution.url`.
- Original export declares `active=true` but public template is deliberately **inactive** and uncredentialed.
- One controlled failure was previously observed from the separate `Error Handler Verification Test` workflow, which showed `Stop and Error` and the deliberate test-failure message. The sanitized handler has not been rerun.
- The Gmail notification transport can fail independently, so email is not a guaranteed incident-delivery channel.
- No plain-text OAuth token was present in either inspected JSON.
