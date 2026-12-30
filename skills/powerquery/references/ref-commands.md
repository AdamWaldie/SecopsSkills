# PowerQuery Command Reference

Complete syntax and behaviour for every PowerQuery command.

---

## filter

Match events. Used as the first line (initial filter) or mid-pipeline.

```
field = 'value'
field contains ('val1', 'val2')
!(field = 'value')
field matches "\\d+"
field in ('exact1', 'exact2')
field in:anycase ('val1', 'val2')
```

Mid-pipeline:

```
| filter field > 100 && otherField != 'excluded'
```

**Gotcha:** `not in` does not work in the initial filter. Use
`!(field contains ('val1', 'val2'))` instead. `in()` works for inclusion.

---

## let

Define new fields. Adds to existing records — all prior fields remain.

```
| let NewField = expression
| let A = number(duration), B = lower(username)
```

- Cannot be followed by `where` — use `| filter` instead.
- `let` cannot overwrite a field created by `parse` in the same query.
  Parse into a differently named field if post-parse transformation is needed.

---

## parse

Extract fields from text using a format string or regex.

```
| parse "format...$FieldName$...rest" from sourceField
| parse "$F{regex=\\w+\\.exe}$" from src.process.name
| parse "Agent-$id=identifier$" from endpoint.name
```

- Wrap extracted field names in `$...$`.
- Use `{regex=...}` for regex extraction. Double-escape regex elements.
- Type hints: `=digits` (numeric only), `=identifier` (alphanumeric).
- `$$` anchors to end of line. Literal `$` escaped as `$$` in format string.
- Field names may contain `.`, `_`, `-`.
- **Best practice:** filter before parsing to ensure format consistency.
- **Test pattern:** `| limit 1 | columns test="value" | parse "..." from test`

---

## group

Aggregate rows. Creates **entirely new records** — only fields defined in
the `group` command survive.

```
| group count() by endpoint.name
| group ct=count(), total=sum(bytes) by timebucket(timestamp, '1h')
| group EventCount=count(), User=any(username) by SourceIP
```

- `any(field)` carries a string field through the aggregation.
- `any(string(boolField))` for boolean carry-through.
- `newest(field)` / `oldest(field)` for timestamp-ordered picks.
- `estimate_distinct(field)` for approximate distinct counts.
- `count(condition)` counts rows where condition is true.
- Inline `where`: `sum(bytes where status >= 400)`.

**Gotcha:** After `group`, only the fields you define exist. If you need
a field in later commands, include it in `by` or as an aggregation output.

---

## columns

Select and rename output columns. Creates entirely new records.

```
| columns field1, field2
| columns DisplayName=src.process.name, IP=dst.ip.address
```

Use inside subqueries to control which fields enter a join.

---

## join

Correlate rows from multiple subqueries on shared keys.

```
| [inner | sql inner | left | sql left | outer | sql outer] join
    name1 = (subquery1),
    name2 = (subquery2)
    on keyField
    on name1.fieldA = name2.fieldB
```

**Critical rules:**
- `join` must be the **first command** — no initial filter before it.
- Each subquery must be fully self-contained.
- Default type is `inner` (first match only, unmatched rows removed).
- `sql inner` returns all matches, not just first.
- Max 10 subqueries for `inner`/`left`; max 2 for `sql inner`/`sql left`.
- All join types match on `null` (unlike standard SQL).

**Join types:**

| Type | Unmatched left rows | Right match behaviour |
|------|--------------------|-----------------------|
| `inner` | Removed | First match only |
| `sql inner` | Removed | All matches |
| `left` | Kept (nulls) | First match only |
| `sql left` | Kept (nulls) | All matches |
| `outer` | Kept (both sides) | First match only |
| `sql outer` | Kept (both sides) | All matches |

**Field naming:** After a named join, ambiguous fields need the subquery
prefix (`name1.field`). Alias fields to distinct names in `by` clauses to
avoid ambiguity.

**Nesting:** If nesting joins or unions, dotted field names cannot be
exported — rename with `columns` first.

---

## union

Combine rows from multiple subqueries into one table.

```
| union
    (filter1 | columns A, B, status=status_code),
    (filter2 | columns A, B, status=http_status)
```

- All columns from all subqueries are included. Missing columns → `null`.
- Alias differing field names to a common name for merging.
- Duplicates are preserved (unlike `or` filters).
- `group` after `union` aggregates across the combined dataset.

