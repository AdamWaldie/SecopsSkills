# LogScale QL Syntax Reference

Full operator, function, and pattern reference for LogScale QL as used in Falcon
Advanced Event Search and NG-SIEM. Applies to both Falcon console-hosted and
self-hosted LogScale / Humio deployments.

---

## Query Structure

LogScale queries are filter-first, then pipe-delimited transformation and aggregation.

```
[filter expression]
| command1(args)
| command2(args)
| ...
```

Filters run before the pipeline and use the index directly. Keep filters as selective
as possible before the first pipe to limit data volume entering the pipeline.

---

## Filter Expressions

### Matching operators

| Operator          | Syntax                            | Notes                                  |
|-------------------|-----------------------------------|----------------------------------------|
| Exact match       | `field = "value"`                 | Case-sensitive                         |
| Regex match       | `field = /pattern/`               | PCRE; append `i` for case-insensitive  |
| Not equals        | `field != "value"`                |                                        |
| Not regex         | `field != /pattern/`              |                                        |
| IN list           | `field in (values=["a","b","c"])` | Multi-value OR                         |
| NOT IN list       | `field not in (values=["a","b"])` |                                        |
| Wildcard          | `field = "val*"`                  | Avoid leading wildcards                |
| Exists            | `field = *`                       | Field is present and non-null          |
| Not exists        | `field != *`                      | Field is absent or null                |
| Greater than      | `field > 100`                     | Numeric comparison                     |
| Less than         | `field < 100`                     |                                        |
| Range             | `field >= 100 AND field <= 200`   | No dedicated range operator            |
| CIDR match        | `cidr(field, subnet="10.0.0.0/8")`| IP range match (function, not operator)|

### Boolean logic

```logscale
// AND — implicit when conditions are adjacent or explicit
#event_simpleName = ProcessRollup2 FileName = "powershell.exe"

// OR — explicit keyword
FileName = "powershell.exe" OR FileName = "cmd.exe"

// NOT — keyword or !
NOT FileName = "svchost.exe"
!FileName = "svchost.exe"

// Grouping
(FileName = "powershell.exe" OR FileName = "cmd.exe") AND ParentBaseFileName = "winword.exe"
```

### Tag fields

Tag fields (prefixed with `#`) are indexed metadata — always faster than field searches.
Filter on these first wherever possible.

Common tag fields:
- `#event_simpleName` — event type
- `#SubType` — event subtype
- `#repo` — repository name (self-hosted only)
- `#type` — log type

---

## Pipeline Commands

### `| groupBy()`

Aggregation — equivalent to `stats ... by` in other languages.

```logscale
| groupBy([ComputerName, UserName], function=count())
| groupBy([FileName], function=[count(as=exec_count), dc(ComputerName, as=host_count)])
| groupBy([DomainName], function=[count(), min(timestamp), max(timestamp)])
```

Available aggregate functions: `count()`, `sum()`, `avg()`, `min()`, `max()`,
`dc()` (distinct count), `collect()` (multi-value list), `stddev()`, `perc()`

### `| count()`

Simple count without grouping.

```logscale
| count()
| count(as=total_events)
```

### `| sort()`

Order results.

```logscale
| sort(_count, order=desc)
| sort(timestamp, order=asc)
| sort([host_count, _count], order=asc)
```

### `| table()`

Select and display specific fields.

```logscale
| table([timestamp, ComputerName, UserName, FileName, CommandLine], limit=200)
```

### `| select()`

Similar to table — select fields for output.

```logscale
| select([ComputerName, FileName, CommandLine])
```

### `| limit()` / `| head()` / `| tail()`

```logscale
| limit(100)
| head(50)
| tail(20)
```

### `| filter()`

Post-pipeline boolean filter.

```logscale
| filter(host_count < 3)
| filter(_count > 10 AND host_count < 5)
```

### `| eval()` / `| assign()`

Create or transform fields.

```logscale
| eval(is_encoded = if(CommandLine = /(-enc|-encodedcommand)/i, "yes", "no"))
| assign(total_bytes = bytes_in + bytes_out)
```

