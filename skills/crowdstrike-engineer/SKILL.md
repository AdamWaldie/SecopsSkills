---
author: Adam Waldie
name: crowdstrike-engineer
description: >
  Expert-level CrowdStrike detection and query engineering. Covers Falcon NG-SIEM
  (LogScale QL), Falcon Fusion SOAR, custom IOA rules, and Advanced Event Search.
  Authoritative CrowdStrike reference — detection-engineer and threat-hunt-engineer
  defer here for all CrowdStrike output. Trigger on: CrowdStrike, Falcon, LogScale,
  Humio, NG-SIEM, IOA rule, Fusion SOAR, Event Search, FDR, or any
  CrowdStrike-platform task.
---

# CrowdStrike Engineer

Authoritative skill for all CrowdStrike query and detection work. Covers Falcon NG-SIEM
(LogScale QL), Fusion SOAR, custom IOA rules, and Advanced Event Search across both
Falcon console-hosted and self-hosted LogScale/Humio deployments.

Detection-engineer and threat-hunt-engineer defer to this skill for all CrowdStrike output.

---

## Platform Surfaces

| Surface                        | Interface                        | Primary Use                        |
|--------------------------------|----------------------------------|------------------------------------|
| Falcon NG-SIEM                 | Falcon console > NG-SIEM         | Correlation rules, dashboards      |
| Advanced Event Search          | Falcon console > Event Search    | Ad-hoc hunting, investigation      |
| Falcon Fusion SOAR             | Falcon console > Fusion SOAR     | Workflow automation on detections  |
| Custom IOA Rules               | Falcon console > IOA Rules       | Behaviour-based prevention rules   |
| Self-hosted LogScale / Humio   | LogScale / Humio UI              | Full LogScale feature set          |

Default to Falcon console unless the analyst specifies self-hosted. Syntax is largely
identical but repository structure and data availability differs — note any divergence.

---

## Session Initialisation

### `/detect-schema`

Run the following queries in Falcon Advanced Event Search or NG-SIEM Event Search.
Paste full output back before writing any queries or rules.

**Enumerate available event types:**

```logscale
*
| groupBy([#event_simpleName], function=count())
| sort(_count, order=desc)
```

**Enumerate fields present in recent events (per event type):**

```logscale
#event_simpleName = ProcessRollup2
| head 1000
| fieldset()
```

Replace `ProcessRollup2` with other event types of interest. Repeat as needed.

**Enumerate sensors / platforms reporting:**

```logscale
*
| groupBy([event_platform, #SubType], function=[count(), min(timestamp), max(timestamp)])
| sort(_count, order=desc)
```

**Check data freshness and retention window:**

```logscale
*
| sort(timestamp, order=desc)
| head 1
| select([timestamp, #event_simpleName, ComputerName])
```

Once results are pasted back:

1. **Confirm available event types** — Cross-reference against `references/event-schema.md`
2. **Note platform coverage** — Windows / Mac / Linux sensor presence
3. **Identify field gaps** — Fields absent from this environment's events
4. **Flag retention window** — Important for time-scoped hunting queries
5. **Store as session schema** — Do not assume event types or fields exist without confirmation

Read `references/event-schema.md` for the full FDR event simpleName catalogue and
standard field set to cross-reference against discovered schema.

### Switching environments

When moving to a different CID or tenant, run `/detect-schema` again. Do not carry
over prior session schema.

---

## LogScale QL — Query Writing

LogScale QL is a filter-first, pipe-delimited query language. All queries run against
an append-only event store. Read `references/logscale-syntax.md` for the full operator
and function reference.

### Core pattern

```logscale
#event_simpleName = ProcessRollup2
| CommandLine = /powershell/i
| groupBy([ComputerName, UserName, CommandLine], function=count())
| sort(_count, order=desc)
```

### Key principles

- Filter on `#event_simpleName` first — this is the most selective index field
- `#` prefix denotes tag fields (indexed metadata) — always faster than field searches
- Regex matching uses `/pattern/` syntax; append `i` for case-insensitive
- `= value` is exact match; `= /pattern/` is regex; `!= value` is negation
- Field names are case-sensitive in LogScale

### Hunting patterns

**Rare process by fleet coverage:**

```logscale
#event_simpleName = ProcessRollup2
| groupBy([FileName], function=[
    count(as=execution_count),
    dc(ComputerName, as=host_count),
    collect([CommandLine], multival=true, limit=5)
  ])
| host_count < 3
| sort(host_count, order=asc)
```

**Unusual parent-child:**

```logscale
#event_simpleName = ProcessRollup2
| ParentBaseFileName in (values=["winword.exe","excel.exe","outlook.exe","powerpnt.exe"])
| FileName in (values=["powershell.exe","cmd.exe","wscript.exe","mshta.exe","cscript.exe"])
| groupBy([ComputerName, UserPrincipalName, ParentBaseFileName, FileName, CommandLine])
| sort(_count, order=asc)
```

