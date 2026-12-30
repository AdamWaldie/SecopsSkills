# PowerQuery Function Reference

All functions grouped by category. Functions marked ⚠️ are blocked in
STAR alert rules.

---

## Aggregation Functions (use with `group`)

| Function | Description |
|----------|-------------|
| `count()` | Count all rows |
| `count(condition)` | Count rows where condition is true |
| `sum(x)` | Sum of values |
| `avg(x)` | Mean of values |
| `min(x)` / `max(x)` | Min / max value |
| `median(x)` | Median (approximate) |
| `stddev(x)` | Standard deviation |
| `estimate_distinct(x)` | Approximate distinct count |
| `pct(NN, x)` | Nth percentile |
| `p10(x)` `p50(x)` `p90(x)` `p95(x)` `p99(x)` `p999(x)` | Shorthand percentiles |
| `any(x)` | Any value from the group (use for string carry-through) |
| `any_true(x)` | True if expression is true for any row |
| `all_true(x)` | True if expression is true for all rows |
| `first(x)` | First value (requires prior `sort`) |
| `last(x)` | Last value (requires prior `sort`) |
| `newest(x)` | Value with newest timestamp (cannot follow `group`/`sort`/`limit`) |
| `oldest(x)` | Value with oldest timestamp (cannot follow `group`/`sort`/`limit`) |
| `min_by(x, y)` | Value of `x` from row with smallest `y` |
| `max_by(x, y)` | Value of `x` from row with largest `y` |
| `array_agg(expr[, max])` | ⚠️ Collect values into array |
| `array_agg_distinct(expr[, max])` | ⚠️ Collect distinct values into array |

**Inline `where` clause:** Most aggregation functions support an inline
filter: `sum(bytes where status >= 400)`. For comma-delimited args,
`where` applies to the last argument.

---

## Row Aggregation Functions (non-grouped, per-row)

| Function | Description |
|----------|-------------|
| `running_sum(x)` | Cumulative sum |
| `running_count(x)` | Cumulative count |
| `overall_sum(x)` | Total sum across all rows |
| `overall_count(x)` | Total count across all rows |
| `overall_min(x)` / `overall_max(x)` / `overall_avg(x)` | Overall min/max/avg. Also: `overall_mean`, `overall_average`. |
| `percent_of_total(x)` | Expression as percentage of total |
| `running_percent(x)` | Running cumulative percentage |

---

## Numeric Functions

```
abs(x)    ceiling(x)    floor(x)    min(x,y)    max(x,y)
sqrt(x)   exp(x)        ln(x)       log(x)      log(x,y)    pow(x,y)
```

`log(x)` = base-10 logarithm. `log(x, y)` = logarithm of x in base y.

---

## String Functions

| Function | Description |
|----------|-------------|
| `len(s)` | String length |
| `lower(s)` / `upper(s)` | Case conversion |
| `ltrim(s)` / `rtrim(s)` / `trim(s)` | Whitespace trimming |
| `substr(s, start[, len])` | Substring extraction |
| `replace(s, find, replacement)` | String replacement |
| `isempty(s)` | True if null or empty string |
| `isblank(s)` | True if null, empty, or whitespace only |
| `format(fmt, v1, v2, ...)` | printf-style formatting (slow — use after `group`/`limit`) |
| `pad_version(s)` | Pad version string for correct sorting |

### Casting functions

| Function | Description |
|----------|-------------|
| `number(x)` | Convert to number — **the only numeric cast** |
| `string(x)` | Convert to string |
| `bool(x)` | Convert to boolean |

---

## JSON Functions

| Function | Description |
|----------|-------------|
| `json_object_value(blob, key)` | Extract scalar value from JSON blob field |

Nestable: `json_object_value(json_object_value(blob, "outer"), "inner")`

---

## Network Functions

```
net_ip(s)          net_ipv4(s)         net_ipv6(s)
net_ipsubnet(s)    net_private(s)
net_rfc1918(s)     net_rfc4193(s)
```

---

## URL Functions

All require a string input. Return `null` when a component is absent.

| Function | Returns |
|----------|---------|
| `net_url_scheme(s)` | Protocol (e.g. `https`) |
| `net_url_netloc(s)` | User and host |
| `net_url_subdomain(s)` | Subdomain portion of host |
| `net_url_domain(s)` | Registered domain (e.g. `sentinelone.com`) |
| `net_url_tld(s)` | Public suffix / top-level domain |
| `net_url_port(s)` | Explicit port number if present |
| `net_url_path(s)` | URL path |
| `net_url_query(s)` | Query string component |
| `net_url_fragment(s)` | Fragment portion |
| `net_url_userinfo(s)` | User info if present |
| `net_url_parts(s)` | Array of all components in order: protocol, user+host, subdomain, registered domain, TLD, port, path, query string, fragment, user info |

