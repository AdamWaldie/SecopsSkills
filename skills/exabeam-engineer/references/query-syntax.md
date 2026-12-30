# Exabeam Query Syntax Reference

Full operator and syntax reference for writing queries across both New-Scale SIEM and
legacy Data Lake / Advanced Analytics. Always establish the deployment variant via
`/detect-schema` before writing queries.

---

## New-Scale SIEM — Pipeline Search

New-Scale uses a pipe-delimited pipeline syntax. Events are filtered, transformed, and
aggregated through sequential commands. Similar to Splunk SPL in structure.

### Basic structure

```
[filter conditions]
| command1 [args]
| command2 [args]
| ...
```

Filters at the start of the query run against the index before pipeline processing.
Always filter early to reduce volume.

### Filter operators

| Operator          | Syntax                                      | Notes                                |
|-------------------|---------------------------------------------|--------------------------------------|
| Equals            | `field="value"`                             | Case-sensitive string match          |
| Not equals        | `field!="value"`                            | Negation                             |
| Contains          | `field contains "value"`                    | Substring match                      |
| Not contains      | `NOT field contains "value"`                |                                      |
| Starts with       | `field startswith "value"`                  |                                      |
| Ends with         | `field endswith "value"`                    |                                      |
| Regex match       | `field matches "pattern"`                   | PCRE regex                           |
| IN list           | `field in ("val1", "val2", "val3")`         | Multi-value OR shorthand             |
| NOT IN list       | `field not in ("val1", "val2")`             |                                      |
| Wildcard          | `field="val*"` or `field="*val*"`           | Use sparingly — performance impact   |
| Numeric compare   | `field > 100`, `field <= 500`               | Integer/float fields                 |
| Null check        | `field=*` (exists), `NOT field=*` (absent)  | Field presence test                  |
| Boolean           | `AND`, `OR`, `NOT`                          | Standard boolean; NOT has high prec. |
| Grouping          | `(condition1 OR condition2) AND condition3` | Parentheses for precedence           |

### Pipeline commands

**`| where`** — Post-pipeline filter (runs after earlier commands)

```
| where count > 10
| where src_country != "GB"
```

**`| stats`** — Aggregation

```
| stats count by src_host, src_user
| stats count, dc(dest_ip) as unique_dests, values(process_args) as args by src_host
```

Available functions: `count`, `sum`, `avg`, `min`, `max`, `dc` (distinct count),
`values` (multi-value list), `list` (ordered list), `earliest`, `latest`, `range`

**`| sort`** — Order results

```
| sort count asc
| sort -@timestamp          # descending shorthand
| sort count desc, src_host asc
```

**`| head` / `| tail`** — Limit results

```
| head 100
| tail 50
```

**`| fields`** — Select output columns

```
| fields src_host, src_user, process_name, process_args, @timestamp
```

**`| rename`** — Rename fields in output

```
| rename src_host as hostname, src_user as username
```

**`| eval`** — Create or transform fields

```
| eval is_encoded = if(process_args matches "(-enc|-encodedcommand)", "yes", "no")
| eval total_bytes = bytes_in + bytes_out
| eval hour = strftime(@timestamp, "%H")
```

**`| table`** — Alias for fields, formats final output

```
| table @timestamp, src_host, src_user, process_name, process_args
```

**`| dedup`** — Remove duplicate rows

```
| dedup src_host, process_name
```

**`| transaction`** — Group events into sessions

```
| transaction src_user maxspan=30m keepevents=true
| where eventcount > 3
```

**`| lookup`** — Enrich against a lookup table

```
| lookup threat_intel_ips dest_ip OUTPUT is_malicious, threat_category
| where is_malicious="true"
```

**`| rex`** — Regex extraction into new fields

```
| rex field=process_args "(?<encoded_payload>-enc\s+(?P<b64>[A-Za-z0-9+/=]+))"
```

**`| timechart`** — Time-bucketed aggregation (useful for trending)

```
| timechart span=1h count by activity_type
```

**`| rare`** — Surface low-frequency field values

```
| rare process_name by src_host
```

**`| top`** — Surface high-frequency field values

```
| top 20 dest_ip by src_host
```

---

## New-Scale — Common Hunting Patterns

### Low-prevalence process by fleet coverage

```
activity_type="process-creation"
| where process_name in ("powershell.exe","cmd.exe","wscript.exe","mshta.exe","rundll32.exe")
| stats dc(src_host) as host_count, values(process_args) as args by process_name, src_user
| where host_count < 3
| sort host_count asc
```

### Unusual parent-child relationship

