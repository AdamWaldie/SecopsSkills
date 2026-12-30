# Rule Formats — Deployment-Ready Structures

Reference for Stage 2 (Authoring) and Stage 7 (Deployment). Covers the exact output
format required for each platform to produce a deployment-ready rule, not just a query.

---

## Microsoft Sentinel — Analytic Rule (YAML / ARM)

Preferred format for MSSP deployment is YAML (compatible with Azure DevOps / GitHub
pipeline deployment). ARM JSON is the alternative for portal import.

```yaml
id: <guid>  # generate a new UUID per rule
name: Suspicious Encoded PowerShell Execution
description: |
  Detects PowerShell executed with encoded command arguments, commonly used to
  obscure malicious payloads. Behaviour-based; does not rely on IOC matching.
severity: High
status: Available
requiredDataConnectors:
  - connectorId: SecurityEvents
    dataTypes:
      - SecurityEvent
  - connectorId: MicrosoftThreatProtection
    dataTypes:
      - DeviceProcessEvents
queryFrequency: 15m
queryPeriod: 15m
triggerOperator: gt
triggerThreshold: 0
tactics:
  - Execution
  - DefenseEvasion
relevantTechniques:
  - T1059.001
  - T1027.010
query: |
  <KQL query here>
entityMappings:
  - entityType: Host
    fieldMappings:
      - identifier: FullName
        columnName: DeviceName
  - entityType: Account
    fieldMappings:
      - identifier: Name
        columnName: AccountName
  - entityType: Process
    fieldMappings:
      - identifier: CommandLine
        columnName: ProcessCommandLine
alertDetailsOverride:
  alertDisplayNameFormat: "Encoded PowerShell on {{DeviceName}} by {{AccountName}}"
  alertSeverityColumnName: Severity
suppressionEnabled: false
suppressionDuration: 5h
incidentConfiguration:
  createIncident: true
  groupingConfiguration:
    enabled: true
    reopenClosedIncident: false
    lookbackDuration: 5h
    matchingMethod: AllEntities
version: 1.0.0
kind: Scheduled
```

Deployment notes:
- GUID must be unique per tenant — generate fresh for each deployment
- `queryFrequency` and `queryPeriod` should match; increase for noisy rules
- Entity mappings are required for proper incident correlation
- `suppressionDuration` prevents duplicate incidents during active incidents

---

## Microsoft Defender XDR — Custom Detection Rule

Configured via the portal (Settings > Custom Detection Rules) or via API.
Export/import is JSON.

```json
{
  "displayName": "Suspicious Encoded PowerShell Execution",
  "description": "Detects PowerShell with encoded command args — T1059.001 / T1027.010",
  "severity": "High",
  "category": "Execution",
  "mitreTechniques": ["T1059.001", "T1027.010"],
  "query": "<Advanced Hunting KQL query>",
  "queryFrequency": "PT1H",
  "queryPeriod": "PT1H",
  "triggerOperator": "GreaterThan",
  "triggerThreshold": 0,
  "suppressionEnabled": false,
  "suppressionDuration": "PT5H",
  "actions": [
    {
      "actionType": "GenerateAlert",
      "alertTitle": "Encoded PowerShell Detected",
      "alertDescription": "PowerShell executed with encoding args on {{DeviceName}}",
      "severity": "High",
      "category": "Execution",
      "recommendedActions": "Investigate process tree, parent process, and network connections"
    }
  ],
  "entityMappings": {
    "devices": [{ "columnName": "DeviceName" }],
    "accounts": [{ "columnName": "AccountName" }]
  }
}
```

---

## Splunk Enterprise Security — Correlation Search

Saved search with ES metadata. Deploy via `savedsearches.conf` or ES Content Management.

```ini
[Suspicious Encoded PowerShell Execution]
search = index=endpoint sourcetype="XmlWinEventLog:Microsoft-Windows-Sysmon/Operational" \
  EventCode=1 \
  (CommandLine="*-enc *" OR CommandLine="*-encodedcommand *" OR CommandLine="*FromBase64String*") \
  | stats count min(_time) as firstTime max(_time) as lastTime values(CommandLine) as cmds \
    by host, user, Image \
  | where count > 0 \
  | eval firstTime=strftime(firstTime,"%Y-%m-%d %H:%M:%S"), \
         lastTime=strftime(lastTime,"%Y-%m-%d %H:%M:%S") \
  | table host, user, Image, cmds, count, firstTime, lastTime
dispatch.earliest_time = -15m
dispatch.latest_time = now
cron_schedule = */15 * * * *
enableSched = 1
alert.severity = high
alert.suppress = 0
alert.track = 1
action.correlationsearch.enabled = 1
action.correlationsearch.label = Suspicious Encoded PowerShell Execution
action.correlationsearch.annotations = {"mitre_attack":["T1059.001","T1027.010"],"kill_chain_phases":["Execution"]}
action.notable = 1
action.notable.param.rule_title = Suspicious Encoded PowerShell on $host$
action.notable.param.rule_description = Encoded PowerShell execution detected
action.notable.param.security_domain = endpoint
action.notable.param.severity = high
action.notable.param.drilldown_name = Investigate Host
action.notable.param.drilldown_search = index=endpoint host=$host$ earliest=-1h
```

