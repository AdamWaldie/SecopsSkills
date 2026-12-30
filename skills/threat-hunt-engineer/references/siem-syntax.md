# SIEM Syntax Reference

Platform-specific syntax standards, key operators, and common patterns for platforms
not covered by a dedicated installed skill. When a dedicated skill exists (kql-engineer,
powerquery, nsm-detection-engineer), defer to it. Use this file only for inline authoring
on platforms without a skill.

---

## Table of Contents

1. Splunk SPL
2. CrowdStrike Falcon / NG-SIEM (LogScale QL)
3. Exabeam (Data Lake / Advanced Analytics)
4. Elastic (EQL / ES|QL / Lucene)
5. IBM QRadar (AQL)
6. Cross-Platform Notes

---

## 1. Splunk SPL (Search Processing Language)

### Core syntax

```spl
index=<index> sourcetype=<sourcetype> field="value"
| stats count by field1, field2
| where count > 10
| eval new_field = if(condition, "true_val", "false_val")
| rex field=_raw "(?<named_group>pattern)"
| table _time, host, user, field1, field2
| sort -_time
```

### Key operators

| Operator         | Purpose                                         |
|------------------|-------------------------------------------------|
| `stats`          | Aggregation — count, sum, dc, values, list      |
| `eventstats`     | Stats without collapsing rows                   |
| `streamstats`    | Running/windowed stats per group                |
| `transaction`    | Group events into sessions by field             |
| `rex`            | Regex extraction                                |
| `eval`           | Field calculation / conditional logic           |
| `where`          | Filter after stats (vs `search` pre-stats)      |
| `lookup`         | Join against CSV or KV store                    |
| `inputlookup`    | Read lookup table as data                       |
| `append`         | Stack results from a subsearch                  |
| `join`           | SQL-style join (use sparingly — performance)    |

### Detection / hunting patterns

```spl
// Process creation with suspicious parent
index=endpoint sourcetype="XmlWinEventLog:Microsoft-Windows-Sysmon/Operational" EventCode=1
| where ParentImage IN ("*\\winword.exe","*\\excel.exe","*\\outlook.exe")
  AND (Image="*\\powershell.exe" OR Image="*\\cmd.exe" OR Image="*\\wscript.exe")
| stats count by host, ParentImage, Image, CommandLine
| where count < 5

// Rare process by count across fleet
index=endpoint sourcetype=WinEventLog:Security EventCode=4688
| stats dc(host) as host_count, values(CommandLine) as cmds by NewProcessName
| where host_count < 3
| sort host_count
```

### Detection rule metadata (Splunk ES)

```
action.correlationsearch.enabled = 1
action.correlationsearch.label = <Rule Name>
action.correlationsearch.annotations = {"mitre_attack": ["T1059.001"]}
alert.severity = high
cron_schedule = */15 * * * *
dispatch.earliest_time = -15m
dispatch.latest_time = now
```

---

## 2. CrowdStrike Falcon / NG-SIEM (LogScale QL)

### Core syntax

```logscale
// Basic filter + aggregate
#event_simpleName = ProcessRollup2
| CommandLine = /powershell/i
| groupBy([ComputerName, UserName, CommandLine], function=count())
| sort(field=_count, order=desc)
```

### Key operators

| Operator             | Purpose                                           |
|----------------------|---------------------------------------------------|
| `\| filter`          | Boolean filter on field values                    |
| `\| groupBy()`       | Aggregation — equivalent to stats...by            |
| `\| count()`         | Count events                                      |
| `\| sort()`          | Order results                                     |
| `\| table()`         | Select output columns                             |
| `\| regex()`         | Apply regex to a field                            |
| `\| cidr()`          | CIDR match for IP fields                          |
| `\| join()`          | Join two result sets                              |
| `\| selfJoinFilter()`| Self-join for sequence detection                  |
| `= /pattern/i`       | Case-insensitive regex match inline               |
| `!= value`           | Negation                                          |
| `in(values=[...])`   | List membership                                   |

### Detection / hunting patterns

```logscale
// Suspicious network connection by process
#event_simpleName = NetworkConnectIP4
| RemotePort in(values=[4444, 8080, 1337, 9001])
| NOT RemoteAddress = /^(10\.|172\.(1[6-9]|2[0-9]|3[01])\.|192\.168\.)/
| groupBy([ComputerName, FileName, RemoteAddress, RemotePort])

// Encoded PowerShell
#event_simpleName = ProcessRollup2
| CommandLine = /(-enc|-encodedcommand)/i
| groupBy([ComputerName, UserName, CommandLine])
| sort(_count, order=desc)
```

### STAR detection rule (SentinelOne — see powerquery skill)
> STAR rules for SentinelOne are handled by the `powerquery` skill. Do not author them here.

### Fusion SOAR / NG-SIEM correlation rule structure

```
Rule Name: <descriptive name>
Trigger: LogScale QL query (above)
Severity: Critical / High / Medium / Low
MITRE Technique: T<ID>
Action: Create Detection / Alert / Workflow
Throttle: Per ComputerName, 1 hour
```

---

## 3. Exabeam (Data Lake / Advanced Analytics SaaS)

### Data Lake search (Elasticsearch-based)

Exabeam Data Lake uses Elasticsearch Query DSL or its own query bar. Common patterns:

```json
{
  "query": {
    "bool": {
      "must": [
        { "match": { "activity_type": "process-creation" }},
        { "regexp": { "dest_process": ".*powershell.*" }}
      ],
      "filter": [
        { "range": { "@timestamp": { "gte": "now-24h" }}}
      ]
    }
  }
}
```

Or via the UI query bar (Lucene-style):