```
activity_type="process-creation"
| where parent_process_name in ("winword.exe","excel.exe","outlook.exe","powerpnt.exe")
| where process_name in ("powershell.exe","cmd.exe","wscript.exe","cscript.exe","mshta.exe")
| stats count by src_host, src_user, parent_process_name, process_name, process_args
| sort count asc
```

### Encoded PowerShell — rarity

```
activity_type="process-creation"
| where process_name="powershell.exe"
| where process_args matches "(-enc\s|-encodedcommand\s|FromBase64String)"
| stats dc(src_host) as host_count, values(process_args) as args by src_user
| where host_count < 5
| sort host_count asc
```

### Kerberoasting — RC4 TGS requests

```
activity_type="kerberos-ticket" event_id="4769"
| where auth_protocol="RC4-HMAC"
| where dest_user!="krbtgt"
| stats count, values(dest_user) as services by src_host, src_user
| where count > 3
| sort count desc
```

### Large outbound data transfer — rarity

```
activity_type="network-connection"
| where bytes_out > 10000000
| where NOT dest_ip matches "^(10\.|172\.(1[6-9]|2[0-9]|3[0-1])\.|192\.168\.)"
| stats sum(bytes_out) as total_out, dc(dest_ip) as unique_dests, values(dest_ip) as dests
    by src_host, src_user, process_name
| sort total_out desc
```

### Failed authentication spike

```
activity_type="authentication-failed"
| stats count by src_host, src_user, dest_host
| where count > 10
| sort count desc
```

### New country authentication

```
activity_type="authentication" result="success"
| where is_new_country=true
| stats count by src_user, src_country, src_ip, dest_host
| sort count desc
```

---

## Legacy Data Lake — ES/Lucene Query Bar

The legacy Data Lake query bar accepts Lucene-syntax queries with optional pipe
aggregations appended.

### Basic Lucene filter syntax

```
activity_type:"process-creation" AND dest_process:*powershell*
activity_type:"authentication" AND result:"failure" AND NOT src_user:*svc*
src_ip:"10.0.0.1" AND dest_port:[443 TO 8443]
```

### Lucene operators

| Operator       | Syntax                                | Notes                            |
|----------------|---------------------------------------|----------------------------------|
| AND            | `field:val AND field2:val2`           | Both conditions must match       |
| OR             | `field:val OR field:val2`             | Either condition matches         |
| NOT            | `NOT field:val`                       | Exclude                          |
| Wildcard       | `field:val*` or `field:*val*`         | Prefix/suffix/contains           |
| Phrase         | `field:"exact phrase"`                | Multi-word exact match           |
| Range          | `field:[low TO high]`                 | Inclusive range                  |
| Exists         | `_exists_:field`                      | Field is present                 |
| Regex          | `field:/pattern/`                     | Lucene regex (not PCRE)          |
| Boost          | `field:value^2`                       | Relevance weighting              |
| Grouping       | `(val1 OR val2) AND val3`             | Precedence                       |

### Piped aggregations (legacy query bar)

```
activity_type:"process-creation" AND dest_process:*powershell*
| stats count by src_host src_user dest_process
| sort count desc
| head 50
```

### ES Query DSL (API or advanced interface)

Use when the query bar is insufficient — complex nested logic, scripted fields,
or large-scale aggregations.

```json
{
  "query": {
    "bool": {
      "must": [
        { "term":   { "activity_type": "process-creation" }},
        { "regexp": { "dest_process":  ".*powershell.*"   }}
      ],
      "must_not": [
        { "prefix": { "src_user": "svc" }},
        { "term":   { "src_host": "known-mgmt-host" }}
      ],
      "filter": [
        { "range": { "@timestamp": { "gte": "now-24h", "lte": "now" }}}
      ]
    }
  },
  "aggs": {
    "by_host": {
      "terms": { "field": "src_host.keyword", "size": 50 },
      "aggs": {
        "by_user": {
          "terms": { "field": "src_user.keyword", "size": 10 }
        }
      }
    }
  },
  "size": 0
}
```

---

## Performance Guidelines

| Guideline                                | Reason                                          |
|------------------------------------------|-------------------------------------------------|
| Filter on `activity_type` first          | Reduces scan to a fraction of the index         |
| Filter on `vendor` / `product` early     | Further scopes to relevant log sources          |
| Avoid leading wildcards (`*value`)       | Full index scan — expensive                     |
| Use `dc()` not `values()` for counting   | `values()` returns all values — can be large    |
| Scope time window explicitly             | Unbounded queries will time out on large lakes  |
| Use `| head` during hunt iteration       | Avoid returning millions of rows while tuning   |
| Prefer `stats` over raw event return     | Summarised results are faster and more useful   |
| Avoid `transaction` on large result sets | Transaction grouping is memory-intensive        |
