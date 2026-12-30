---
author: Adam Waldie
name: "exabeam-data-access"
description: "Read-only Exabeam New-Scale hunting via the Search API: token, events search contract, EQL filter grammar, aggregation, Threat Center cases/alerts, rule state. Use for any Exabeam hunt, IOC sweep, new tenant or odd zero rows."
---

# Read-only access to Exabeam New-Scale

This skill sets up a working, read-only connection to an Exabeam New-Scale
tenant and stops the answers being read wrong. The API is small. The filter
grammar isn't, and several of its mistakes come back as HTTP 200 with zero
rows, which reads exactly like "nothing happened".

Pairs with `exabeam-log-sources`, which runs the per-tenant discovery pass and
holds the field map. Load both before a hunt: this one says how to ask, that
one says what the answer means. Query and detection content for the Search
app and correlation rules still belongs to `exabeam-engineer`, but its
pipeline syntax (`| stats`, `| where`, `| transaction`) does not run through
this API, and several of its field names (`process_args`, `dest_process`,
`raw_log`, `@timestamp`) don't exist in New-Scale. They fail with "Field X is
unknown".

Sourcing: everything marked field-confirmed was measured against a live UK
MSSP customer tenant in November 2026. Where a tenant disagrees with this
file, trust the tenant, record it in the case `environment.md`, and correct
this file if a second tenant agrees.

## 1. Safety rules

One API key reaches one tenant. The token is bound to it, and its claims name
it (`ecp/sub_code`, plus the regional audience). Before the first query of a
case, run `whoami`, confirm the sub-code belongs to the customer you're
working, and put it in the case `.env` as `EXA_EXPECT_TENANT`. The client then
refuses to run against any other tenant, which is what stops a pasted key from
the wrong customer turning into a confidentiality incident.

Keys are often issued with far more than search. Field-confirmed: a key
created for hunting carried `correlation-rules:manage`,
`detection:rules:manage`, `logstream:manage`, `cloud-collectors:manage`,
`site-collectors:manage`, `threat-center:manage` and
`entity-management:manage` alongside `search:query`. `whoami` prints the
permission list and flags every `:manage` right. Ask the tenant admin for a key
scoped to `search:query`, plus whatever Threat Center view right your case and
alert searches need, and hunt with that. Until then the client's allowlist is
the only thing keeping a hunt read-only: token exchange, three search POSTs
and one GET. Don't add calls to it, and don't call any other Exabeam endpoint
by hand from a hunting session. Rule edits, collector changes, case updates
and context-table writes belong to whoever owns the response.

Never print the secret or a token. Not into chat, a case log, a commit or a
report. The key secret is shown once at creation; if it reaches a transcript,
treat it as exposed, delete the key in Settings > API Keys and issue a new
one. The token lasts four hours and the client never writes it to disk.

Attribute searches to the analyst who asked for them. Exabeam audits key
activity under the key's name (product `Audit Log`), so name keys after the
person who owns them.

A useful opening instruction:

> You have read-only Exabeam access through exa_client.py. Run whoami first and
> confirm tenant <SUB_CODE> before any query. Never call endpoints outside the
> client's allowlist. Never print the secret or the token. Validate every
> negative with a control and a coverage check.

## 2. Credentials and region

The case `.env` holds four values. Load it into the shell, never into the
prompt:

```bash
set -a; . ./00_case/.env; set +a
```

| Variable | What it is |
|---|---|
| `EXA_API_BASE` | `https://api.<region>.exabeam.cloud`. The region is the second label of the tenant's UI host: `https://acme.uk.exabeam.cloud` means `https://api.uk.exabeam.cloud`. |
| `EXA_CLIENT_ID` | The API key ID (Settings > API Keys). |
| `EXA_CLIENT_SECRET` | The key secret. |
| `EXA_EXPECT_TENANT` | The tenant sub-code from `whoami`. |

A wrong region fails loudly at the token step, so that one is cheap to find.

## 3. The wire contract

