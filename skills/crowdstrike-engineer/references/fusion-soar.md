# Falcon Fusion SOAR Reference

Falcon Fusion is CrowdStrike's built-in SOAR platform. Workflows are triggered by
Falcon events (detections, alerts, incidents, NG-SIEM correlations) and automate
enrichment, notification, ticketing, and response actions.

Workflows are configured in the Falcon console under:
Fusion SOAR > Workflows

---

## Workflow Structure

Every Fusion workflow has three components:

```
Trigger    →    Conditions    →    Actions
```

- **Trigger** — The event that starts the workflow
- **Conditions** — Optional filters that must be true for the workflow to proceed
- **Actions** — What the workflow does (can be sequential or branching)

---

## Trigger Types

| Trigger Type               | Fires When                                               |
|----------------------------|----------------------------------------------------------|
| Detection Created          | New Falcon detection generated                           |
| Detection Status Changed   | Detection status updated (e.g. In Progress → Closed)     |
| Incident Created           | New incident created                                     |
| Incident Status Changed    | Incident status updated                                  |
| NG-SIEM Alert Created      | NG-SIEM correlation rule fires                           |
| Identity Alert Created     | Falcon Identity Protection alert                         |
| Scheduled                  | Time-based trigger (cron schedule)                       |
| On Demand                  | Manually triggered by analyst                            |

---

## Condition Filters

Conditions narrow which events the workflow acts on. Applied after the trigger fires.

| Condition Field            | Example                                                  |
|----------------------------|----------------------------------------------------------|
| Detection Severity         | Severity >= High                                         |
| Detection Tactic           | Tactic = "Execution"                                     |
| Detection Technique        | Technique contains "T1059"                               |
| Hostname                   | Hostname matches regex pattern                           |
| Username                   | Username is in watchlist / contains domain               |
| Rule Name                  | Rule name = "Suspicious Encoded PowerShell"              |
| Platform                   | Platform = Windows                                       |
| Assigned To                | Assigned to is empty (unassigned alerts)                 |

---

## Action Library

### Enrichment Actions

| Action                          | Description                                              |
|---------------------------------|----------------------------------------------------------|
| Get Device Details              | Pull full device info from Falcon for the affected host  |
| Get User Details                | Enrich username from Falcon Identity or AD               |
| CrowdScore Lookup               | Pull current CrowdScore for the affected host            |
| Threat Intelligence Lookup      | Check hash / IP / domain against CrowdStrike Intel       |
| VirusTotal Lookup               | Optional — requires VT integration                       |
| Sandbox Detonation              | Submit file hash to Falcon Sandbox                       |

### Notification Actions

| Action                          | Description                                              |
|---------------------------------|----------------------------------------------------------|
| Send Email                      | Email to specified recipients with event details         |
| Slack Message                   | Post to Slack channel                                    |
| Microsoft Teams Message         | Post to Teams channel                                    |
| PagerDuty Alert                 | Trigger PagerDuty incident                               |
| Generic Webhook                 | POST JSON payload to any webhook endpoint                |

### Ticketing Actions

| Action                          | Description                                              |
|---------------------------------|----------------------------------------------------------|
| Create ServiceNow Incident      | Open SNOW ticket with event details                      |
| Update ServiceNow Incident      | Update existing SNOW ticket                              |
| Create Jira Issue               | Open Jira issue                                          |
| Create Splunk ITSI Event        | Push to Splunk ITSI if integrated                        |

### Response Actions

| Action                          | Description                                              |
|---------------------------------|----------------------------------------------------------|
| Contain Host                    | Network-contain the affected device                      |
| Lift Containment                | Remove network containment                               |
| Run RTR Script                  | Execute a Real Time Response script on the host          |
| Run RTR Command                 | Run a single RTR command on the host                     |
| Assign Detection                | Assign detection to a specific analyst or queue          |
| Update Detection Status         | Change detection status (In Progress, True Positive, etc.)|
| Add Detection Comment           | Append a comment to a detection                          |
| Add to IOC List                 | Add a hash, IP, or domain to the Falcon IOC list         |

