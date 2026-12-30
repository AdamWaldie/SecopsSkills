---
author: Adam Waldie
name: powerquery
description: >
  Write syntactically correct, performant S1QLv2_PowerQuery queries for
  SentinelOne AI SIEM, with full field schemas for Windows Event Logs
  (Cribl and NativeS1 pipelines), Azure Platform / Entra ID (Cribl and
  NativeS1 pipelines), and Fortinet FortiGate firewalls. Use this skill
  whenever the user mentions PowerQuery, S1QL, SentinelOne queries, Event
  Search, STAR alert rules, detection rules, hunting queries, log analytics,
  Windows Event Logs on S1, Entra ID detections, Fortinet firewall rules,
  or is converting KQL to PowerQuery or debugging PowerQuery syntax errors.
  Also use when the user references specific Windows EventIDs, Azure
  SignInLogs/AuditLogs, or Fortinet forward logs in a SentinelOne context.
---

# SentinelOne S1QLv2_PowerQuery

This skill teaches you to write correct, performant PowerQuery for
SentinelOne AI SIEM. PowerQuery is the advanced query mode within Event
Search — it transforms, enriches, and manipulates event data using a
pipe-delimited command chain.

For full command syntax, function signatures, and proven patterns, see the
files in `references/`.

---

## Query Structure

Every query follows this shape:

```
filter-expression
| command
| command
```

- The first line is a **filter expression** that matches raw events.
- Each subsequent line begins with `|` and applies a command.
- To start a query with a command (no filter), use a bare leading pipe:
  `| group ct=count() by indicator.name`

---

## Commands (quick reference)

| Command | Purpose |
|---------|---------|
| `filter` | Match events; also usable mid-pipeline to narrow rows |
| `let` | Define new fields — adds to existing records |
| `parse` | Extract fields from text via format string or regex |
| `group` | Aggregate rows; creates entirely new records |
| `columns` | Select/rename output columns; creates entirely new records |
| `join` | Correlate rows across subqueries on shared keys |
| `union` | Stack rows from multiple subqueries |
| `sort` | Order output (`+` asc, `-` desc) |
| `limit` | Cap row count |
| `lookup` | Enrich from a config file lookup table |
| `dataset` | Import a lookup table as a queryable source |
| `savelookup` | Persist query output as a lookup table |
| `transpose` | Pivot a column |
| `compare` | Re-run the query shifted in time |

See `references/command-reference.md` for full syntax and examples.

---

## Expression Syntax

### Operators

```
+  -  *  /  %                   Arithmetic
<  <=  >  >=  ==  !=            Comparison
&&  ||  !   AND  OR  NOT        Boolean
? :                             Ternary (MUST surround : with spaces)
```

### String matching

```
field contains 'term'                          Case-insensitive substring
field contains ('term1', 'term2')              Multi-value OR
field contains:matchcase 'Term'                Case-sensitive
field matches 'regex'                          Regex (case-insensitive)
field matches:matchcase 'Regex'                Regex (case-sensitive)
field in ('exact1', 'exact2')                  Exact case-sensitive match
field in:anycase ('val1', 'val2')              Exact case-insensitive
```

Regex must be **double-escaped**: `field matches "\\d+"`.

### Shortcut fields

Shortcut fields (`#ip`, `#hash`, `#cmdline`, `#name`, etc.) work in filter
field names but **not** inside command expressions like `group by`.

---

## Type System

Four internal types: **boolean**, **64-bit float**, **UTF-8 string**, **null**.

- Arithmetic yields `NaN` unless both inputs are numbers, except `+` with
  a string does concatenation.
- Comparison on mixed types: result is undefined. Both-null = equal.
- Boolean coercion: `null`, `0`, and `""` are falsy. Everything else is truthy.
- `||` / `OR` returns the **first truthy value**, not just `true`/`false`.

### Casting

- `number()` — the **only** numeric cast function. `toNumber()`, `int()`,
  `toInt()` do not exist.
- `string()` — convert to string.
- `bool()` — convert to boolean.

---

## Critical Rules — Read These First

These are hard-won lessons from production use. Violating any of them
produces silent failures, wrong results, or query errors.

### 1. `join` must be the first command

No initial filter can precede a `join`. Each subquery must be fully
self-contained with its own filters.

```
// WRONG — filter before join
dataSource.name = 'Windows Event Logs'
| join a = (...), b = (...) on key

// CORRECT — filter inside each subquery
| join
    a = (dataSource.name = 'Windows Event Logs' EventID = 4624 | ...),
    b = (dataSource.name = 'Windows Event Logs' EventID = 4625 | ...)
    on TargetUserName
```