```
POST https://api.<region>.exabeam.cloud/auth/v1/token
Content-Type: application/json
{"client_id": "...", "client_secret": "...", "grant_type": "client_credentials"}
  -> {"access_token": "...", "token_type": "Bearer", "expires_in": 14400}

POST https://api.<region>.exabeam.cloud/search/v2/events
Authorization: Bearer <token>
Content-Type: application/json
{
  "filter":    "<EQL filter, may be empty>",
  "fields":    ["*"] or ["product", "count(*) as n", ...],
  "startTime": "2026-11-20T00:00:00Z",
  "endTime":   "2026-11-20T12:00:00Z",
  "groupBy":   ["product"],
  "orderBy":   ["count(*) DESC"],
  "limit":     3000,
  "distinct":  false
}
  -> {"rows": [...], "totalRows": N, "customerQueryId": "...", "storageType": "BIGQUERY", ...}
```

Field-confirmed, in order of how badly each one misleads:

Times must be ISO-8601 with a zone. Epoch milliseconds, as integers or
strings, return HTTP 200 and zero rows. A naive ISO string or a bare date
gets a 400, which at least is loud. `Z` and explicit offsets (`+01:00`) both
work.

`totalRows` is the number of rows returned, not the number that matched. A
query capped at `limit` reports `totalRows == limit` and nothing says it was
cut. If rows equal the limit, assume truncation.

With no `orderBy` you get an arbitrary slice, not the newest events. A
`limit 5` over 24 hours came back with events from one random minute. Order
explicitly (`"approxLogTime DESC"`) whenever the slice matters.

Null fields are dropped from each row. A missing key means null, so a client
that indexes `row["user"]` crashes or, worse, treats absence as a blank match.

The window applies to `approxLogTime`, the event time, and can't exceed 90
days per query (400: "Time range cannot be greater than 90 days"). Slice
longer windows. `ingest_time` can't be filtered on at all.

Timestamps come back in mixed units. `approxLogTime`, `ingest_time`,
`collector_timestamp` and `raw_log_time` are epoch microseconds. `time` is
epoch milliseconds in a raw row and an ISO string inside `min()` or `max()`.

`limit` defaults to 3000. 200,000 was accepted and returned in under four
seconds. Aggregates over 24 hours took two to three seconds; a `count(*)`
over 90 days across roughly 8 billion events took about 35.

## 4. The filter grammar (EQL)

The filter is a subset of Lucene with Exabeam operators. Field-confirmed
behaviour:

| You write | What happens |
|---|---|
| `vendor:"Check Point"` or `vendor="Check Point"` | Token match, case-insensitive. Not equality. |
| `vendor:"Point"` | Matches "Check Point". Tokens split on spaces, `_`, `-` and other punctuation. |
| `user:"ad"` | Matches `svc_ad`, `ad_sync` and any other account with an `ad` token. |
| `vendor=="Check Point"` | Exact and case-sensitive. `vendor=="check point"` returns zero. |
| `vendor:Check` | 400: values must be double-quoted. |
| `vendor:Check*` | 200, zero rows. Unquoted wildcards fail silently. |
| `vendor:"Check*"` | Wildcard, works. So do `WLD("...")` (case-sensitive) and `WLDi("...")`. |
| `vendor:/check.*/` | 200, zero rows, even `/.*/`. Lucene regex isn't supported and doesn't error. |
| `vendor:RGX("^Check")` | RE2 regex, case-sensitive. `RGXi("...")` is case-insensitive. |
| `src_ip:RGX("^10\.1\.")` | Works with one backslash in the filter string. A doubled backslash (easy to get when building JSON in Python or PowerShell) matches a literal backslash and returns zero. |
| `vendor:"*"` or `NOT vendor:null` | Field is populated. |
| `NOT vendor:"*"` or `vendor:null` | Field is null. |
| `vendor:*` (unquoted) | Matched one event. Never use it as an existence test. |
| `_exists_:vendor` | 400: unknown field. |
| `dest_port:443` | Numeric fields take unquoted values. `dest_port:"443"` is a 400. |
| `dest_port:[1 TO 1024]`, `dest_port > 1024` | Ranges and comparisons work on numbers. |
| `dest_port:80 OR dest_port:443` | Works. `dest_port IN (80,443)` and `dest_port:(80 OR 443)` are 400s. |
| `src_ip:"10.1.2.3"` | Exact on IP-typed fields. |
| `src_ip:"10.1.2.0/24"` | 400: CIDR is rejected. |
| `src_ip:[10.1.2.0 TO 10.1.2.255]` | Address range. This is how you express a subnet. |
| `src_ip:"10.1.2.*"` | Wildcard on an IP works and is a substring match: `"*14.0.*"` also matches `10.14.0.x` and `172.14.0.x`. Prefer ranges. |
| `"vsan-health-main"` | Free text over the raw log, quoted. Reaches unparsed events that no field filter can. |
| `vsan-health-main` | 400 for anything with punctuation, and unquoted free text over an IP gave a different count from the quoted form. Always quote free text. |
| `c_<name>:"..."` | Custom parser fields carry a `c_` prefix. |

