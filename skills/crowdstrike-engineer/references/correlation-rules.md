# CrowdStrike NG-SIEM Correlation Rules

Full structure, scheduling, actions, and deployment guidance for Falcon NG-SIEM
correlation rules. Rules are authored in the Falcon console under NG-SIEM > Rules.

---

## Rule Structure

NG-SIEM correlation rules consist of a LogScale QL detection query plus configuration
metadata set in the rule builder UI or via API.

### Detection Query

The query defines what to match. It must produce at least one result to trigger the rule.

```logscale
// Rule: Suspicious Encoded PowerShell Execution
// Technique: T1059.001 / T1027.010
// Severity: High

#event_simpleName = ProcessRollup2
| FileName = "powershell.exe"
| CommandLine = /(-enc\s|-encodedcommand\s|frombase64string)/i
| groupBy([ComputerName, UserPrincipalName, CommandLine], function=count())
| _count >= 1
```

### Rule Configuration (UI fields)

```
Rule Name:        Suspicious Encoded PowerShell Execution
Description:      Detects PowerShell executed with encoded command arguments.
                  Behaviour-based — does not rely on IOC matching.
                  MITRE: T1059.001 (PowerShell) / T1027.010 (Command Obfuscation)

Severity:         High   (Critical / High / Medium / Low / Informational)
Status:           Enabled

Schedule:
  Run every:      15 minutes
  Lookback:       15 minutes
  (Set run == lookback to avoid gaps or double-counting)

Threshold:
  Trigger when:   results >= 1

Suppression:
  Suppress on:    ComputerName + UserPrincipalName
  Window:         1 hour

MITRE ATT&CK:
  Tactic:         Execution / Defense Evasion
  Technique:      T1059.001 / T1027.010

Actions:
  - Create Detection
  - Assign to queue: Tier 1 SOC
  - (Optional) Trigger Fusion SOAR workflow

Tags:             encoded-powershell, execution, T1059, endpoint
```

---

## Full Rule Examples

### Single-event rule — Rare LOLBin execution

```logscale
#event_simpleName = ProcessRollup2
| FileName in (values=["certutil.exe","bitsadmin.exe","mshta.exe","cmstp.exe"])
| CommandLine = /(http|ftp|\\\\|download|urlcache|transfer)/i
| groupBy([ComputerName, UserPrincipalName, FileName, CommandLine], function=[
    count(as=exec_count),
    dc(ComputerName, as=host_count)
  ])
| host_count < 5
```

Configuration:
- Severity: High
- Schedule: Every 15m / lookback 15m
- Suppress: ComputerName + FileName, 1h
- MITRE: T1218

### Aggregation rule — Brute force detection

```logscale
#event_simpleName = UserLogon
| LogonType_decimal = 3
| event_platform = "Win"
| groupBy([ComputerName, TargetUserName], function=[
    count(as=attempt_count),
    dc(SubjectUserName, as=unique_sources)
  ])
| attempt_count > 20
```

Configuration:
- Severity: Medium
- Schedule: Every 5m / lookback 5m
- Suppress: ComputerName + TargetUserName, 30m
- MITRE: T1110

### Sequence rule — Office macro to network

Use `selfJoinFilter` for sequence detection within a time window:

```logscale
#event_simpleName = ProcessRollup2
| ParentBaseFileName in (values=["winword.exe","excel.exe","outlook.exe"])
| FileName in (values=["powershell.exe","wscript.exe","mshta.exe","cmd.exe"])
| selfJoinFilter(field=ComputerName, where=[
    {#event_simpleName = ProcessRollup2
     ParentBaseFileName in (values=["winword.exe","excel.exe","outlook.exe"])},
    {#event_simpleName = NetworkConnectIP4
     NOT RemoteIP = /^(10\.|172\.(1[6-9]|2[0-9]|3[01])\.|192\.168\.)/}
  ], window=5min)
| groupBy([ComputerName, UserPrincipalName, FileName, CommandLine])
```

Configuration:
- Severity: Critical
- Schedule: Every 5m / lookback 5m
- Suppress: ComputerName, 1h
- MITRE: T1566.001 / T1059.001

---

## Rule Metadata Template

Include the following as a comment block at the top of every rule query for
documentation and source control purposes:

```logscale
// ============================================================
// Rule Name:    <name>
// Rule ID:      <ID from console after creation>
// Version:      1.0
// Author:       <analyst>
// Created:      <YYYY-MM-DD>
// Last Reviewed:<YYYY-MM-DD>
// Review Date:  <YYYY-MM-DD>
// Source Hunt:  <HNT-YYYY-NNN or N/A>
// Source DET:   <DET-YYYY-NNN or N/A>
// MITRE:        <T-ID>, <T-ID>
// Severity:     <severity>
// Description:  <one-line description>
// FP Notes:     <brief FP summary>
// ============================================================
```

---

## Deployment Checklist

- [ ] Rule query validated against session schema
- [ ] Schedule set (run interval == lookback to avoid gaps)
- [ ] Threshold confirmed (not 0)
- [ ] Suppression configured
- [ ] MITRE mapping attached
- [ ] Severity set
- [ ] Action configured (detection creation, queue assignment)
- [ ] FP notes documented
- [ ] Metadata comment block added to query
- [ ] Source hunt or detection ID referenced
- [ ] Review date set (30 days recommended for new rules)
- [ ] Enabled (not saved in disabled state)

---

## Common Mistakes

| Mistake                           | Impact                                      | Fix                                             |
|-----------------------------------|---------------------------------------------|-------------------------------------------------|
| Run interval < lookback           | Events counted multiple times               | Set run == lookback                             |
| Run interval > lookback           | Gap between evaluation windows              | Set run == lookback                             |
| No suppression configured         | Alert storm during active incidents         | Always configure suppression                    |
| Threshold set to 0                | Rule never fires                            | Set to >= 1                                     |
| `groupBy()` without threshold     | Every event triggers individually           | Use aggregation + threshold together            |
| No MITRE mapping                  | Alert lacks triage context                  | Always map to technique level minimum           |