### 2. `not in` does not work in the initial filter

Use negated `in` inside `!()` instead:

```
// WRONG
field not in ('val1', 'val2')

// CORRECT — exact match exclusion
!(field in ('val1', 'val2'))
```

### 2b. `contains` is **substring** — use `in` for exact matching

`contains` performs **substring** matching. `field contains '22'` matches
`22`, `220`, `2200`, `5223`, `12234` — any value containing `22` as a
substring. This is a critical distinction when matching ports, Event IDs,
or other numeric-as-string fields.

```
// WRONG — matches port 5223, 2200, etc.
dst_endpoint.port contains ('22', '25', '88')

// CORRECT — exact match only
dst_endpoint.port in ('22', '25', '88')

// WRONG — excludes port 5223, 2500, etc.
!(dst_endpoint.port contains ('22', '25'))

// CORRECT — excludes only exact ports
!(dst_endpoint.port in ('22', '25'))
```

**Rule:** Use `in` for ports, Event IDs, and any field where you need
exact value matching. Use `contains` only when you genuinely want
substring matching (e.g. searching inside `Message` or `app_name`).

### 3. Use `filter` not `where` for post-`let` row filtering

There is no `where` command. After `let`, use `| filter`:

```
| let dur = number(duration)
| filter dur > 300
```

### 4. `group` and `columns` reset the field scope

After `group` or `columns`, only fields defined by that command exist.
Earlier fields are gone. Plan your `by` clause and output aliases
accordingly.

### 5. Field population varies by event type

Never assume a field is populated. Always validate against live data
before building filters on it. A field that exists in the schema may be
null for specific EventIDs or data sources.

### 6. `timebucket()` needs a field argument when no timestamp is in scope

```
// After a group or in a subquery context:
timebucket(time, '5m')      // explicit field
timebucket(timestamp, '1h') // explicit field
```

### 7. Ternary `:` must be space-padded

```
// WRONG — colon parsed as part of field name
field = x ? 'yes':'no'

// CORRECT
field = x ? 'yes' : 'no'
```

### 8. Numeric fields stored as strings

Many ingested fields (especially from third-party sources like Fortinet)
are strings even when they look numeric. Cast before comparing:

```
| let dur = number(duration)
| filter dur > 300
```

### 9. `extract_matches` returns arrays

The result is always an array. To use it in string operations like
`matches` or `contains`, convert first:

```
| let val = Message.extract_matches('pattern').to_string(",")
| filter val contains 'target'
```

### 10. Array bracket syntax `[0]` does not work

The S1 query parser does not support array index access via brackets.
Use array functions (`.get(0)`) in Event Search, or `parse` with a
JSON anchor in alert rules.

### 11. Never expose raw `timestamp` or `time` values as output fields

`timestamp` is nanoseconds (19-digit epoch). `time` is milliseconds
(13-digit epoch). Neither is human-readable — the analyst sees numbers
like `1775325379443820357` which are meaningless.

**For duration calculations:** use `oldest(time)` and `newest(time)` in
the `group` body, aliased with a `_` prefix to mark them as internal
(`_earliest_ms`, `_latest_ms`). Compute derived fields like
`scan_duration_seconds` or `seconds_per_target` from these, and expose
only the derived fields in the output.

```
// WRONG — analyst sees raw nanosecond epoch
| group first_seen = oldest(timestamp), last_seen = newest(timestamp) by key

// CORRECT — internal fields for math, derived fields for output
| group _earliest_ms = oldest(time), _latest_ms = newest(time) by key
| let scan_duration_seconds = (_latest_ms - _earliest_ms) / 1000
```

**For time bucketing:** `timebucket(time, '1h')` produces values the
S1 UI renders correctly as time windows — this is safe to expose.

**Cross-implementation note:** KQL `min(TimeGenerated)` produces
human-readable datetimes and can be exposed as `first_seen` /
`last_seen`. PowerQuery cannot match this — document the difference
in `technicalContext` and provide equivalent derived fields
(`scan_duration_seconds`) instead.

---

## STAR Alert Rule Constraints

PowerQuery alert rules (STAR rules) have restrictions beyond Event Search.
See `references/alert-rule-constraints.md` for the full list.

**Key rules:**
- `group` is **required** in every alert rule query.
- `queryend()`, `querystart()`, `queryspan()` are **blocked**.
- Array functions (`array_from_json`, `filter(func())`, `array_get()`)
  are **blocked**.
