# PowerQuery STAR Alert Rule Constraints

STAR alert rules have restrictions beyond Event Search queries. These are
confirmed through live validation — violating them causes save failures
or silent incorrect behaviour.

---

## Alert Resource Limits

Stricter resource limits apply in STAR alert rules compared to Event Search.

| Limit | Value |
|-------|-------|
| Max table size (incl. intermediate tables from `group`) | 1,000 rows |
| `join` cardinality limit | 1,000 rows |
| Max RAM consumption (incl. intermediate tables) | 1 MB |

**Best practices:**
- Validate your query in Event Search before saving as an alert rule.
- Use a shorter time span if hitting limits.
- Apply `sort`, `limit`, and `filter` inside join/union subqueries to keep
  intermediate tables ≤ 1,000 rows.

---

## Blocked — causes save failure

| Feature | Error | Notes |
|---------|-------|-------|
| `queryend()` | `triggerExpression: 'queryend' is not supported` | Blocked everywhere in query |
| `querystart()` | Same as `queryend()` | Confirmed blocked |
| `queryspan()` | Assumed blocked (same family) | Avoid |
| `array_from_json()` | Validation failure | Array decomposition not permitted |
| `filter(func())` | Validation failure | Array filter function not permitted |
| `array_get()` | Validation failure | Array index access not permitted |
| `array_agg()` | Not confirmed but avoid | Array construction in group |
| `array_agg_distinct()` | Confirmed blocked | Array construction in group |
| No `group` command | `must include a 'group' command` | Every alert rule must aggregate |
| Unnamed `join` | `Unknown command join` | Must use named subqueries |

**Rule of thumb:** If a function references the query time window
(`queryend`, `querystart`, `queryspan`), it is blocked. All other
standard PowerQuery functions are confirmed working.

---

## Confirmed working in alert rules

| Feature | Notes |
|---------|-------|
| `join` with named subqueries | `\| join a = (...), b = (...) on field` |
| `left join` (anti-join) | `\| left join a = (...), b = (...) on f1, a.f2 = f3` |
| Multi-arm join (3+) | Confirmed with multiple named arms |
| `group` | Required — must be present |
| `filter` | Works post-join with `&&` and `\|\|` |
| `columns` | Works inside subqueries |
| `sort` | Works |
| `let` + `replace()` | Works for field extraction |
| `parse` | Works for regex extraction from blob fields |
| `json_object_value()` | Works for scalar blob field extraction |
| `union` | Works for multi-source detections |
| `timebucket()` | Works in `group by` |
| `estimate_distinct()` | Works |
| `newest()` / `oldest()` | Works inside `group` |
| `any()` | Works for string carry-through in `group` |
| `contains` | Works in filter expressions |
| `isempty()` | Works — e.g. `filter !isempty(field)` |
| `extract_matches()` | Works for regex string extraction |
| Nanosecond timestamp arithmetic | Works — e.g. `Ts1 >= Ts2 - 3600000000000` |

---

## Workaround Patterns

### Time-windowed correlation without queryend()/querystart()

Let both subqueries scan the full query window, then enforce the time
relationship via a post-join filter comparing timestamps:

```
| join
    recent = (
        ...
        | group SigninTs = newest(timestamp), ... by JoinKey
    ),
    historical = (
        ...
        | group EventTs = newest(timestamp), ... by JoinKey
    )
    on JoinKey
| filter SigninTs <= EventTs
      && SigninTs >= EventTs - 3600000000000
```

This is the **only** confirmed pattern for time-windowed correlation in
alert rules.

### JSON array fields without array functions

Array functions are blocked. Use `parse` with a JSON structure anchor:

```
| parse '"type":"User","userPrincipalName":"$UPN{regex=[^"]+}$"' from targetResources
| filter !isempty(UPN)
```

Field order in the JSON blob must be stable for this to work.

For scalar blob fields, use `json_object_value()`:

```
| let ActorUPN = json_object_value(json_object_value(initiatedBy, "user"), "userPrincipalName")
```

### String and boolean carry-through in group

Use `any()` for strings and `any(string())` for booleans:

```
| group
    IPAddress = any(ipAddress),
    IsManaged = any(string(deviceDetailIsManaged))
  by UserPrincipalName
```

### Alert rule pattern for JSON blob data sources

1. Use blob `contains` matching at the filter layer for array fields.
2. Use `json_object_value()` for scalar blob fields.
3. Use `parse` with a JSON anchor for string fields in arrays where
   surrounding field order is stable.
4. Accept that fields requiring full array decomposition cannot be
   surfaced in alert output — analyst retrieves from raw event post-alert.
5. Use `group` to aggregate by available identity fields.

---

## Subqueries in alert rules

Subqueries (the `field in (subquery)` pattern) are **not supported** by
the Summary service that backs alert rules, as inner query results are
not known at ingest time. Use `join` instead for alert rule correlation.
