---
author: Adam Waldie
name: exabeam-engineer
description: >
  Expert-level Exabeam query and detection engineering. Covers New-Scale SIEM and legacy
  Advanced Analytics / Data Lake: search queries, correlation rules, threat hunting, saved
  searches, and schema discovery. Authoritative Exabeam reference — detection-engineer
  and threat-hunt-engineer defer here for all Exabeam output. Trigger on: Exabeam,
  New-Scale, Data Lake, Advanced Analytics, correlation rule, Exabeam query, or any
  Exabeam-platform task.
---

# Exabeam Engineer

Authoritative skill for all Exabeam query and detection work across both New-Scale SIEM
(cloud-native) and legacy Advanced Analytics / Data Lake deployments. Covers schema
discovery, search queries, correlation rules, threat hunting, and saved searches.

Detection-engineer and threat-hunt-engineer defer to this skill for Exabeam output.

---

## Platform Variants

| Variant                        | Query Interface          | Rule Engine                  |
|--------------------------------|--------------------------|------------------------------|
| New-Scale SIEM (cloud-native)  | Unified Event Search     | Correlation Rule Builder     |
| Legacy Data Lake               | ES/Lucene query bar      | Advanced Analytics rules     |
| Legacy Advanced Analytics      | Activity/model search    | Correlation rule wizard       |

Establish which variant is in use at session start. If unknown, ask before writing
queries — syntax and field availability differ. When a deployment runs both (common
during migration), note which output is for which layer.

---

## Session Initialisation

### `/detect-schema`

When the analyst types `/detect-schema`, provide the following queries to run in the
Exabeam search interface. Tell them to paste the full output back before proceeding.

**New-Scale SIEM — enumerate indexed fields and log sources:**

```
| stats count by vendor, product, log_type
| sort -count
| head 100
```

Then, to enumerate field names present in recent events:

```
| head 1000
| fieldsummary
```

If `fieldsummary` is unavailable, use:

```
| head 1000
| transpose limit=50
```

**Legacy Data Lake (ES/Lucene) — enumerate log sources:**

```json
GET /_cat/indices?v&s=index
```

Or via the query bar:

```
* | stats count by vendor product log_type | sort count desc | head 100
```

**Legacy Advanced Analytics — available activity types:**

```
activity_type:* | stats count by activity_type | sort count desc
```

Once the analyst pastes results back:

1. **Identify deployment variant** — Confirm New-Scale vs legacy from index/field patterns
2. **Map log sources** — Identify vendor/product combinations present and their activity types
3. **Identify key fields** — Note which normalised fields are populated vs absent
4. **Flag coverage gaps** — Missing sources that affect hunt or detection scope
5. **Store as session schema** — Treat this as the active schema for all queries in
   this conversation. Do not assume fields exist if not confirmed present.

Read `references/field-schema.md` for the standard Exabeam normalised field set and
activity type catalogue to cross-reference against discovered schema.

### Switching environments

When moving to a different tenant or deployment, prompt `/detect-schema` again.
Do not carry over prior session schema.

---

## Query Writing — New-Scale SIEM

New-Scale uses a pipeline search syntax similar to SPL. Events flow through pipe-separated
commands. Read `references/query-syntax.md` for full operator reference.

### Core pattern

```
vendor="Microsoft" product="Windows" log_type="Security" event_id=4688
| where process_name contains "powershell"
| stats count by src_host, src_user, process_name, process_args
| where count < 5
| sort count asc
```

### Hunting pattern — rarity

```
log_type="process_creation"
| where process_name in ("powershell.exe", "cmd.exe", "wscript.exe", "mshta.exe")
| stats dc(src_host) as host_count, values(process_args) as args by process_name, src_user
| where host_count < 3
| sort host_count asc
```

### Hunting pattern — sequence / session correlation

```
src_user="*" activity_type IN ("authentication", "process-creation", "network-connection")
| sort _time asc
| transaction src_user maxspan=30m keepevents=true
| where eventcount > 2
| where match(events, "authentication") AND match(events, "process-creation")
```

---

## Query Writing — Legacy Data Lake (ES/Lucene)

The legacy Data Lake exposes an Elasticsearch-backed query interface. Queries use either
the simplified query bar syntax or full ES Query DSL.

Read `references/query-syntax.md` — Legacy Data Lake section.

### Query bar (simplified Lucene):

```
activity_type:"process-creation" AND dest_process:*powershell* AND NOT src_user:*svc*
```

### ES Query DSL (API / advanced):

```json
{
  "query": {
    "bool": {
      "must": [
        { "term":   { "activity_type": "process-creation" }},
        { "regexp": { "dest_process":  ".*powershell.*" }}
      ],
      "must_not": [
        { "prefix": { "src_user": "svc" }}
      ],
      "filter": [
        { "range": { "@timestamp": { "gte": "now-24h" }}}
      ]
    }
  },
  "size": 1000,
  "sort": [{ "@timestamp": { "order": "desc" }}]
}
```

---

## Correlation Rules

Read `references/correlation-rules.md` for full rule structure, field specifications,
and deployment guidance for both New-Scale and legacy.

### New-Scale — Correlation Rule (YAML)

```yaml
name: Suspicious Encoded PowerShell Execution
description: Detects PowerShell with encoded command arguments
severity: high
enabled: true
mitre:
  - T1059.001
  - T1027.010
data_sources:
  - process-creation
query: |
  log_type="process_creation"
  | where process_name contains "powershell"
  | where process_args matches "(-enc|-encodedcommand|FromBase64String)"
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

### Legacy Advanced Analytics — Rule Structure

Legacy rules are built via the UI wizard but can be exported. Key configuration points
are documented in `references/correlation-rules.md`.

---

## Saved Searches and Dashboards

Saved searches in New-Scale are stored queries with optional scheduling. Format:

```yaml
name: Hunt — Encoded PowerShell (Low Prevalence)
description: Weekly hunt — encoded PS execution by rarity across fleet
query: |
  log_type="process_creation"
  | where process_args matches "(-enc|-encodedcommand)"
  | stats dc(src_host) as host_count by src_user, process_args
  | where host_count < 5
schedule:
  enabled: true
  cron: "0 8 * * 1"   # Monday 08:00
  lookback: 7d
alert_on_results: true
notification:
  channel: soc-alerts
```

---

## Quality Standards

- All queries are validated against session schema — no assumed fields
- All correlation rules include MITRE mapping, severity, and risk score
- Behaviour-based logic throughout; IOCs as enrichment only
- Coverage gaps flagged explicitly when required fields are absent
- New-Scale vs legacy syntax kept separate — never mixed in the same output
- FP notes included on all production-grade rules

---

## Deferral Notes

When called from detection-engineer or threat-hunt-engineer:
- Accept the detection design block (DET-YYYY-NNN or hypothesis) as input
- Produce the Exabeam-specific query and correlation rule to the standards above
- Return rule output in the format specified in `references/correlation-rules.md`
- Include FP notes and tuning guidance inline

---

## Reference Files

| File                              | Load when...                                         |
|-----------------------------------|------------------------------------------------------|
| `references/field-schema.md`      | Schema discovery, query writing, mapping log sources |
| `references/query-syntax.md`      | Writing or reviewing any Exabeam query               |
| `references/correlation-rules.md` | Building or reviewing correlation rules              |