**Encoded PowerShell:**

```logscale
#event_simpleName = ProcessRollup2
| FileName = "powershell.exe"
| CommandLine = /(-enc\s|-encodedcommand\s|frombase64string)/i
| groupBy([ComputerName, UserPrincipalName, CommandLine], function=count())
| sort(_count, order=desc)
```

**Suspicious network connection:**

```logscale
#event_simpleName = NetworkConnectIP4
| RemotePort in (values=[4444, 8080, 1337, 9001, 8443])
| NOT RemoteIP = /^(10\.|172\.(1[6-9]|2[0-9]|3[01])\.|192\.168\.)/
| groupBy([ComputerName, UserPrincipalName, FileName, RemoteIP, RemotePort])
| sort(_count, order=desc)
```

**LSASS access:**

```logscale
#event_simpleName = ProcessRollup2
| TargetProcessId_decimal = /lsass/i
| NOT FileName in (values=["MsMpEng.exe","csrss.exe","wininit.exe","lsm.exe"])
| groupBy([ComputerName, UserPrincipalName, FileName, CommandLine, ContextBaseFileName])
```

**DNS to rare/new domains:**

```logscale
#event_simpleName = DnsRequest
| NOT DomainName = /\.(microsoft|windows|office|live|azure|akamai|cloudflare|google|amazon)\.com$/i
| groupBy([DomainName], function=[count(as=query_count), dc(ComputerName, as=host_count)])
| host_count < 3
| sort(host_count, order=asc)
```

---

## NG-SIEM Correlation Rules

Read `references/correlation-rules.md` for full rule structure, scheduling, and
deployment guidance.

### Rule structure summary

```logscale
// NG-SIEM Correlation Rule
// Name: Suspicious Encoded PowerShell Execution
// Severity: High
// MITRE: T1059.001 / T1027.010

#event_simpleName = ProcessRollup2
| FileName = "powershell.exe"
| CommandLine = /(-enc\s|-encodedcommand\s|frombase64string)/i
| groupBy([ComputerName, UserPrincipalName, CommandLine], function=count())
| _count >= 1
```

Rule metadata, scheduling, actions, and suppression are configured via the NG-SIEM
rule builder UI or API. Full spec in `references/correlation-rules.md`.

---

## Custom IOA Rules

IOA (Indicator of Attack) rules run in the Falcon sensor and trigger prevention or
detection actions based on behavioural patterns. They operate independently of NG-SIEM
and LogScale — no query language involved.

Read `references/ioa-rules.md` for rule field definitions, regex guidance, platform
constraints, and deployment process.

### IOA rule types

| Rule Type              | Triggers On                                        |
|------------------------|----------------------------------------------------|
| Process Creation       | Process spawned (name, path, command line, parent) |
| Network Connection     | Outbound/inbound connection by process             |
| File Access            | File read/write/execute events                     |
| Registry Operations    | Registry key/value create, modify, delete          |
| Service Creation       | Windows service installed                          |
| Scheduled Task         | Scheduled task created or modified                 |
| Windows Event Log      | Specific Windows Event IDs                         |

---

## Fusion SOAR

Fusion workflows are triggered by Falcon detections, NG-SIEM alerts, or schedules.
They automate enrichment, notification, ticketing, and response actions.

Read `references/fusion-soar.md` for workflow structure, trigger types, available
actions, and integration patterns.

---

## Quality Standards

- All LogScale queries filter on `#event_simpleName` first
- Field names confirmed against session schema before use
- Correlation rules include severity, MITRE mapping, suppression, and FP notes
- IOA rules tested in monitor mode before switching to prevention
- Behaviour-based logic throughout; IOCs as enrichment only
- Platform (Windows/Mac/Linux) constraints noted where event availability differs

---

## Deferral Notes

When called from detection-engineer or threat-hunt-engineer:
- Accept the detection design block or hypothesis as input
- Produce LogScale query, NG-SIEM correlation rule, and/or IOA rule as appropriate
- Return output per formats in `references/correlation-rules.md` and `references/ioa-rules.md`
- Include FP notes and tuning guidance inline

---

## Reference Files

| File                              | Load when...                                           |
|-----------------------------------|--------------------------------------------------------|
| `references/event-schema.md`      | Schema discovery, query writing, event type reference  |
| `references/logscale-syntax.md`   | Writing or reviewing any LogScale query                |
| `references/correlation-rules.md` | Building NG-SIEM correlation rules                     |
| `references/ioa-rules.md`         | Building custom IOA rules                              |
| `references/fusion-soar.md`       | Building Fusion SOAR workflows                         |
