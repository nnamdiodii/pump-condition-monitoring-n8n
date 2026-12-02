# Error Handler — Configuration, Verification and Limits

## What was implemented

The separate workflow `Pump Monitoring - Error Handler` contains two nodes: an **Error Trigger** and a **Gmail Send** action. It receives failure details when a linked workflow has a failed *automatic/production* execution and attempts to send an email with workflow name, last executed node, diagnostic message and execution link. It is distinct from pump HIGH/recovery emails.

The separately uploaded original JSON reports `active=true`; the included redacted template is intentionally inactive and does not include personal Gmail credentials or a destination email.

```mermaid
flowchart LR
  F[Failed scheduled execution] --> E[Error Trigger]
  E --> M[Format diagnostic details]
  M --> G[Gmail notification]
```

## Evidence and scope

On **1 December 2026**, a temporary workflow `Error Handler Verification Test` with `Schedule Trigger → Stop and Error` deliberately failed. The received notification named the test workflow, identified **Stop and Error**, and included the deliberately entered error message. This demonstrates error-handler invocation in that original n8n instance. It **does not** prove the public redacted import has been executed or that failures in the main pump workflow were individually simulated.

## Restore and test

1. Import `workflows/pump_monitoring_error_handler_public_demo.json` into n8n.
2. Reconnect Gmail credentials in `Send a message`, replace `YOUR_EMAIL@example.com` with a safe recipient, save and publish the Error Handler.
3. In the *main* Pump Condition Monitoring workflow, set **Settings → Error workflow** to the imported Error Handler and save. This linkage is not preserved inside the 30 November main workflow export.
4. Create a temporary separate workflow: `Schedule Trigger → Stop And Error`, with a clear message like `TEST FAILURE - Error Handler Verification`. Assign the same Error Handler in its settings and publish only for one scheduled run.
5. Confirm an error email arrives and that the failed execution appears in n8n's Executions tab. **Unpublish the temporary test workflow** immediately afterward.

## Limitations

- Error Trigger may not run for normal manually executed workflows; test by causing a **scheduled production** failure.
- Gmail itself is an external dependency, so Gmail outage/permission failures can prevent error notification.
- Workflow errors do not automatically provide email retries, acknowledgments, or a persistent incident queue.
- In the pump alarm branches, the Data Table is updated *before* Gmail is called; an alert delivery failure after that update can suppress repeated alert attempts until another state change.
- A Google Sheets failure can prevent later state evaluation because logging precedes state management.

This project is a **training simulation**, not an industrial safety alarm or guaranteed notification service.