### Logic Actions

| Action                          | Description                                              |
|---------------------------------|----------------------------------------------------------|
| Condition Branch                | If/else branching based on enrichment results            |
| Loop                            | Iterate over multi-value fields                          |
| Wait / Delay                    | Pause before next action                                 |
| Set Variable                    | Store a value for use in later steps                     |
| Transform Variable              | Manipulate string/JSON values                            |

---

## Common Workflow Patterns

### Pattern 1 — High-Severity Detection Triage

```
Trigger:     Detection Created
Condition:   Severity >= High

Actions:
  1. Get Device Details        → store device risk, policy, last seen
  2. Get User Details          → store user risk score, recent activity
  3. Threat Intel Lookup       → check process hash against CrowdStrike Intel
  4. Condition Branch:
       IF Intel match found:
         → Update Detection Status: True Positive
         → Contain Host
         → Create ServiceNow Incident (P1)
         → Send Email: SOC Lead + IR team
       ELSE:
         → Assign Detection: Tier 1 queue
         → Add Detection Comment: enrichment summary
```

### Pattern 2 — NG-SIEM Alert to Ticket

```
Trigger:     NG-SIEM Alert Created
Condition:   Rule Name = "Suspicious Encoded PowerShell Execution"

Actions:
  1. Get Device Details        → pull hostname, OS, sensor version
  2. Run RTR Command           → retrieve process tree for the detected PID
  3. Create ServiceNow Incident:
       Priority: P2
       Title:    "Encoded PowerShell — {{hostname}}"
       Description: enrichment output + process tree
  4. Assign Detection:         Tier 2 SOC
  5. Post Teams Message:       alert summary to SOC channel
```

### Pattern 3 — Scheduled Hunt Notification

```
Trigger:     Scheduled (Monday 08:00 UTC)

Actions:
  1. (NG-SIEM saved search runs separately — this workflow notifies)
  2. Send Email:
       To:      SOC team
       Subject: Weekly Hunt Reminder — Encoded PowerShell
       Body:    Link to NG-SIEM saved search + hunt brief reference
```

### Pattern 4 — Auto-Containment on Critical IOC Match

```
Trigger:     Detection Created
Condition:   Severity = Critical AND Tactic = "Credential Access"

Actions:
  1. Threat Intel Lookup       → check hash
  2. Condition Branch:
       IF confidence >= High:
         → Contain Host
         → Create ServiceNow Incident (P1)
         → Send Email: IR lead
         → Add Detection Comment: "Auto-contained — pending IR review"
       ELSE:
         → Assign Detection: Tier 2
         → Add Detection Comment: "Auto-triage — requires analyst review"
```

---

## Variable Reference

Fusion workflows expose event fields as variables in `{{ }}` syntax:

| Variable                     | Value                                              |
|------------------------------|----------------------------------------------------|
| `{{hostname}}`               | Affected device hostname                           |
| `{{detection_id}}`           | Falcon detection ID                                |
| `{{severity}}`               | Detection severity                                 |
| `{{tactic}}`                 | MITRE tactic                                       |
| `{{technique}}`              | MITRE technique                                    |
| `{{username}}`               | Affected user                                      |
| `{{filename}}`               | Process filename                                   |
| `{{command_line}}`           | Process command line                               |
| `{{sha256}}`                 | Process SHA-256 hash                               |
| `{{detection_url}}`          | Link to detection in Falcon console                |
| `{{rule_name}}`              | NG-SIEM rule name (for NG-SIEM triggers)           |

Custom variables set with the Set Variable action are referenced the same way.

---

## Deployment Checklist

- [ ] Trigger type and filter conditions documented
- [ ] Workflow tested in dry-run / low-severity mode first
- [ ] All response actions (contain, RTR) validated before enabling
- [ ] Error handling configured (what happens if an action fails)
- [ ] Notification recipients confirmed
- [ ] Ticket integration tested (SNOW/Jira field mapping validated)
- [ ] Workflow enabled status confirmed
- [ ] Source detection or rule ID referenced in workflow description
- [ ] Review date noted