```
activity_type:"process-creation" AND dest_process:*powershell* AND src_user:*
```

### Advanced Analytics correlation rules (YAML structure)

```yaml
name: Suspicious PowerShell Execution by Office Process
description: Detects PowerShell spawned by Office application
severity: high
mitre:
  - T1059.001
data_sources:
  - process-creation
conditions:
  - field: dest_process
    contains: powershell
  - field: src_process
    in:
      - winword.exe
      - excel.exe
      - outlook.exe
aggregation:
  group_by: [src_host, src_user]
  time_window: 15m
  threshold: 1
response:
  - create_notable_event
  - assign_risk_score: 75
```

### Key field names (Exabeam normalised schema)

| Exabeam field     | Meaning                        |
|-------------------|-------------------------------|
| `src_host`        | Source hostname                |
| `dest_host`       | Destination hostname           |
| `src_user`        | Source username                |
| `dest_user`       | Destination username           |
| `src_process`     | Parent/source process          |
| `dest_process`    | Child/destination process      |
| `src_ip`          | Source IP                      |
| `dest_ip`         | Destination IP                 |
| `dest_port`       | Destination port               |
| `activity_type`   | Normalised event category      |
| `event_type`      | Raw event type                 |
| `hash_md5`        | MD5 hash                       |

---

## 4. Elastic (EQL / ES|QL / Lucene)

### EQL (Event Query Language — Detection Engine)

```eql
// Sequence detection
sequence by host.name with maxspan=5m
  [process where process.name == "winword.exe"]
  [process where process.parent.name == "winword.exe" and
               process.name in ("powershell.exe", "cmd.exe", "wscript.exe")]
```

### ES|QL (newer analytics queries)

```esql
FROM logs-*
| WHERE event.category == "process" AND process.name LIKE "*powershell*"
| STATS count = COUNT(*) BY host.name, user.name
| WHERE count < 5
| SORT count ASC
```

### Lucene (KQL/Lucene in Kibana)

```
event.category: "process" AND process.parent.name: ("winword.exe" OR "excel.exe") AND
process.name: ("powershell.exe" OR "cmd.exe")
```

### Detection rule NDJSON (Elastic Security)

```json
{
  "name": "Suspicious Child Process of Office Application",
  "description": "Detects PowerShell or cmd spawned by Office",
  "risk_score": 73,
  "severity": "high",
  "type": "eql",
  "query": "sequence by host.name ...",
  "tags": ["T1059.001", "Initial Access"],
  "threat": [{
    "framework": "MITRE ATT&CK",
    "tactic": { "id": "TA0002", "name": "Execution" },
    "technique": [{ "id": "T1059", "name": "Command and Scripting Interpreter",
      "subtechnique": [{ "id": "T1059.001", "name": "PowerShell" }]
    }]
  }]
}
```

---

## 5. IBM QRadar (AQL — Ariel Query Language)

### Core syntax

```aql
SELECT sourceip, destinationip, username, eventid, starttime
FROM events
WHERE LOGSOURCETYPENAME(devicetype) = 'Microsoft Windows Security Event Log'
  AND eventid = 4688
  AND "Process Command Line" IMATCHES '.*powershell.*-enc.*'
LAST 24 HOURS
```

### Key clauses

| Clause          | Purpose                                        |
|-----------------|------------------------------------------------|
| `SELECT`        | Fields to return                               |
| `FROM events`   | Query event store (vs `flows` for network)     |
| `FROM flows`    | Query flow store                               |
| `WHERE`         | Filter conditions                              |
| `GROUP BY`      | Aggregation grouping                           |
| `HAVING`        | Post-aggregation filter                        |
| `LAST N HOURS`  | Time constraint                                |
| `IMATCHES`      | Case-insensitive regex match                   |
| `MATCHES`       | Case-sensitive regex match                     |
| `INCIDR()`      | CIDR match function                            |
| `LOGSOURCETYPENAME()` | Resolve log source type by ID           |
| `QIDNAME()`     | Resolve QID name                               |

### Custom rule export format

QRadar custom rules are configured via the UI and exported as XML. Key fields:

```
Rule Name: <name>
Rule Type: Event / Flow / Common
Test Group: <conditions>
Response: Offense / Email / Log / Custom Action
MITRE Mapping: Set via Rule Response > Add to Reference Set > MITRE Technique
```

---

## 6. Cross-Platform Notes

### Behaviour-first query design

Regardless of platform, hunt queries should:

- Target observable behaviours, not static indicators
- Use ratio/rarity logic where possible (rare process, unusual parent, low-prevalence
  command line) rather than exact string matching
- Include time-bounding appropriate to the hunt window
- Group/aggregate results to surface anomalies — raw event dumps are not useful
- Include enough output fields for analyst triage without requiring a follow-up query

### IOC integration

IOCs (hashes, IPs, domains) should be added as optional enrichment via lookup/reference
set, not baked into core query logic. Core logic must remain valid after IOCs age out.

### False positive considerations

Always comment on:
- Known-benign processes that may match
- IT tooling / admin activity that produces similar telemetry
- Threshold tuning guidance (what count/ratio is meaningful in that environment)

### Query performance

- Sentinel / KQL: filter early on TimeGenerated, use `where` before `project`
- Splunk: use index and sourcetype in the first pipe; avoid `*` wildcards at start of
  string matches
- LogScale: filter on `#event_simpleName` first (repo-level)
- Elastic: use time-scoped indices (`logs-*`); EQL sequences are heavier than single
  event queries
- Exabeam: scope by activity_type first; avoid unbounded queries on full data lake
- QRadar: always include `LAST N HOURS`; flows queries are more expensive than events