### `| rename()`

Rename fields.

```logscale
| rename([[ComputerName, hostname], [UserName, username]])
```

### `| regex()`

Apply regex extraction to a field.

```logscale
| regex("(?P<encoded_arg>-enc\s+(?P<payload>[A-Za-z0-9+/=]+))", field=CommandLine)
```

### `| replace()`

String replacement.

```logscale
| replace(/\\/, with="/", field=FilePath)
```

### `| split()`

Split a field into multiple values.

```logscale
| split(CommandLine, by=" ", as=args)
```

### `| join()`

Join two result sets.

```logscale
| join({
    #event_simpleName = NetworkConnectIP4
    | groupBy([ContextProcessId, RemoteIP, RemotePort])
  }, field=ContextProcessId, mode=inner)
```

### `| selfJoinFilter()`

Self-join for sequence or co-occurrence detection within a time window.

```logscale
| selfJoinFilter(field=ComputerName, where=[
    {FileName = "powershell.exe"},
    {#event_simpleName = NetworkConnectIP4}
  ], window=5min)
```

### `| timechart()`

Time-bucketed aggregation for trending.

```logscale
| timechart(span=1h, function=count(), by=FileName)
```

### `| rare()`

Surface low-frequency values.

```logscale
| rare([FileName], by=ComputerName, limit=10)
```

### `| top()`

Surface high-frequency values.

```logscale
| top([RemoteIP], by=ComputerName, limit=20)
```

### `| fieldset()`

Enumerate all field names present in result set. Useful for schema discovery.

```logscale
| fieldset()
```

### `| cidr()`

CIDR range match function.

```logscale
| cidr(RemoteIP, subnet="192.168.0.0/16", as=is_internal)
| filter(is_internal = false)
```

### `| format()`

Format field values.

```logscale
| format(field=timestamp, as=readable_time, format="%Y-%m-%d %H:%M:%S")
```

---

## Time Scoping

LogScale queries always run over a time range set in the UI or query parameter.
For NG-SIEM rules, the lookback window is configured in the rule scheduler.

In queries, reference `timestamp` for event time or use relative time in the UI
(`Last 24 hours`, `Last 7 days`, etc.).

For self-hosted LogScale, time can be filtered inline:

```logscale
#event_simpleName = ProcessRollup2
| timestamp > now() - 24h
| ...
```

---

## Performance Guidelines

| Guideline                                  | Reason                                          |
|--------------------------------------------|-------------------------------------------------|
| Filter `#event_simpleName` first           | Most selective tag — reduces scan dramatically  |
| Use `in (values=[...])` over multiple OR   | More efficient than chained OR conditions       |
| Avoid leading wildcards (`"*value"`)       | Forces full scan of field values                |
| Use `dc()` not `collect()` for cardinality | `collect()` materialises all values — expensive |
| Limit `collect()` with `limit=N`           | Prevents unbounded multi-value accumulation     |
| Use `head()` during query development      | Avoid full-range scans while iterating          |
| Prefer `groupBy()` over raw event return   | Aggregated results are faster and more useful   |
| Scope time window in UI before running     | Unbounded queries can scan entire retention     |

---

## Common Mistakes

| Mistake                             | Impact                                     | Fix                                           |
|-------------------------------------|--------------------------------------------|-----------------------------------------------|
| `ProcessName` instead of `FileName` | No results — wrong field name              | Use `FileName` in CrowdStrike events          |
| `ParentProcessName` instead of `ParentBaseFileName` | No results             | Use `ParentBaseFileName`                      |
| Missing `#event_simpleName` filter  | Scans all event types — slow and noisy     | Always scope to event type first              |
| Case-sensitive string match on names | Misses events with different casing       | Use `/pattern/i` regex or confirm casing      |
| Assuming `UserName` is populated    | Some system events lack user context       | Use `UserName = *` existence check first      |
| Integer comparison on string field  | No results or error                        | Check field type; use `_decimal` variants     |
