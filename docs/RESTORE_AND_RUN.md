# Reproduce the Public Demo in n8n

**Safety:** This public JSON is a **configuration-required demonstration template**. It is not a one-click working deployment and has not been runtime-tested after redaction. Always test unpublished first.

1. **Create Google Sheets document** named `Pump_Condition_Monitoring_Log`, with a `Sheet1` tab and headers in A1:J1:

   `timestamp,equipment,vibration_mm_s,limit_mm_s,temperature_c,pressure_bar,priority,condition,recommended_action,alarm_active`

   These names must be spelled identically. Do not copy the comma-delimited text into one cell; paste as columns.

2. **Create n8n Data Table** `Pump_Alarm_State` with columns `equipment` (string), `last_state` (string), `last_change_at` (string). Add one row with `equipment=Pump P-101`, `last_state=NORMAL`, and blank `last_change_at`. The CSV snapshot in `data/` shows its final recorded state, not a required initial state.

3. **Import** `workflows/pump_monitoring_public_demo.json` through n8n's workflow import-from-file menu. It contains placeholders, deliberately not functional external references.

4. **Reconnect external resources** in both Google Sheets nodes (select document and `Sheet1`), all four Data Table Get/Update nodes (select your new `Pump_Alarm_State`), and both Gmail nodes (your own Gmail credentials and a **safe test recipient**, replacing `YOUR_EMAIL@example.com`).

5. **Check both Update nodes**: Condition column `id`, operator `Equals`, value `{{ $json.id }}`. Update only `last_state` and `last_change_at`. Do not accidentally set `equipment` to empty.

6. **Check simulation fields**: `vibration_mm_s` should be of type Number and use the random expression; `limit_mm_s` remains 7.1, `temperature_c` 76, and `pressure_bar` 4.5 (illustrative). **Check Schedule Trigger interval** is five minutes.

7. **Temporarily substitute fixed vibration values** for predictable test steps: start with stored NORMAL, then set 8.2, 9.1, 5.4, 4.7 mm/s in sequence. Check paths, stored state and emails. Return to the random expression only after those tests pass. Do not separately execute email nodes to test duplicate suppression.

8. **Run manually while unpublished**. Confirm that each step appends one log row and that NORMAL timestamps use the exact `timestamp` field without a trailing space.

9. **For error handling:** Import the included **second file** `workflows/pump_monitoring_error_handler_public_demo.json`. Open its Gmail node, reconnect your own Gmail credential, and replace `YOUR_EMAIL@example.com` with your own safe test address. Save and publish this separate Error Handler. In the **main workflow** settings, select it under **Error workflow** (the exported main workflow does not retain this cross-workflow linkage). Use a separate *published* verification workflow with **Schedule Trigger → Stop And Error** to test a real automatic failure; unpublish the verification workflow afterward. See [`ERROR_HANDLING.md`](ERROR_HANDLING.md).

10. **Publish only after checks pass**. Disable/unpublish the schedule when not demonstrating, to avoid consuming quotas or spamming test email.

### Portability notes

Neither workflow JSON backs up connected Google Sheets files, n8n credentials, or internal Data Table rows. The Error Handler requires reconnection and re-selection in main workflow settings. Nor does it guarantee that credentials, resource IDs, and error workflows transfer correctly. See n8n's official export/import documentation: https://docs.n8n.io/build/manage-workflows/export-and-import/
