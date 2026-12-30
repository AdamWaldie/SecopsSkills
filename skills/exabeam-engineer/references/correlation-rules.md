# Exabeam Correlation Rules Reference

Full rule structure, field specifications, and deployment guidance for correlation rules
across both New-Scale SIEM and legacy Advanced Analytics.

---

## New-Scale SIEM — Correlation Rule (Full YAML Spec)

```yaml
# -------------------------------------------------------
# Exabeam New-Scale Correlation Rule
# -------------------------------------------------------
name: <Rule name — descriptive, technique-specific>
id: <UUID — generate unique per rule>
version: 1
enabled: true

description: |
  <Plain-language description of what the rule detects and why the behaviour is
  suspicious. Include MITRE technique reference inline.>

# Severity: critical / high / medium / low / informational
severity: high

# Risk score: 0–100. Feeds into Exabeam UBA risk timeline if UBA is enabled.
risk_score: 80

# MITRE ATT&CK mappings
mitre:
  - T1059.001   # technique IDs only — tactic inferred by platform
  - T1027.010

# Tags for filtering and grouping in the rule library
tags:
  - execution
  - defense-evasion
  - endpoint

# Data sources this rule relies on — informational, not enforced
data_sources:
  - process-creation
  - powershell-execution

# -------------------------------------------------------
# Detection Query
# -------------------------------------------------------
query: |
  activity_type="process-creation"
  | where process_name="powershell.exe"
  | where process_args matches "(-enc\s|-encodedcommand\s|FromBase64String)"
  | stats count by src_host, src_user, process_args
  | where count >= 1

# -------------------------------------------------------
# Aggregation and Threshold
# -------------------------------------------------------
aggregation:
  group_by:
    - src_host
    - src_user
  time_window: 15m       # evaluation window
  threshold: 1           # minimum matches to trigger

# -------------------------------------------------------
# Suppression
# -------------------------------------------------------
suppression:
  enabled: true
  fields:
    - src_host
    - src_user
  window: 1h             # suppress duplicate alerts for same entity within window

# -------------------------------------------------------
# Response Actions
# -------------------------------------------------------
response:
  - create_notable_event:
      title: "Encoded PowerShell Detected on {{src_host}}"
      description: "PowerShell executed with encoded arguments by {{src_user}}"
      severity: high
  - add_to_watchlist:
      list: high_risk_users
      entity_field: src_user
      duration: 24h
  # Optional — only if SOAR integration is configured:
  # - trigger_soar_playbook:
  #     playbook: encoded-powershell-triage

# -------------------------------------------------------
# Alert Routing
# -------------------------------------------------------
routing:
  queue: soc-tier1        # analyst queue to assign alerts to
  priority: high

# -------------------------------------------------------
# False Positive Notes (inline documentation)
# -------------------------------------------------------
false_positive_notes: |
  - SCCM / Intune management tasks commonly use encoded PS. Exclude by parent process
    (CcmExec.exe, NativeHostProcess.exe) or by host watchlist (known management hosts).
  - Monitoring agents (SolarWinds, Datadog) may use encoded PS for health checks.
    Exclude by process path under known vendor Program Files directories.
  - Developer machines running build pipelines — exclude by host tag or watchlist.

# -------------------------------------------------------
# Tuning Guidance
# -------------------------------------------------------
tuning_notes: |
  Start with threshold=1 to establish baseline FP rate.
  After 30 days, review and apply exclusions for confirmed benign sources above.
  Consider adding parent_process_name exclusions once FP sources are confirmed.
  In large environments with significant IT automation, consider restricting to
  hosts not in a known-management-hosts watchlist before tuning further.

# -------------------------------------------------------
# Review Metadata
# -------------------------------------------------------
metadata:
  author: <analyst name>
  created: <YYYY-MM-DD>
  last_reviewed: <YYYY-MM-DD>
  review_date: <YYYY-MM-DD>   # recommended 30 days post-deployment for new rules
  source_hunt_id: <HNT-YYYY-NNN or N/A>
  source_detection_id: <DET-YYYY-NNN or N/A>
```

---

## Legacy Advanced Analytics — Correlation Rule Configuration

Legacy rules are built via the Rule Wizard in the Advanced Analytics UI and exported
as XML or JSON depending on platform version. Key configuration points:

### Rule Wizard Fields

```
Rule Name:        <Descriptive name>
Rule Description: <Plain-language description>
Rule Type:        Event Trigger / Sequence / Anomaly
Severity:         Critical / High / Medium / Low

Trigger Conditions:
  Condition 1:    activity_type equals "process-creation"
  Condition 2:    dest_process matches regex ".*powershell.*"
  Condition 3:    event_data.CommandLine matches regex "(-enc|-encodedcommand|FromBase64String)"
  Operator:       AND

Aggregation:
  Group By:       src_host, src_user
  Time Window:    15 minutes
  Threshold:      >= 1 event

Actions:
  Create Notable Event: Yes
  Notable Event Title:  Encoded PowerShell — {src_host}
  Severity:             High
  Assign Queue:         SOC Tier 1

Suppression:
  Suppress on:    src_host + src_user
  Window:         1 hour

MITRE ATT&CK:
  Technique:      T1059.001
  Add to Threat:  Yes
```

