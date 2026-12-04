# System Architecture and Data Flow

```mermaid
flowchart LR
 subgraph INPUT[Input layer]
   ST[5-minute Schedule Trigger]
   MT[Manual Trigger]
   P[Simulated readings: vibration, temperature, pressure]
   ST --> P
   MT --> P
 end
 subgraph LOGIC[Classification]
   IF{{vibration > 7.1 mm/s?}}
   H[HIGH]
   N[NORMAL]
   P --> IF
   IF -->|true| H
   IF -->|false| N
 end
 subgraph PERSIST[Persistence]
   SH[(Google Sheets: all measurements)]
   DB[(n8n Data Table: last_state)]
 end
 subgraph NOTIFY[Transition-based notifications]
   HA[New HIGH email]
   RE[Recovery email]
 end
 H --> SH
 N --> SH
 H --> DB
 N --> DB
 DB -.NORMAL to HIGH.-> HA
 DB -.HIGH to NORMAL.-> RE
```

## Logged data versus alarm logic

Each processed record carries `timestamp`, `equipment`, simulated `vibration_mm_s`, `limit_mm_s`, `temperature_c` (76 °C), `pressure_bar` (4.5 bar), plus derived `priority`, `condition`, `recommended_action`, and `alarm_active`. **Only vibration is compared to the alarm threshold.** Temperature and pressure supply context for emails and log rows; they are not independent condition-monitoring decisions or evidence of sensor acquisition. Historical data is stored in Google Sheets, while the separate n8n Data Table stores only the latest alarm state.

## Clarification: TRUE, FALSE, HIGH, and NORMAL

The first IF node asks whether **vibration > 7.1**. TRUE routes to HIGH; FALSE routes to NORMAL. On the HIGH branch, the *second* IF asks whether the **stored previous state was NORMAL**. A TRUE answer there means a new HIGH transition. On the NORMAL branch, a TRUE answer to **Was Previously HIGH?** means the pump just recovered. TRUE/FALSE are answers to different questions and are not equivalent to HIGH/NORMAL labels.

## Design tradeoffs

The current graph logs readings before accessing the alarm-state Data Table. This preserves the measurement record when a valid reading is processed, but makes alert delivery dependent on Google Sheets availability. On each state transition the Data Table update precedes Gmail, leaving a failure window if the email send fails. Production systems should consider durable event queues, transaction or outbox patterns, notification retries, and alarm acknowledgment.

## Separate workflow error-notification path

The production error handler is a **separate n8n workflow**, not a node attached to the pump condition branches. The main workflow must select it under **Settings → Error workflow**.

```mermaid
flowchart LR
  MAIN[Main pump monitoring workflow] -->|Failed automatic execution| ER[Error Trigger in separate workflow]
  ER --> GMAIL[Send diagnostic Gmail email]
  GMAIL --> OP[Operator reviews failed execution]
```

A controlled failed execution in a *test* workflow was observed to send a diagnostic email. The sanitized public import has not been executed.
