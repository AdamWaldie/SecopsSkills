# PowerQuery Proven Patterns

Copy-paste query patterns confirmed working in production. Each pattern
includes context on when to use it and what to watch out for.

---

## Basic Patterns

### Filter → aggregate → sort

```
dataSource.name = 'Windows Event Logs'
EventID = 4625
| group FailedLogons = count() by TargetUserName
| sort -FailedLogons
| limit 20
```

### Let → filter (post-computation filtering)

```
dataSource.name = 'Fortinet'
| let dur = number(duration)
| filter dur > 300
| group LongSessions = count() by src_endpoint.ip
```

No `where` command exists — always use `| filter` after `| let`.

### Time bucketing

```
EventID = 4624
| group LogonCount = count() by timebucket(timestamp, '1h'), LogonType
| sort +timebucket
```

When timestamp is not implicitly in scope (e.g. inside a subquery or
after a `group`), specify the field explicitly:
`timebucket(time, '5m')` or `timebucket(timestamp, '1h')`.

---

## Join Patterns

### Inner join — correlate two event types

```
| join
    logons = (
        dataSource.name = 'Windows Event Logs'
        EventID = 4624
        LogonType = '3'
        | group LogonCount = count(), LatestLogon = newest(timestamp)
            by TargetUserName
    ),
    failures = (
        dataSource.name = 'Windows Event Logs'
        EventID = 4625
        | group FailCount = count()
            by TargetUserName
    )
    on TargetUserName
| columns TargetUserName, LogonCount, FailCount, LatestLogon
```

**Remember:** `join` must be the first command. Each subquery is fully
self-contained with its own filters.

### Anti-join — find rows with no match

Use `left join` + `filter null`:

```
| left join
    recent = (
        ... | group RecentCount = count() by UserName
    ),
    baseline = (
        ... | group BaselineCount = count() by UserName
    )
    on UserName
| filter BaselineCount = null
```

`BaselineCount = null` means no matching row existed in the baseline arm.

### Multi-arm join (3+ subqueries)

```
| join
    events = (... | group ... by JoinKey),
    enrichment = (... | group ... by JoinKey),
    baseline = (... | group ... by JoinKey)
    on JoinKey
| filter ...
```

Up to 10 subqueries for `inner`/`left` joins.

### Time-windowed correlation (alert-rule safe)

`queryend()` and `querystart()` are blocked in alert rules. Use
post-join timestamp comparison instead:

```
| join
    source = (
        ... | group SourceTs = newest(timestamp), ... by Key
    ),
    target = (
        ... | group TargetTs = newest(timestamp), ... by Key
    )
    on Key
| filter TargetTs >= SourceTs
      && TargetTs <= SourceTs + 3600000000000
```

Nanosecond constants: 1h = `3_600_000_000_000`, 15m = `900_000_000_000`,
5m = `300_000_000_000`, 1m = `60_000_000_000`.

---

## Union Patterns

### Normalise field names across sources

```
| union
    (logfile='api_server' | columns operation, status = status_code),
    (logfile='frontend'   | columns operation, status = http_status)
| group count() by status
```

### Boolean consistency across union arms

Convert booleans to strings before `any()` in union arms to ensure
consistent typing:

```
| union
    (source1 | let flag = string(boolField) | columns key, flag),
    (source2 | let flag = string(boolField) | columns key, flag)
| group Flag = any(flag) by key
```

---

## Parse Patterns

### Extract from Message / XML blob

```
| let val = Message.extract_matches("FieldName:\\s+([^\\r\\n]+)")
| let valStr = val.to_string(",")
```

**Always** convert `extract_matches` output to string before using in
`matches` or `contains` — raw arrays silently fail.

### Parse with regex flag

```
| parse "Account Name:\\t$AcctName{regex=[^\\r\\n]+}$" from Message
```

Use `\\t` for tab delimiters, `\\s+` for variable whitespace. Validate
delimiter with `extract_matches` first — different event types and field
blocks use different delimiters.

### Parse JSON structure anchor (alert-rule safe)

When array functions are blocked, use `parse` with a stable JSON anchor:

```
| parse '"type":"User","userPrincipalName":"$UPN{regex=[^"]+}$"' from blobField
| filter !isempty(UPN)
```

### Extract filename from path

```
| parse ".*\\\\$filename{regex=[^\\\\]+}$$$" from tgt.file.path
```

---

## Lookup Patterns

### Enrich with lookup table

```
| lookup region=region from machineinfo
    by endpoint.name
```

### CIDR subnet matching

```
| lookup subnet_name=name from subnets.csv
    by subnet=:cidr src.ip.address
```

### Whitelist via dataset + left join

```
| left join
    events = (... | columns user, host, cmdline, time),
    whitelist = (
        | dataset 'config://datatables/whitelist.csv'
        | columns wl_user = user
    )
    on user = wl_user
| filter wl_user = null
```

### Whitelist via subquery exclusion

```
!(user in (| dataset 'config://datatables/whitelist.csv' | columns user))
```

Simpler but only works for single-field exclusion. For correlated
multi-field exclusion, use the join pattern.

---

## Exploratory / Cost-Reduction Patterns

### Top + group for exact results on a filtered set

```
| sql join
    (| top 4 s_est=sum(val) by key),
    (| group s=sum(val) by key)
    on key
| columns key, s
```

`top` identifies candidates cheaply; `group` computes exact values only
for those candidates.

### Frequency analysis

```
| group ct = count() by FieldName
| sort -ct
| limit 20
```

### Cardinality check

```
| group distinct_vals = estimate_distinct(FieldName)
```

---

## Debugging Patterns