Two habits cover most of this. Use `==` when you mean "is", and `:` only when
you want token matching. Quote every string value, and use `RGX` or a range
instead of anything that looks like a regex or a CIDR.

The client lints for the silent-zero patterns (unquoted wildcard, `/regex/`,
CIDR, doubled backslash in `RGX`) and refuses to send them.

## 5. Aggregation

Aggregates go in `fields`, with `groupBy` and `orderBy` as separate arrays.
Field-confirmed:

| Works | Doesn't |
|---|---|
| `count(*)`, `count(field)` (non-null count), `count(distinct field)` | `dc()`, `COUNT_DISTINCT()`, `APPROX_COUNT_DISTINCT()` |
| `min()`, `max()`, `sum()`, `avg()` | `values()`, `array_agg()`, `countif()` |
| `count(*) as n` (alias in `fields`) | Ordering by the alias: `orderBy ["n DESC"]` is a 400 |
| `orderBy ["count(*) DESC"]` (repeat the expression) | Arithmetic: `max(ingest_time - approxLogTime)` is a 400 |
| `"distinct": true` for distinct rows | Time bucketing: `DATE()`, `TIMESTAMP_TRUNC()`, `BUCKET()` are all 400s |

An aggregate without an alias comes back under BigQuery's column name `f0_`,
and you can't order by that either. Alias every aggregate, and order by the
repeated expression.

`count(field)` against `count(*)` grouped by `product` is the cheapest
population check there is, and it's what `exabeam-log-sources` uses for
discovery. With no time bucketing, a daily coverage series is one query per
day; the client's `coverage` command runs them in parallel.

## 6. Threat Center and detections

Cases and alerts have their own search endpoints with the same body shape:

```
POST /threat-center/v1/search/cases
POST /threat-center/v1/search/alerts
{"fields": ["*"], "filter": "stage:\"NEW\"", "startTime": "...Z", "endTime": "...Z", "limit": 500}
```

Field-confirmed differences from event search. The window is on case
creation time; a one-day window returned cases whose `approxLogTime` was two
days old. Field names are camelCase (`caseNumber`, `srcIp`, `riskScore`,
`useCases`, `mitres`). Aggregates aren't accepted (400 "Invalid data"), so
count locally. `priority:"HIGH"` works but `priority=="HIGH"` is a 400,
because priority is stored as a number and only the token form maps the label.

`GET /correlation-rules/v2/rules` lists every correlation rule with
`enabled`, `testMode`, `autoDisabled`, `timesTriggered` and `lastTriggeredAt`.
That answers "is there a rule for this, and has it fired" without reading
events. In event search, rule triggers appear as products `Correlation Rule`
and `NG Analytics` (vendor `Exabeam`), and key and admin activity as product
`Audit Log`.

Context tables (`/context-management/v1/tables`) need
`context-management:view`, which hunting keys often lack. The 403 names the
missing permission.

## 7. Proving the pipe

Run these three before trusting anything:

```bash
python3 exa_client.py whoami
python3 exa_client.py inventory --hours 1
python3 exa_client.py search 'vendor=="Microsoft"' --hours 1 --fields "product,count(*) as n" --group product --order "count(*) DESC" --limit 50
```

`whoami` must show the expected tenant. `inventory` should list sources you
recognise for this customer, each with a `last_event` in the last few minutes.
If the product list looks like a different customer, stop.

Then hand over to `exabeam-log-sources` section 0 for the full discovery
pass.

## 8. Traps that produce wrong answers rather than errors

Zero rows is not evidence of absence. Before recording a negative, prove the
filter returns a known-present value (the control) and prove the source
covered the window (the coverage check in `exabeam-log-sources` section 1).
Most of the grammar traps in section 4 return a clean zero.

Token matching inflates counts. `user:"svc"` returns every account with an
`svc` token. A hunt for one machine account by `:` on its site prefix
reported 125,577 logons where the exact account had 76,429. Use `==` for
identities and hosts, and when you do want token matching, group by the field
to see what matched.