- `join` must use **named subqueries**: `| join a = (...), b = (...) on key`
- `parse`, `json_object_value()`, `estimate_distinct()`, `any()`,
  `newest()`, `oldest()`, `timebucket()` all work.

---

## Performance Guidelines

1. **Filter early** — push filters as high as possible, before `parse`,
   `group`, or `sort`.
2. **Filter inside subqueries** — in `join` and `union`, filter within
   each arm, not after.
3. **Minimise `group by` cardinality** — avoid high-cardinality fields.
   Group by path, not full URL.
4. **Defer `lookup` until after `group`** — runs once per group, not per
   raw event.
5. **Order `join` subqueries by size** — smallest result set first for
   `inner` and `left` joins.
6. **Use `top` for exploratory queries** — approximate counts over large
   windows, then refine with `group`.
7. **Use `estimate_distinct()` instead of `count(distinct ...)`** — there
   is no `count(distinct)` function.

### Memory Limits

| Limit | Value |
|-------|-------|
| Max output rows | 1.6 million |
| Max output size | 160 MB |
| Intermediate table (per node) | 100,000 rows |
| Default output without `limit` or `group` | 1,000 rows |
| Max `group by` key size | 65,000 bytes |

Use `nolimit` to raise the output cap to 3 GB when needed.

---

## KQL → PowerQuery Translation

| KQL | PowerQuery |
|-----|------------|
| `where field == 'val'` | `field = 'val'` (in filter) or `\| filter field = 'val'` |
| `has_any("a","b")` | `contains ('a', 'b')` |
| `extend NewField = expr` | `\| let NewField = expr` |
| `project f1, f2` | `\| columns f1, f2` |
| `summarize count() by f` | `\| group count() by f` |
| `summarize count() by bin(T, 5m)` | `\| group count() by timebucket(timestamp, "5m")` |
| `join kind=inner on field` | `\| join (subquery) on field` |
| `order by field desc` | `\| sort -field` |
| `tostring(field)` | `string(field)` |

---

## Data Source Schemas

This skill includes confirmed field schemas for four data sources. Load
the relevant schema reference file when working with that source.

| Data Source | Scope Filter | Schema File |
|-------------|-------------|-------------|
| Windows Event Logs (Cribl) | `dataSource.name = 'Windows Event Logs'` + `EventID` | `references/ref-schema-windows.md` |
| Windows Event Logs (NativeS1) | `dataSource.name = 'Windows Event Logs'` + `winEventLog.id` | `references/ref-schema-windows.md` |
| Azure Platform / Entra ID (Cribl) | `category = 'SignInLogs'` etc. | `references/ref-schema-azure.md` |
| Azure Platform / Entra ID (NativeS1) | `dataSource.name = 'Azure Platform'` + `metadata.log_name` | `references/ref-schema-azure.md` |
| Microsoft 365 (Cribl) | `dataSource.name = 'Microsoft O365 Graph Api'` + `Workload` | `references/ref-schema-m365.md` |
| Microsoft 365 (NativeS1) | `dataSource.name = 'Microsoft O365'` + `unmapped.Operation` | `references/ref-schema-m365.md` |
| Fortinet FortiGate | `dataSource.vendor = 'Fortinet'` + `metadata.log_name = 'forward'` | `references/ref-schema-fortinet.md` |

**Key principle:** Never assume a field is populated for a given event type.
Always validate against live data before building filters. The schema files
document confirmed field behaviour per event type — check them before
writing queries.

---

## Reference Files

### Language reference
- `references/command-reference.md` — full command syntax with examples
- `references/function-reference.md` — all functions by category
- `references/alert-rule-constraints.md` — STAR rule blocked/confirmed features
- `references/patterns.md` — proven query patterns and workarounds

### Data source schemas
- `references/ref-schema-windows.md` — Cribl + NativeS1 field mappings,
  per-EventID field behaviour, Message delimiter reference, AD detection patterns
- `references/ref-schema-azure.md` — Cribl + NativeS1 field mappings for
  Entra ID SignInLogs, AuditLogs, NonInteractiveUserSignInLogs; MicrosoftGraphActivityLogs NativeS1 scoping caveat
- `references/ref-schema-m365.md` — Cribl + NativeS1 field mappings for
  SharePoint Online, OneDrive for Business, Exchange Online; operation reference; NativeS1 field gaps
- `references/ref-schema-fortinet.md` — FortiGate OCSF-mapped fields, action values,
  interface role direction patterns, DNS log limitations