### Confirm data is flowing

```
EventID = 4662 | limit 5
```

### Check field population

```
EventID = 4662
| limit 1
| columns SubjectUserName, ObjectName, IpAddress, Message
```

### Volume by category

```
EventID = 4662
| group ct = count() by Category
```

### Test parse pattern in isolation

```
| limit 1
| columns test = "Account Name:\tJOHN.DOE"
| parse "Account Name:\\t$Name{regex=[^\\r\\n]+}$" from test
```

### Determine delimiter before committing to parse

```
EventID = 5136
| let vals = Message.extract_matches("Account Name:\\s+([^\\r\\n]+)")
| limit 5
| columns vals, Message
```

### Add filters incrementally

Build the query one filter at a time, confirming each step returns rows
before adding the next. If a step returns zero rows, the new filter is
the problem — check field population or value format.

---

## KQL → PowerQuery Quick Translation

| KQL | PowerQuery |
|-----|------------|
| `where f == 'v'` | `f = 'v'` or `\| filter f = 'v'` |
| `where f has_any("a","b")` | `f contains ('a', 'b')` |
| `extend New = expr` | `\| let New = expr` |
| `project f1, f2` | `\| columns f1, f2` |
| `summarize count() by f` | `\| group count() by f` |
| `summarize count() by bin(T, 5m)` | `\| group count() by timebucket(timestamp, "5m")` |
| `join kind=inner on f` | `\| join (subquery) on f` |
| `order by f desc` | `\| sort -f` |
| `tostring(f)` | `string(f)` |
| `toint(f)` / `todouble(f)` | `number(f)` |
| `where T between (T1 .. T1+15m)` | `\| filter T >= T1 && T <= T1 + 900000000000` |
| `iff(cond, a, b)` | `cond ? a : b` (space around `:`) |
| `strcat(a, b)` | `a + b` (string concatenation via `+`) |

---

## Compare Patterns

### Spike detection — week-over-week

```
indicator.name = 'EventViewerTampering'
| group Count = count() by agent.uuid
| sort -Count
| compare last_week = timeshift('1w')
```

`null` in the comparison column means the agent had no data in the shifted
window (e.g. was offline). `compare` must be the last command — apply `sort`
before it.

### Time series comparison for graphing

```
indicator.name=* agent.uuid='<uuid>'
| group Count = count(), Distinct = estimate_distinct(indicator.name)
    by timestamp = timebucket('1d')
| compare last_week = timeshift('1w')
```

### Compare previous period of equal length

```
| group Count = count() by serverHost
| sort -Count
| compare previous_period = timeshift(queryspan())
```

**Note:** `queryspan()` is blocked in STAR alert rules — use this pattern in
Event Search only.

---

## Subquery Patterns

Subqueries run a query inside the initial filter to dynamically generate a
list of matching values. The inner query must explicitly produce the filter
column via `columns` or `group`.

### Basic — filter to users with prior activity

```
user in (threat_level < 4 | group 1 by user)
| group count() by action
```

`group 1 by field` is the lightweight idiom for extracting distinct values.

### Top-N pre-filter

```
user in (threat_level = 5 | top 3 count() by user)
| group num_events = count(), num_endpoints = estimate_distinct(endpoint) by user
```

### Boolean combination — include and exclude

```
(
  user in (action='process_start' | group 1 by user)
  OR user in (action='network_conn' | group 1 by user)
)
AND !(user in (role='service_account' | group 1 by user))
| group count() by user
```

### Nested subquery — traverse a relationship

```
user in (
  department in (alert_type='security_incident' | group 1 by department)
  | group 1 by user
)
| group count() by action
```

Use nesting when the relationship between the outer filter field and the
condition field is indirect (here: incident → department → user).

### When to use join instead of a subquery

| Use case | Approach |
|---|---|
| Single-field matching or exclusion | Subquery |
| Multi-field correlated matching (both fields must come from the same row) | `join` |

**Subqueries cannot appear after `group`, `sort`, or `limit`** — they are a
pre-filter mechanism. If you need to filter on a computed aggregation column,
use `join` instead.

Large subquery result sets (> 5,000 unique values) automatically use bloom
filters. Subqueries are **not supported** in STAR alert rules — use `join`.

---

## Visualisation Patterns

### Line chart — single series

Requires `group by timebucket()`. Alias the bucket as `timestamp` for
human-readable X-axis labels.

```
event.network.direction = 'OUTGOING'
| group count() by timestamp = timebucket('10m')
```

### Line chart — multiple series via transpose

Without `transpose`, only the last entity's values are plotted. Use `transpose`
to produce one column per series.

```
event.network.direction = 'OUTGOING'
| group count() by timestamp = timebucket('10m'), dst.ip.address
| transpose dst.ip.address on timestamp
```

### Pie / donut chart

Requires exactly **one text column** and **one numeric column**.

```
indicator.name = *
| group count() by indicator.name
```

### Stacked bar — time-based X-axis

Select **Time** for the X-axis in the UI.

```
src.process.tgtFileCreationCount = *
| group avg(src.process.tgtFileCreationCount), p95(src.process.tgtFileCreationCount)
    by timestamp = timebucket('10m')
```

### Stacked bar — grouped data (non-time X-axis)

Select **Grouped Data** for the X-axis in the UI. Use `columns` to control
which Y-axis values are plotted.

```
src.process.tgtFileCreationCount = *
| group avg = avg(src.process.tgtFileCreationCount),
         p95 = p95(src.process.tgtFileCreationCount)
    by src.process.name
| columns src.process.name, p95
```

> Selecting the wrong X-axis type produces an "Invalid Search" error.
