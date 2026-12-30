# KQL Optimisation Reference

Extended optimisation patterns and antipatterns. Load this file when reviewing or optimising an existing query, or when writing any query involving joins, unions, or aggregation-heavy logic.

---

## Table of Contents

1. [Fundamental Rules](#fundamental-rules)
2. [String Matching](#string-matching)
3. [Joins](#joins)
4. [Aggregation](#aggregation)
5. [Dynamic Fields and Multi-Value Operations](#dynamic-fields-and-multi-value-operations)
6. [Time Windows](#time-windows)
7. [Antipatterns Reference](#antipatterns-reference)

---

## Fundamental Rules

These are non-negotiable. Apply them to every query.

**1. Filter on `TimeGenerated` first, always.**
KQL uses columnar storage partitioned by time. A `TimeGenerated` filter eliminates entire partitions before any row-level evaluation. Every query must open with a time filter.

```kql
// ✓ Correct
SecurityEvent
| where TimeGenerated > ago(1d)
| where EventID == 4688

// ✗ Wrong — missing time filter entirely
SecurityEvent
| where EventID == 4688
```

**2. Most selective filters early.**
After the time filter, put the filter that eliminates the most rows as close to the top as possible. Numeric equality is cheapest, then `has`, then `startswith`, then `=~`, then `contains`, then regex.

**3. Project early.**
Reduce row width before expensive operations. Drop columns you don't need before a join or summarise.

```kql
| project TimeGenerated, UserPrincipalName, IPAddress, ResultType
// ... then join
```

**4. Never use `search *` in production.**
`search *` queries every table in the workspace. Use it only for ad hoc exploration. Always specify a table name in production rules.

---

## String Matching

This is the single most common source of performance problems in KQL. Choose the right operator.

| Operator | Mechanism | Use When | Cost |
|---|---|---|---|
| `==` | Exact match, case-sensitive | Exact known value | Cheapest |
| `=~` | Exact match, case-insensitive | Exact known value, mixed case | Cheap |
| `has` | Whole-token match, uses index | Value is a whole word/token (e.g. hostname, username, domain) | Cheap |
| `has_any()` | Multi-value `has` | Matching any of several tokens | Cheap |
| `has_all()` | All tokens must be present | Multiple tokens required | Cheap |
| `startswith` | Prefix match | Known prefix | Moderate |
| `startswith_cs` | Case-sensitive prefix | Known prefix, case matters | Moderate |
| `contains` | Substring scan, no index | Substring in middle of field value | Expensive |
| `matches regex` | Full regex evaluation | Complex pattern, no alternative | Very expensive |

**Key rule: use `has` when the value you're matching is a whole token (separated by spaces, commas, semicolons, or other delimiters). Use `contains` only when you genuinely need substring matching and `has` won't work.**

```kql
// ✓ Correct — "powershell" is a whole token in ProcessName
| where ProcessName has "powershell"

// ✗ Wrong — contains is unnecessarily expensive here
| where ProcessName contains "powershell"

// ✓ Correct — substring needed, no whole-token boundary
| where CommandLine contains "-enc"

// ✓ Better — if you know the flag format
| where CommandLine has_any ("-enc", "-encodedcommand", "-e ")
```

**Avoid leading wildcards at all costs.** These force full column scans even when an index exists.

```kql
// ✗ Extremely expensive
| where CommandLine matches regex ".*powershell.*-enc.*"

// ✓ Much better
| where CommandLine has "powershell" and CommandLine has "-enc"
```

**`tolower()` for comparison is unnecessary — use `=~` or `has` instead.**

```kql
// ✗ Wrong — tolower() forces string evaluation on every row
| where tolower(UserPrincipalName) == "user@domain.com"

// ✓ Correct
| where UserPrincipalName =~ "user@domain.com"
```

---

## Joins

Joins are the highest-risk operation for performance problems.

**Always summarise or filter both sides before joining.**

```kql
// ✓ Correct — both sides pre-filtered and projected
let FailedLogons = SigninLogs
    | where TimeGenerated > ago(1h)
    | where ResultType != "0"
    | summarize FailCount = count() by UserPrincipalName, IPAddress
    | where FailCount > 10;
let SuccessfulLogons = SigninLogs
    | where TimeGenerated > ago(1h)
    | where ResultType == "0"
    | project UserPrincipalName, IPAddress, TimeGenerated;
SuccessfulLogons
| join kind=inner FailedLogons on UserPrincipalName

// ✗ Wrong — joining raw tables
SigninLogs
| join kind=inner SigninLogs on UserPrincipalName
```

**Put the smaller dataset on the left.** KQL loads the left side of a join into a hash table in memory. A smaller left side means less memory pressure and faster lookup.

**Join kind selection:**

| Kind | Behaviour | Use When |
|---|---|---|
| `inner` | Only rows matching on both sides | Standard correlated detection |
| `leftouter` | All left rows, matched right rows or null | Enrichment — keep all left rows |
| `leftanti` | Left rows with NO match on right | Allowlist exclusion — "show me what's NOT in the safe list" |
| `rightouter` | All right rows, matched left rows or null | Rare — usually restructure to leftouter |
| `fullouter` | All rows from both sides | Gap analysis |
| `innerunique` | Deduplicates left side on join key | Avoid unexpected row multiplication |

Default to `inner`. Explicitly state the join kind on every join — do not rely on the default.

**Watch for row explosion.** If the join key is not unique on both sides, the result is a Cartesian product of matching rows. Always check cardinality before joining.

```kql
// Cardinality check before committing to a join
TableA | summarize count() by JoinKey | where count_ > 1 | take 10
```

---

## Aggregation

**Use `summarize` to reduce cardinality before expensive operations.**

```kql
// ✓ Correct — summarise first, then evaluate
DeviceNetworkEvents
| where TimeGenerated > ago(1h)
| where RemotePort == 445
| summarize ConnectionCount = count(), Targets = make_set(RemoteIP, 50) by DeviceName, InitiatingProcessFileName
| where ConnectionCount > 20

// ✗ Wrong — evaluating on raw rows
DeviceNetworkEvents
| where TimeGenerated > ago(1h)
| where RemotePort == 445
| where count() > 20  // this doesn't work anyway — illustrating the intent is wrong
```

**`make_set` vs `make_list`:**
- `make_set` deduplicates — use when you want unique values
- `make_list` preserves all — use when order or frequency matters
- Both accept a size limit as a second argument — always set it to avoid unbounded output: `make_set(Field, 100)`

**`dcount` vs `count(distinct)`:**
`dcount` uses HyperLogLog estimation — fast and memory-efficient, ~2% error. For high-cardinality distinct counts in detection rules, `dcount` is preferred. Use `count(distinct Field)` only when exact counts are required.

---

## Dynamic Fields and Multi-Value Operations

**`mv-expand` for expanding array fields — prefer over string splitting.**

```kql
// ✓ Correct — expand dynamic array cleanly
DeviceProcessEvents
| where TimeGenerated > ago(1d)
| mv-expand ParsedArgs = todynamic(AdditionalFields)
| where ParsedArgs has "suspicious_value"

// ✗ Avoid — string splitting is fragile and expensive
| extend Args = split(ProcessCommandLine, " ")
| where Args[2] == "-enc"  // positional — breaks on any variation
```

**`parse` operator for structured strings:**

```kql
| parse CommandLine with * "-u " Username " " *
```

More reliable than `split` when the structure is known. Use `parse_json()` for JSON-formatted fields.

**`bag_keys` for schema discovery on dynamic fields** — useful but expensive on large datasets. Limit the time window when using it.

---

## Time Windows

**Detection rules:** default to `ago(1d)` unless the logic requires otherwise (e.g. a brute force rule might use `ago(1h)` to catch rapid-fire attempts).

**Hunting queries:** suggest a window based on the use case. Longer windows find persistence and slow-burn activity but increase cost significantly. Document the tradeoff.

**Bin alignment for time-based aggregation:**

```kql
| summarize Count = count() by bin(TimeGenerated, 1h), DeviceName
```

`bin()` aligns timestamps to regular intervals — essential for time-series detection and chart rendering. Always use `bin()` with `summarize` when grouping by time.

**Sliding window patterns (e.g. X events in Y minutes):**

```kql
// Threshold detection — N failed logons within a rolling window
SigninLogs
| where TimeGenerated > ago(1d)
| where ResultType != "0"
| summarize 
    FailCount = count(),
    FirstFail = min(TimeGenerated),
    LastFail = max(TimeGenerated)
  by UserPrincipalName, IPAddress, bin(TimeGenerated, 10m)
| where FailCount >= 10
```

---

## Antipatterns Reference

Quick reference for common KQL mistakes.

| Antipattern | Problem | Fix |
|---|---|---|
| No `TimeGenerated` filter | Full table scan | Always open with `\| where TimeGenerated > ago(...)` |
| `search *` | Scans all tables | Specify the table name |
| `contains` when `has` would work | No index use | Use `has` for whole-token matching |
| `tolower()` for comparison | Forces string eval on every row | Use `=~` or `has` |
| Leading wildcard regex | Full column scan | Restructure to `has` or `startswith` |
| Joining raw tables | Row explosion, memory pressure | Summarise/filter both sides first |
| Join without explicit `kind` | Relies on default (`innerunique`) — often unexpected | Always specify `kind` |
| `make_list` without size limit | Unbounded output | Use `make_list(Field, 100)` |
| `parse_json()` on every row unnecessarily | Expensive for large datasets | Filter rows before parsing |
| `extend` computed columns used immediately in another `extend` | Computed columns aren't available in the same `extend` | Use separate `extend` statements or `let` |
| Large `let` dataset joined repeatedly | Dataset re-evaluated on each reference | Materialise with `materialize()` when referenced more than once |

**`materialize()` for reused subqueries:**

```kql
let ExpensiveSet = materialize(
    SecurityEvent
    | where TimeGenerated > ago(7d)
    | where EventID == 4688
    | summarize count() by Computer, SubjectUserName
);
ExpensiveSet | where ...
ExpensiveSet | join ...
```

Use `materialize()` when the same `let` expression is referenced more than once in the query. Without it, the expression is evaluated independently each time it's referenced.