### Legacy Export Format (JSON summary)

```json
{
  "ruleName": "Suspicious Encoded PowerShell Execution",
  "ruleType": "event",
  "severity": "HIGH",
  "conditions": [
    { "field": "activity_type",            "operator": "equals",   "value": "process-creation" },
    { "field": "dest_process",             "operator": "contains", "value": "powershell" },
    { "field": "event_data.CommandLine",   "operator": "matches",  "value": "(-enc|-encodedcommand|FromBase64String)" }
  ],
  "aggregation": {
    "groupBy": ["src_host", "src_user"],
    "timeWindowMinutes": 15,
    "threshold": 1
  },
  "response": {
    "createNotableEvent": true,
    "notableTitle": "Encoded PowerShell on {src_host}",
    "severity": "HIGH",
    "queue": "soc-tier1"
  },
  "suppression": {
    "fields": ["src_host", "src_user"],
    "windowMinutes": 60
  },
  "mitre": ["T1059.001"],
  "enabled": true
}
```

---

## Sequence Rule (New-Scale)

Used when a single event is insufficient and an ordered chain of activity is required
for high-fidelity detection.

```yaml
name: Office Application Spawning Network-Connected PowerShell
severity: high
risk_score: 90
mitre:
  - T1059.001
  - T1566.001

query_type: sequence

sequence:
  maxspan: 5m
  group_by: src_host

  steps:
    - id: step1
      label: office_process
      query: |
        activity_type="process-creation"
        | where process_name in ("winword.exe","excel.exe","outlook.exe","powerpnt.exe")

    - id: step2
      label: suspicious_child
      query: |
        activity_type="process-creation"
        | where parent_process_name in ("winword.exe","excel.exe","outlook.exe","powerpnt.exe")
        | where process_name in ("powershell.exe","cmd.exe","wscript.exe","mshta.exe")

    - id: step3
      label: network_connection
      query: |
        activity_type="network-connection"
        | where NOT dest_ip matches "^(10\.|172\.(1[6-9]|2[0-9]|3[0-1])\.|192\.168\.)"

  require_order: true

aggregation:
  group_by: [src_host, src_user]
  threshold: 1

response:
  - create_notable_event:
      title: "Macro Execution Chain with Network Activity on {{src_host}}"
      severity: critical
```

---

## Saved Search (New-Scale)

```yaml
name: Weekly Hunt — Encoded PowerShell Low Prevalence
description: Hunt for encoded PowerShell execution with low fleet prevalence
category: threat-hunting

query: |
  activity_type="process-creation"
  | where process_name="powershell.exe"
  | where process_args matches "(-enc\s|-encodedcommand\s|FromBase64String)"
  | stats dc(src_host) as host_count, values(process_args) as args by src_user
  | where host_count < 5
  | sort host_count asc

schedule:
  enabled: true
  cron: "0 8 * * 1"    # Monday 08:00 UTC
  lookback: 7d
  timezone: Europe/London

alert_on_results: true
alert_threshold: 1
notification:
  channel: soc-alerts
  message: "Weekly encoded PowerShell hunt returned results — review attached"

owner: <analyst>
tags:
  - hunt
  - weekly
  - T1059.001
```

---

## Deployment Checklist

Before marking a rule as deployed in either platform:

- [ ] Rule ID / UUID assigned
- [ ] MITRE mapping confirmed
- [ ] Severity and risk score set
- [ ] Suppression window configured
- [ ] FP notes populated
- [ ] Tuning notes populated
- [ ] Alert routing / queue confirmed
- [ ] Tested against session schema — all fields confirmed present
- [ ] Source hunt ID or detection ID referenced if promoted
- [ ] Review date set (30 days recommended for new rules)
- [ ] Enabled state confirmed (not deployed in disabled state)

---

## Common Mistakes

| Mistake                                 | Impact                                        | Fix                                           |
|-----------------------------------------|-----------------------------------------------|-----------------------------------------------|
| Using `dest_process` on New-Scale       | Field absent — rule silently misses events    | Use `process_name` on New-Scale               |
| No time window on aggregation           | Rule evaluates across unbounded history       | Always set `time_window`                      |
| Threshold set to 0                      | Rule never fires (threshold means minimum)    | Set to 1 for "any match"                      |
| Suppression window shorter than eval    | Duplicate alerts within same window           | Set suppression >= time_window                |
| Wildcard at start of string match       | Full index scan; performance degrades         | Anchor pattern or use `contains`              |
| Using `values()` on high-cardinality field | Memory pressure; slow rule execution       | Use `dc()` for counting; `values()` only for low-cardinality |
| No false positive notes                 | Analysts unable to triage confidently         | Always populate before deployment             |