The last hours of cloud data are always incomplete. Field-confirmed ingest
lag, median and worst seen, sampled from a window that ended two hours
earlier: Microsoft 365 about 30 and 58 minutes, Qualys 33 and 61, Exchange 8
and 56, Copilot 7 and 52, Entra audit 6 and 16, Entra sign-ins 3 and 24,
Defender 3 and 14, Windows Security under 2. Check Point normally lands
inside a minute and still had a two-hour tail. Rerun a recent-window query
later before calling it complete, or end the window back with `--ago`.
Measure lag on events old enough to have arrived: the same Microsoft 365
measurement taken on an unordered pull of the newest events came out at
half the real median.

Sparse residue sits outside retention. Field-confirmed: full retention began
in early June, but a few hundred thousand events dated back to the previous
November were still searchable, against roughly 90 million a day now. A
search over an April window returned hits and looked covered. It wasn't.
Check daily volume, not presence.

Results without an order are not a sample of anything. Don't compute rates,
"first seen" or "most recent" from an unordered, limited pull.

## 9. Framing a hunt request

> Query Exabeam through exa_client.py for tenant <SUB_CODE>. Run the
> exabeam-log-sources discovery pass first if there is no environment.md for
> this customer. Use == for identities and hosts. Before any negative, show
> the control query and a daily coverage series for the source. Before
> calling anything malicious, base-rate it across the estate. Flag any result
> where rows equal the limit.

## 10. Tools

### .env template

```
# <Customer> Exabeam case credentials. Never paste the secret into chat, notes or logs.
# Load with:  set -a; . ./00_case/.env; set +a
EXA_API_BASE=https://api.<region>.exabeam.cloud
EXA_CLIENT_ID=
EXA_CLIENT_SECRET=
EXA_EXPECT_TENANT=
```

Add `00_case/.env` to `.gitignore` before the first commit of a case folder.

### exa_client.py

Standard library only, Python 3.9 or later. Save it into the case `tools/`
folder. Subcommands: `whoami`, `search`, `inventory`, `population`,
`coverage`, `cases`, `alerts`, `rules`. Status, row counts and warnings go to
stderr; `--json` puts rows on stdout for local aggregation. `--ago N` ends the
window N hours back so late cloud events have landed. `coverage` shows
progress as it works through the days.