---

## sort

```
| sort field                    Ascending (default)
| sort -field                   Descending
| sort +field1, -field2         Mixed; ties broken by subsequent fields
```

---

## limit

```
| limit               10 rows (the command with no argument defaults to 10)
| limit 500           Explicit cap
| nolimit             Raise cap to 3 GB
```

Note: the overall query returns 1,000 rows by default when no `limit` or `group`
command is present. That is a different limit from `| limit` with no argument.

---

## nolimit

Raise the output cap to 3 GB. Can appear anywhere in the query — applies to
the entire query.

```
| nolimit
```

**Constraints:**
- Singularity Operations Center only
- Only **one** `nolimit` query runs at a time; additional queries are queued
- Results < 200 MB are shown in browser; ≥ 200 MB → S3 presigned URL is generated
- Do **not** use in Dashboard panels — causes loading errors

---

## lookup

Enrich query results from a config file table (≤ 400 KB).

```
| lookup enriched_col=table_col from tableName
    by keyField
    by keyField=:cidr ipField
    by keyField=:wildcard patternField
```

- First matching row only. No match → `null`.
- Tables stored at `/datatables/tableName` (JSON or `.csv`).
- CSV entries are always strings.
- Operators: `=`, `=:anycase`, `=:anyof`, `=:wildcard`, `=:cidr`.

---

## dataset

Import a lookup table as a queryable source.

```
| dataset 'config://datatables/tableName'
```

Use `| columns` to expose table columns for join `on` clauses.

---

## savelookup

Persist query output as a lookup table. Can be invoked multiple times in one
query to create separate tables.

```
| savelookup 'tableName'
| savelookup 'tableName.csv'         CSV format
| savelookup 'tableName', 'merge'    Merge (join if query has group, union if not)
| savelookup 'tableName', 'replace'  Replace only specified columns
| savelookup 'tableName', columns field1, field2
```

**Limits:** max 100,000 rows, max 1.5 MB per table. Arrays cannot be in the
saved output (the query may use arrays internally but the final result must be
scalar).

---

## transpose

Pivot a column into separate columns. **Must be the last command — cannot be
used inside a subquery.**

```
| transpose column
| transpose column on key1, key2, ...
| transpose column on key1, key2, ... limit NNN
| transpose column on key1, key2, ... with_totals
| transpose column on key1, key2, ... limit NNN with_totals
```

- `on` — key columns that become row identifiers (set explicitly for clarity)
- `limit NNN` — only transpose the NNN values with the highest aggregate; use
  `limit -NNN` for lowest
- `with_totals` — adds a `total` column summing across all transposed columns
- Creates a maximum of 100 new columns; if more unique values exist, the 100
  most frequent are used
- Multi-series line graphs require `transpose` — see Visualisation Patterns

---

## compare

Re-run the same query shifted in time, adding comparison columns alongside
original results. **Must be the last command. Only one timeshift per query.**

```
| compare [name =] timeshift('[+,-]<timespan>')
| compare [name =] timeshift([+,-]queryspan())
```

- Default direction is `-` (backwards) if `+`/`-` omitted
- Timespan shortcuts: `5w`, `5d`, `5h`, `5m`, `5s`
- `queryspan()` shifts by exactly the current query's duration (preceding period)
- `null` appears in comparison columns where no data existed in the shifted window
- **`queryspan()` is blocked in STAR alert rules**

```
| compare last_week = timeshift('1w')
| compare previous_period = timeshift(queryspan())
```

---

## top

Approximate aggregation for exploratory queries over large windows.

```
| top 10 ct=count() by endpoint.name
| top 4 s_est=sum(field) by groupKey
```

- Faster than `group` but approximate.
- Combine with `group` via `join` for exact results on a filtered set:

```
| sql join
    (| top 4 s_est=sum(val) by key),
    (| group s=sum(val) by key)
    on key
| columns key, s
```

---

## Subqueries (in filter)

Use a subquery in the initial filter for single-field matching:

```
user in (action='login' | columns user)
user in (action='login' | group 1 by user)
```

- Subquery must explicitly produce the filter column via `columns` or `group`.
- Cannot appear after `group`, `sort`, or `limit`.
- Empty subquery → outer query returns no results.
- For multi-field correlated matching, use `join` instead.
- Large result sets (> 5,000 unique values) automatically use bloom filters.
- **Not supported** by the Summary service.