---

## Geolocation Functions

```
geo_ip_city(ip)            geo_ip_state(ip)          geo_ip_state_iso(ip)
geo_ip_country(ip)         geo_ip_country_iso(ip)    geo_ip_continent(ip)
geo_ip_continent_code(ip)  geo_is_point(lat, lon)    geo_distance(p1, p2)
geo_point_within_polygon(point, polygon)              geo_ip_location(ip)
```

---

## Timestamp Functions

| Function | Description |
|----------|-------------|
| `simpledateformat(ts, fmt)` | Format timestamp as string |
| `simpledateparse(s, fmt)` | Parse string to timestamp |
| `strftime(ts, fmt)` | C-style timestamp formatting — timestamp first, then pattern |
| `strptime(s, fmt)` | C-style timestamp parsing |

---

## Time Functions

| Function | Description |
|----------|-------------|
| `timebucket(field, interval)` | Bucket timestamps — e.g. `timebucket(timestamp, '5m')`. Interval can be `"days"`, `"hours"`, `"minutes"`, `"seconds"`, abbreviations like `"5m"`, a number 1–500 to divide query span equally, or `"auto"`. |
| `timebucket(interval)` | Shorthand for `timebucket(timestamp, interval)` |
| `timebucket()` | Shorthand for `timebucket(timestamp, "auto")` |
| `querystart()` | ⚠️ Start of query time window — **blocked in alert rules** |
| `queryend()` | ⚠️ End of query time window — **blocked in alert rules** |
| `queryspan()` | ⚠️ Duration of query time window — **blocked in alert rules** |

**Note:** Timestamps are nanoseconds. 1 hour = `3_600_000_000_000` ns.
1 minute = `60_000_000_000` ns.

---

## Array Functions

> **⚠️ Beta:** Array functions work in Event Search PowerQueries only.
> They are **blocked in STAR alert rules**.

### Creating arrays

| Function | Description |
|----------|-------------|
| `array(x, y, z, ...)` | Create array (up to 50 values). Static — no chaining. |
| `array_from_json(s)` | ⚠️ Parse JSON string to array. Static. Max 1 MB return. |
| `array_to_json(arr)` | Convert array to JSON string. Static — e.g. `array_to_json(array(1,2,3))` → `"[1,2,3]"` |
| `extract_matches(regex)` | Array of all regex matches. Case-insensitive. |
| `extract_matches_matchcase(regex)` | Case-sensitive regex matches. |
| `split(pattern)` | Split string into array on delimiter. Case-insensitive. |
| `split_matchcase(pattern)` | Case-sensitive split. |

### Operating on arrays (method chaining with `.`)

| Function | Description |
|----------|-------------|
| `.concat(arr)` | Append elements |
| `.distinct()` | Unique values |
| `.expand()` | Each element becomes a separate row |
| `.filter(func(x) -> expr)` | ⚠️ Keep elements where expr is true |
| `.intersect(arr)` | Keep only elements present in `arr` |
| `.map(func(x) -> expr)` | Transform each element |
| `.set(index, value)` | Replace element at index |
| `.slice(from[, to])` | Subarray |
| `.sort()` | Sort elements ascending (UTF-8 byte order, case-sensitive) |
| `.sort_desc()` | Sort elements descending |
| `.zip(arr, func(x,y) -> expr)` | Pairwise operation |

### Array to scalar

| Function | Description |
|----------|-------------|
| `.contains(value)` | True if any element equals value (case-sensitive) |
| `.get(index)` | Element at index (negative = from end; null if OOB) |
| `.len()` | Element count |
| `.match_any(func(x) -> expr)` | True if any element matches |
| `.match_all(func(x) -> expr)` | True if all elements match |
| `.max()` / `.min()` / `.mean()` / `.median()` / `.sum()` | Numeric aggregation |
| `.reduce(init, func(acc, x) -> expr)` | Fold/reduce |
| `.to_string()` / `.to_string(delim)` | Join elements into string |

**Key constraints:**
- First element is index `0`. Negative index counts from end.
- `func` syntax: `func(ARGUMENTS) -> EXPRESSION`
- Nested `func` (a func inside a func) is not supported.
- Max array size: 8 MB.
- `NaN` returned from numeric functions if any non-numeric values present.

---

## Format Specifiers (for `format()`)

| Specifier | Description |
|-----------|-------------|
| `%d` | Integer (rounds floats) |
| `%f` | Float (default 6 decimal places) |
| `%s` | String |
| `%%` | Literal `%` |

Flags: `-` left-justify, `+` show sign, `0` zero-pad, `,` comma-separate,
`(` parentheses for negatives. Width and precision as integers.