```python
#!/usr/bin/env python3
"""Read-only Exabeam New-Scale search client. Standard library only.

READ-ONLY BY CONSTRUCTION. The only calls this client can make are the token
exchange, the three search POSTs and the correlation-rule GET listed in
ALLOWED. API keys are often issued with manage rights (rules, collectors,
Threat Center); this client must not be extended to use them.

Wire contract, verified live (November 2026):
  POST {base}/auth/v1/token                 client_credentials, JSON body, 4h Bearer token
  POST {base}/search/v2/events              filter + fields + startTime/endTime (+ groupBy, orderBy, limit, distinct)
  startTime/endTime are ISO-8601 WITH a zone ("Z" or +01:00). Epoch ms returns HTTP 200 and zero rows.
  Window is on approxLogTime (event time) and may not exceed 90 days.
  Results are under "rows". totalRows is the number RETURNED, not the number matched.
  Null fields are dropped from each row: a missing key means null.

Environment (load from the case .env, never echo):
  EXA_API_BASE       e.g. https://api.uk.exabeam.cloud
  EXA_CLIENT_ID      API key ID
  EXA_CLIENT_SECRET  API key secret
  EXA_EXPECT_TENANT  optional: the tenant sub-code this case belongs to; the client refuses to run if the token says otherwise

Usage:
  exa_client.py whoami
  exa_client.py search  '<filter>' [--hours 24 [--ago 2] | --start ISO --end ISO] [--fields a,b] [--group a,b] [--order "count(*) DESC"] [--limit N] [--json]
  exa_client.py inventory [--hours 24]
  exa_client.py population '<filter>' --fields user,src_ip,... [--group product] [--hours 24]
  exa_client.py coverage '<filter>' --days 30 [--group product] [--workers 6]
  exa_client.py cases  '<filter>' [--days 7] [--limit N] [--json]
  exa_client.py alerts '<filter>' [--days 7] [--limit N] [--json]
  exa_client.py rules [--json]
"""

import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone

ALLOWED = {
    ("POST", "/search/v2/events"),
    ("POST", "/threat-center/v1/search/cases"),
    ("POST", "/threat-center/v1/search/alerts"),
    ("GET", "/correlation-rules/v2/rules"),
}
MAX_WINDOW = timedelta(days=90)
_TOKEN = {}


def _env(name):
    value = os.environ.get(name)
    if not value:
        sys.exit(f"error: environment variable {name} is not set")
    return value


def _base():
    return _env("EXA_API_BASE").rstrip("/")


def iso(t):
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_time(s):
    """Accept ISO-8601 with a zone only. A naive timestamp is refused rather than guessed."""
    t = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if t.tzinfo is None:
        sys.exit(f"error: time '{s}' has no zone. Add Z or an offset.")
    return t


def token():
    if _TOKEN.get("exp", 0) > time.time() + 120:
        return _TOKEN["value"]
    body = json.dumps({"client_id": _env("EXA_CLIENT_ID"),
                       "client_secret": _env("EXA_CLIENT_SECRET"),
                       "grant_type": "client_credentials"}).encode()
    req = urllib.request.Request(f"{_base()}/auth/v1/token", data=body, method="POST",
                                 headers={"Content-Type": "application/json", "Accept": "application/json"})
    try:
        d = json.loads(urllib.request.urlopen(req, timeout=30).read())
    except urllib.error.HTTPError as exc:
        sys.exit(f"token request failed: HTTP {exc.code}. Check the key, and that EXA_API_BASE is this tenant's region.")
    _TOKEN.update(value=d["access_token"], exp=time.time() + int(d.get("expires_in", 3600)))
    return _TOKEN["value"]


def claims():
    part = token().split(".")[1]
    part += "=" * (-len(part) % 4)
    return json.loads(base64.urlsafe_b64decode(part))


def check_tenant():
    c = claims()
    expected = os.environ.get("EXA_EXPECT_TENANT")
    if expected and c.get("ecp/sub_code") != expected:
        sys.exit(f"REFUSING: token is for tenant {c.get('ecp/sub_code')}, case expects {expected}.")
    return c


def call(method, path, body=None, timeout=600):
    if (method, path) not in ALLOWED:
        sys.exit(f"refused: {method} {path} is not on the read-only allowlist")
    req = urllib.request.Request(
        f"{_base()}{path}", data=json.dumps(body).encode() if body is not None else None, method=method,
        headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json", "Accept": "application/json"})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=timeout).read() or b"null")
    except urllib.error.HTTPError as exc:
        detail = exc.read()[:600].decode(errors="replace")
        sys.exit(f"HTTP {exc.code}: {detail}")


LINT = [
    (re.compile(r'\w:/[^"]'), "error", "field:/regex/ returns zero rows silently. Use field:RGX(\"...\") or RGXi(\"...\")."),
    (re.compile(r'\w:[A-Za-z0-9_.-]*\*'), "error", "unquoted wildcard (field:abc*) returns zero rows silently. Quote it: field:\"abc*\"."),
    (re.compile(r'RGXi?\("[^"]*\\\\'), "warn", "doubled backslash inside RGX. The filter string needs ONE backslash (\\.); a doubled one matches a literal backslash and returns zero."),
    (re.compile(r'/\d{1,2}"'), "error", "CIDR is rejected on IP fields. Use a range: src_ip:[10.1.2.0 TO 10.1.2.255]."),
]


def lint(filt):
    fatal = False
    for pattern, level, msg in LINT:
        if pattern.search(filt or ""):
            sys.stderr.write(f"lint {level}: {msg}\n")
            fatal |= level == "error"
    if fatal and not os.environ.get("EXA_LINT_OFF"):
        sys.exit("refused by lint. Fix the filter, or set EXA_LINT_OFF=1 if you are sure.")


def is_aggregate(fields):
    return any("(" in f for f in fields)


def search(filt, start, end, fields=("*",), group=(), order=(), limit=3000, distinct=False):
    lint(filt)
    if end - start > MAX_WINDOW:
        if is_aggregate(fields):
            sys.exit("error: aggregate over more than 90 days. Run one query per slice and combine counts yourself.")
        rows, cursor = [], start
        while cursor < end and len(rows) < limit:
            stop = min(cursor + MAX_WINDOW, end)
            sys.stderr.write(f"  slice {iso(cursor)} .. {iso(stop)}\n")
            rows += search(filt, cursor, stop, fields, group, order, limit - len(rows), distinct)
            cursor = stop
        return rows
    body = {"filter": filt, "fields": list(fields), "startTime": iso(start), "endTime": iso(end), "limit": limit}
    if group:
        body["groupBy"] = list(group)
    if order:
        body["orderBy"] = list(order)
    if distinct:
        body["distinct"] = True
    return call("POST", "/search/v2/events", body).get("rows", [])


def report(rows, limit, as_json, label=""):
    sys.stderr.write(f"{label}rows={len(rows)}\n")
    if limit and len(rows) >= limit:
        sys.stderr.write("WARNING: rows == limit. The answer is probably truncated; totalRows will not tell you. "
                         "Raise --limit or narrow the window.\n")
    if as_json:
        json.dump(rows, sys.stdout)
        print()
        return
    for row in rows[:80]:
        print("   ", json.dumps(row, default=str)[:400])
    if len(rows) > 80:
        print(f"    ... {len(rows) - 80} more (use --json)")


def window(a):
    now = datetime.now(timezone.utc) - timedelta(hours=getattr(a, "ago", 0) or 0)
    if a.start:
        return parse_time(a.start), parse_time(a.end) if a.end else now
    hours = a.hours if a.hours else (a.days or 1) * 24
    return now - timedelta(hours=hours), now


def csv(s):
    return [x.strip() for x in s.split(",") if x.strip()] if s else []


def cmd_whoami(a):
    c = check_tenant()
    print(json.dumps({"tenant_sub_code": c.get("ecp/sub_code"), "customer_id": c.get("ecp/customer_id"),
                      "audience": c.get("aud"), "products": c.get("api_product_list"),
                      "permissions": sorted(c.get("ecp/permissions", "").split())}, indent=1))
    writes = [p for p in c.get("ecp/permissions", "").split() if p.endswith(":manage")]
    if writes:
        sys.stderr.write(f"NOTE: this key can change the tenant ({', '.join(writes)}). This client will not use those rights; "
                         "ask for a search-only key for hunting.\n")


def cmd_search(a):
    check_tenant()
    s, e = window(a)
    rows = search(a.filter, s, e, csv(a.fields) or ["*"], csv(a.group), [a.order] if a.order else [], a.limit, a.distinct)
    report(rows, a.limit, a.json)


def cmd_inventory(a):
    check_tenant()
    s, e = window(a)
    rows = search("", s, e, ["vendor", "product", "parsed", "count(*) as n", "max(approxLogTime) as last_event"],
                  ["vendor", "product", "parsed"], ["count(*) DESC"], 1000)
    for r in rows:
        last = r.get("last_event")
        r["last_event"] = iso(datetime.fromtimestamp(last / 1e6, timezone.utc)) if last else None
    report(rows, 1000, a.json, "inventory ")


def cmd_population(a):
    check_tenant()
    s, e = window(a)
    flds = csv(a.fields)
    if not flds:
        sys.exit("--fields is required")
    group = csv(a.group) or ["product"]
    rows = search(a.filter, s, e, group + ["count(*) as n"] + [f"count({f}) as {f}" for f in flds],
                  group, ["count(*) DESC"], 1000)
    if a.json:
        report(rows, 1000, True)
        return
    print("  ".join(g[:24].ljust(24) for g in group) + "         n  " + " ".join(f[:10].rjust(10) for f in flds))
    for r in rows:
        n = r["n"]
        cells = " ".join((f"{100 * r[f] / n:9.0f}%" if r.get(f) else "         .") for f in flds)
        print("  ".join(str(r.get(g))[:24].ljust(24) for g in group) + f"{n:>10}  " + cells)


def cmd_coverage(a):
    """One query per UTC day, because the API has no time bucketing."""
    check_tenant()
    lint(a.filter)
    group = csv(a.group)
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    days = [today - timedelta(days=i) for i in range(a.days, -1, -1)]

    def one(day):
        end = min(day + timedelta(days=1), datetime.now(timezone.utc))
        body = {"filter": a.filter, "fields": group + ["count(*) as n"], "startTime": iso(day),
                "endTime": iso(end), "limit": 500}
        if group:
            body["groupBy"] = group
        return day, call("POST", "/search/v2/events", body).get("rows", [])

    out, done = {}, 0
    with ThreadPoolExecutor(a.workers) as pool:
        for fut in as_completed([pool.submit(one, d) for d in days]):
            day, rows = fut.result()
            out[day] = rows
            done += 1
            sys.stderr.write(f"\r  coverage {done}/{len(days)} days")
    sys.stderr.write("\n")
    for day in sorted(out):
        rows = out[day] or [{"n": 0}]
        for r in rows:
            key = " / ".join(str(r.get(g)) for g in group) if group else ""
            print(f"{day.date()}  {r.get('n', 0):>12}  {key}")
    print("Days with zero, or far below their neighbours, are gaps. The current day and the last hour are always partial.")


def cmd_tc(a, kind):
    check_tenant()
    lint(a.filter)
    s, e = window(a)
    body = {"filter": a.filter, "fields": csv(a.fields) or ["*"], "startTime": iso(s), "endTime": iso(e), "limit": a.limit}
    if a.order:
        body["orderBy"] = [a.order]
    rows = call("POST", f"/threat-center/v1/search/{kind}", body).get("rows", [])
    report(rows, a.limit, a.json, f"{kind} ")


def cmd_rules(a):
    check_tenant()
    rules = call("GET", "/correlation-rules/v2/rules")
    if a.json:
        json.dump(rules, sys.stdout)
        return
    for r in sorted(rules, key=lambda r: r.get("lastTriggeredAt") or "", reverse=True):
        print(f"{'on ' if r.get('enabled') else 'off'} {str(r.get('severity')):8s} triggered={r.get('timesTriggered')} "
              f"last={r.get('lastTriggeredAt')} test={r.get('testMode')}  {r.get('name')}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp, filt=True):
        if filt:
            sp.add_argument("filter", nargs="?", default="")
        sp.add_argument("--hours", type=float)
        sp.add_argument("--days", type=float)
        sp.add_argument("--start")
        sp.add_argument("--end")
        sp.add_argument("--ago", type=float, help="end the window this many hours before now (lets late events land)")
        sp.add_argument("--json", action="store_true")

    sub.add_parser("whoami")
    sp = sub.add_parser("search"); common(sp)
    sp.add_argument("--fields"); sp.add_argument("--group"); sp.add_argument("--order")
    sp.add_argument("--limit", type=int, default=3000); sp.add_argument("--distinct", action="store_true")
    sp = sub.add_parser("inventory"); common(sp, filt=False)
    sp = sub.add_parser("population"); common(sp)
    sp.add_argument("--fields"); sp.add_argument("--group")
    sp = sub.add_parser("coverage"); sp.add_argument("filter", nargs="?", default="")
    sp.add_argument("--days", type=int, default=30); sp.add_argument("--group"); sp.add_argument("--workers", type=int, default=6)
    for kind in ("cases", "alerts"):
        sp = sub.add_parser(kind); common(sp)
        sp.add_argument("--fields"); sp.add_argument("--order"); sp.add_argument("--limit", type=int, default=500)
    sp = sub.add_parser("rules"); sp.add_argument("--json", action="store_true")

    a = p.parse_args()
    if a.cmd in ("cases", "alerts") and not (a.hours or a.days or a.start):
        a.days = 7
    {"whoami": cmd_whoami, "search": cmd_search, "inventory": cmd_inventory, "population": cmd_population,
     "coverage": cmd_coverage, "cases": lambda x: cmd_tc(x, "cases"), "alerts": lambda x: cmd_tc(x, "alerts"),
     "rules": cmd_rules}[a.cmd](a)


if __name__ == "__main__":
    main()
```

Examples:

```bash
# exact identity, newest first
python3 exa_client.py search 'email_address=="user@customer.example" AND activity_type=="app-login"' --days 7 \
  --fields approxLogTime,src_ip,outcome,error_code,app --order "approxLogTime DESC" --limit 5000

# an address range, aggregated
python3 exa_client.py search 'src_ip:[203.0.113.0 TO 203.0.113.255]' --days 30 \
  --fields "product,src_ip,count(*) as n" --group product,src_ip --order "count(*) DESC" --limit 2000

# open cases from the last fortnight
python3 exa_client.py cases 'stage:"NEW"' --days 14 --fields caseNumber,name,priority,user,srcIp,approxLogTime
```