---

## SentinelOne — STAR Rule

See `powerquery` skill for full STAR rule syntax. Summary structure:

```
Rule Name:      Suspicious Encoded PowerShell Execution
Severity:       High
Status:         Active
Query:          <S1QLv2 PowerQuery>
Expiration:     Never (or set review date)
Action:         Create Threat / Alert Analyst
MITRE Tactic:   Execution
MITRE Technique: T1059.001
Description:    Detects PowerShell with encoded command arguments.
Response Policy: Detect only (promote to Protect after tuning validation)
```

Deploy via: Singularity Platform > Visibility > STAR Rules > New Rule.

---

## CrowdStrike — NG-SIEM / Falcon Fusion

### NG-SIEM Correlation Rule

```
Name:        Suspicious Encoded PowerShell Execution
Severity:    High
Query:       <LogScale QL query>
Schedule:    Every 15 minutes, lookback 15m
Threshold:   >= 1 match
Actions:
  - Create Detection
  - Assign to Tier 1 queue
MITRE:       T1059.001, T1027.010
Suppression: Per ComputerName, 1 hour
```

### Fusion SOAR Workflow (if action automation required)

Trigger: NG-SIEM detection event
Conditions: severity = high AND tactic = Execution
Actions: Enrich (device details) → Create ticket → Notify SOC channel

---

## Exabeam — Advanced Analytics Correlation Rule (YAML)

```yaml
name: Suspicious Encoded PowerShell Execution
description: Detects PowerShell executed with encoded command arguments
severity: high
enabled: true
mitre:
  - T1059.001
  - T1027.010
data_sources:
  - process-creation
conditions:
  - field: dest_process
    contains: powershell
  - field: event_data.CommandLine
    matches: "(-enc|-encodedcommand|FromBase64String)"
aggregation:
  group_by: [src_host, src_user]
  time_window: 15m
  threshold: 1
risk_score: 80
response:
  - create_notable_event
  - add_to_watchlist:
      list: high_risk_users
      duration: 24h
tags:
  - execution
  - defense-evasion
```

---

## Elastic — Detection Engine Rule (NDJSON)

```json
{
  "type": "eql",
  "name": "Suspicious Encoded PowerShell Execution",
  "description": "Detects PowerShell with encoded command arguments. T1059.001 / T1027.010.",
  "severity": "high",
  "risk_score": 73,
  "enabled": true,
  "interval": "5m",
  "from": "now-6m",
  "max_signals": 100,
  "language": "eql",
  "query": "process where process.name == \"powershell.exe\" and process.args : (\"-enc\", \"-encodedcommand\", \"*FromBase64String*\")",
  "tags": ["Execution", "Defense Evasion", "T1059.001", "T1027.010"],
  "threat": [
    {
      "framework": "MITRE ATT&CK",
      "tactic": { "id": "TA0002", "name": "Execution", "reference": "https://attack.mitre.org/tactics/TA0002/" },
      "technique": [{
        "id": "T1059",
        "name": "Command and Scripting Interpreter",
        "reference": "https://attack.mitre.org/techniques/T1059/",
        "subtechnique": [{
          "id": "T1059.001",
          "name": "PowerShell",
          "reference": "https://attack.mitre.org/techniques/T1059/001/"
        }]
      }]
    }
  ],
  "actions": [],
  "throttle": "no_actions",
  "author": ["Example Organization"],
  "license": "Elastic License v2",
  "version": 1
}
```

Import via: Kibana > Security > Rules > Import Rules (NDJSON).

---

## IBM QRadar — Custom Rule

QRadar rules are configured via the Rule Wizard and exported as XML. Key configuration:

```
Rule Name:    Suspicious Encoded PowerShell Execution
Rule Type:    Event
Test Group:
  - When the event(s) were detected by one or more of: [log source]
  - AND when the payload matches: (-enc|-encodedcommand|FromBase64String)
  - AND when the event category is one of: Application
  - Apply on: Events
  - Group by: Source IP, Username
  - Time window: 15 minutes
  - Threshold: >= 1

Response:
  - Dispatch New Event (Offense)
  - Annotate: "Encoded PowerShell detected — investigate CommandLine"
  
MITRE Mapping:
  - Add to Reference Set: MITRE_Techniques → T1059.001

Offense Magnitude: 7 (out of 10)
```

Export via: Offenses > Rules > Export Rule (XML).

---

## Deployment Checklist (all platforms)

Before marking a rule as deployed:

- [ ] Detection ID assigned and logged
- [ ] MITRE mapping confirmed and attached
- [ ] Entity mappings configured (host, user, process minimum)
- [ ] Test case (TP + TN) documented
- [ ] FP profile completed
- [ ] Initial suppression / tuning state set
- [ ] Alert routing / queue assignment confirmed
- [ ] Review date set (recommended: 30 days post-deployment for new rules)
- [ ] Source hunt ID referenced (if promoted from hunt)

<!-- Modified for this edition to replace a private identifier with an example. -->
