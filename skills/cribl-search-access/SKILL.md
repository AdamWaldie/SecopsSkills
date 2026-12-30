---
author: Adam Waldie
name: "cribl-search-access"
description: "Give Claude working, read-only query access to Cribl Search over Cribl Lake so it can run threat hunts and incident queries across CloudTrail, Okta, Office 365, Windows Event Logs, firewall, Cloudflare, Mimecast, Delinea, GuardDuty and other telemetry held in Lake. Use this skill whenever Claude should query Cribl Search or Cribl Lake directly, before submitting any Search job (oversized queries degrade the shared Lake for everyone), when Search is slow, timing out or running queries need cancelling, when setting up Cribl Cloud API credentials, when a Search job errors, returns zero rows or returns numbers that will not reproduce, or when you need the exact job API contract. Also use it when an investigation needs data older than the SIEM's retention. Pairs with cribl-log-sources."
---

# Read-only hunting through Cribl Search

The API is four calls. The ways it quietly misleads you are the rest of this
file.

Everything here is read-only. The client in `scripts/` submits search jobs and
reads their results. It never touches pipelines, routes, sources,
destinations, packs or fleets, and nothing in a hunting session should.

Load `cribl-log-sources` before writing a hunt. This skill says how to ask;
that one says what the answer means.

Read section 2 before the first query of any session. Wide, unfocused
searches have been timing the shared Lake out and taking Search down for
every analyst and every client on it. The limits there are not optional.

## 1. Safety rules

**Credentials are often broader than read-only.** A Cribl.Cloud API
Credential created with default settings gets Admin, and the token it mints
can carry scopes such as `user:update:workergroups` and
`user:update:connections`. Check the `scope` field in the token response. If
it includes any `update` scope, tell the person: the credential can change
the pipeline that feeds their SIEM, and it should be reissued as
Organization: User, Workspace: Member, Search: User. Carry on with GETs and
search jobs only in the meantime.

**Never call write endpoints.** No POST, PATCH or DELETE outside
`/search/jobs` and its cancel action. The only management commands allowed
inside a search job are `.show queries` and `.cancel`, as set out in
section 2. A mistaken change to a route or
destination stops log delivery for a customer, which is an outage, not a
query error.

**Never print a secret or a token.** Not in the transcript, not in a file
you hand back, not in a commit. Keep them in an env file with mode 600 and
reference the variable. A secret pasted into chat is exposed; say so and get
it rotated.

**Workspaces may be multi-tenant.** If one workspace holds several clients'
data, datasets are usually named or tagged per client. Confirm which datasets
belong to the client under investigation before the first query, and name
datasets explicitly rather than using wildcards.

A useful opening instruction:

> You have read-only Cribl Search access via cribl_search.py. Query only
> these datasets: <list>. Never call config endpoints. Never print the secret
> or token. Use absolute epoch-second windows for anything you report.
> Follow the query budget: one dataset and a filter before the first pipe,
> start at one hour, bounded output, one job at a time, --timeout=120.

## 2. Query budget

The Search group and the Lake behind it are shared. A query that scans too
much does not just run slowly for you: it queues and times out everyone
else's searches alongside it. Every job submitted from a session follows
these limits. A query that cannot be written inside them is narrowed, not
submitted.

**Scope before the first pipe.** Each query names exactly one dataset by its
exact Lake id, followed by at least one field filter before any `|`: a user,
an address, an event name, a `dataSource`. No `dataset=*`, no wildcard
dataset names, no `dataset="X" | where ...` with nothing in front of the
pipe. Those read the whole dataset for the window before filtering anything.

**Window ladder.** The first run of any new query covers one hour at most.
Widen one step at a time (1h, 6h, 24h, 7d), and only after the previous step
completed in under 60 seconds. Stop widening at the first step that takes
longer and tighten the filter instead. Anything past 7 days needs the
person's agreement first, and runs as consecutive day- or week-sized jobs
with the same tight filter, one after another, never as a single job. A
365-day IOC sweep is 52 bounded weekly jobs, not one year-long scan.

**Bound the output.** Every query ends in `count`, `summarize`, or `limit`
of 1000 or fewer. Run the client with `--max=1000`. If you need more rows
than that, the query is too broad: narrow it and run again rather than paging
out tens of thousands of rows.

**Keep heavy operators behind cheap ones.** `contains`, `matches regex`,
`extract()` and `parse_json(_raw)` work row by row. Use them only after
equality filters have cut the rows down, never as the main filter over a wide
window. `summarize ... by` a high-cardinality key (address, user agent,
object path) and `dcount()` stay within 24 hours. No server-side `join`
across datasets; pull each side filtered to the keys you care about and join
locally.

**One job at a time.** Never submit jobs in parallel, from a loop without
waiting, or from several subagents at once. Wait for each job to reach
`completed`, `failed` or `canceled` before the next. Discovery sweeps across
datasets run sequentially too.

**Hard timeout.** Run every job with `--timeout=120`. A job still running at
120 seconds is too broad. The client cancels it; the next attempt uses a
shorter window or a tighter filter. Never resubmit the same query unchanged.

**Before each submit, check:** one named dataset, a filter before the pipe,
window on the ladder, output bounded, no cross-dataset join, nothing of ours
still running.

### Cancelling running searches

The client's timeout cancels its own job through the cancel endpoint. That
does not cover a job orphaned by a killed script or a session that ended
mid-poll, and it does not help once Search is already struggling. When any
of these happens (a job of ours may still be running, Search is slow or
returning timeouts, or the person says Lake is under strain) stop submitting
hunts and clear running searches with this query, submitted as an ordinary
search job through `cribl_search.py`:

```
.cancel running queries with(reason = "Large Queries Impacting Search Performance - Please limit the scope of searches")
```

`.cancel` ignores the time range, and the reason string is written to the
Cribl Search audit log, so keep it exactly as above.

Who it hits depends on the credential. A Search User or Editor cancels only
its own searches. A Search Admin cancels every running search in the
organisation, colleagues' included. If the token scope check in section 1
showed an Admin credential, list first and cancel only ours unless the person
asks to clear everything:

```
.show running queries with(reason = "Checking for oversized searches")
.cancel running queries by user ("<this credential's user>") with(reason = "Large Queries Impacting Search Performance - Please limit the scope of searches")
.cancel query <SearchId> with(reason = "Large Queries Impacting Search Performance - Please limit the scope of searches")
```

After a cancel, tell the person what was cancelled and why. Resume only with
a narrower query.

## 3. Credentials

Created in Cribl.Cloud under Organization > API Credentials. A credential is
a **pair**: Client ID and Client Secret. The secret alone does nothing; it is
not a bearer token and is rejected under every header scheme.

```bash
# .cribl.env, chmod 600
CRIBL_BASE=https://<workspace>-<org-id>.cribl.cloud
CRIBL_CLIENT_ID=...
CRIBL_CLIENT_SECRET=...
```

```bash
set -a; . /path/.cribl.env; set +a
```

`CRIBL_BASE` is built from the dashboard URL. For
`manage.cribl.cloud/organizations/example-org/workspaces/main` the
base is `https://main-example-org.cribl.cloud`.

## 4. The wire contract

**Token.** Lifetime 24 hours.

```
POST https://login.cribl.cloud/oauth/token
Content-Type: application/json

{"grant_type": "client_credentials", "client_id": "...",
 "client_secret": "...", "audience": "https://api.cribl.cloud"}
```

`audience` is fixed and is not the URL you query afterwards. The response has
`access_token`, `scope`, `expires_in`, `token_type: Bearer`.

**Submit a job.**

```
POST {CRIBL_BASE}/api/v1/m/default_search/search/jobs
Authorization: Bearer <token>

{"query": "dataset=\"Okta_Logs_Lake\" | limit 10",
 "earliest": "1792596681", "latest": "1792600281"}
```

Returns `items[0].id`. `default_search` is the Search group; check
`GET /api/v1/master/groups` for the one with `"isSearch": true` if it is
named differently.

**Poll** `GET .../search/jobs/<id>/status` until `items[0].status` is
`completed`, `failed` or `canceled`.

**Read** `GET .../search/jobs/<id>/results?offset=0&limit=1000`. The body is
NDJSON. The first line is a metadata object (`isFinished`,
`totalEventCount`, `persistedEventCount`, and the job echo); every later line
is one row. Page with `offset` until a page comes back short. `limit` without
`offset` is rejected with a 400.

**Discover.** `GET .../search/datasets` lists Search datasets.
`GET /api/v1/products/lake/lakes/default/datasets` lists Lake datasets with
their retention. The two lists are not the same. Query a Lake dataset by its
Lake `id`; because a wrong name returns zero rather than an error (section 5),
confirm it returns at least one row before relying on it.

`scripts/cribl_search.py` does all of this and prints rows as NDJSON on
stdout, status and metadata on stderr. `scripts/field_profile.py` reads that
NDJSON and prints how often each field is populated.

```bash
python3 scripts/cribl_search.py 'dataset="CloudTrail" | limit 500' \
  --earliest=1792596681 --latest=1792600281 --timeout=120 --max=1000 \
  | python3 scripts/field_profile.py
```

The script's own defaults (`--timeout=600`, `--max=50000`) are wider than
the budget in section 2 allows. Always pass `--timeout=120 --max=1000`.

## 5. Traps that produce wrong answers rather than errors

Each of these was reproduced against a live workspace.

**A permissions block is an HTTP 500.** Querying a dataset the credential
cannot read returns `500` with "All the datasets addressed in this query are
disallowed by permissions". It is easy to read that as a platform fault and
retry, or to give up on the source. It is access. Report it as such, and
never write it up as "no events".

**Relative windows do not reproduce.** `earliest: "-1h"` moves with every
run, so the same query gives different counts minutes apart. That is enough
to make two different filters look like they disagree when they match the
same rows; it happened while building this skill. Anything you will cite,
compare or hand to someone else needs absolute epoch seconds. Two runs over
the same absolute window returned identical counts.

**Time is epoch seconds, not milliseconds.** `_time` comes back as seconds
with a fractional part (`1792594735.59`), and `earliest`/`latest` take
seconds. Passing milliseconds puts the window tens of thousands of years in
the future and returns nothing, silently: the job completes and even
`| count` emits no row at all rather than `count: 0`. Treat a count query
that returns no row as "nothing was scanned", not as zero. `ago(1h)` also
returns seconds.

**A misspelled field returns zero, not an error.** `srcaddr_typo="10.8.31.55"`
completed with `count: 0`. Before recording a negative, run the same filter
against a value you know is present.

**A misspelled dataset name also returns zero, not an error.**
`dataset="Nonexistent_Dataset_X"` completed normally with no rows. So does a
real dataset with nothing in the window. The two are indistinguishable from
the result, which is why section 7 has you confirm each dataset returns a row
before the hunt starts. A permissions 500, by contrast, does prove the name
resolved.

**`contains` is an unanchored substring match.** `srcaddr contains
"0.8.31.5"` matched `10.8.31.55` 262 times; `==`, `has` and the anchored regex
`^0\.8\.31\.5` all returned zero on the same window. A partial address under
`contains` silently pulls in every address that embeds it. For addresses use
`==` on the parsed field, `ipv4_is_in_range()` for a range, and anchor every
regex with `^` and `$`.

**`bin()` renames the column.** `summarize count() by bin(_time, 10s)`
returns a column called `bin_time_10s`, not `_time`. Code that reads `_time`
from the result sees nothing. Name it yourself:
`by t=bin(_time, 10s)`.

**Some sources outlive others.** Lake retention is set per dataset. On the
reference workspace Windows_Event_Logs kept 7 days while CloudTrail and Okta
kept 365. A negative older than the shortest retention in your query is
"not retained", not "did not happen". Check retention from the Lake
datasets endpoint before scoping the window.

**Unbounded windows break Search for everyone.** A count over 7 days of a
large dataset took nearly three minutes where one hour took seconds, scanned
volume counts against the workspace's Search usage, and on a shared Search
group a scan that size queues and times out other people's searches running
alongside it. Section 2 sets the limits.

## 6. Language: KQL with gaps

Cribl Search speaks a KQL dialect. Confirmed working: `where`, `summarize`
with `count()` and `dcount()`, `extend`, `project`, `sort by`, `limit`,
`count`, `join kind=inner`, `strcat`, `split` with indexing, `extract`,
`parse_json`, `matches regex`, `isnotempty`, `ipv4_is_in_range`, `ago`,
`bin`.

Rejected as unknown: `arg_max` (keep the latest row per key by sorting and
deduplicating locally, or `summarize max(_time) by key` and join back),
`cidrmatch` (use `ipv4_is_in_range`), `timestats ... span=` in Splunk form.
`lookup` needs a lookup table that exists in the Search group.

Equality coerces types: `dstport == 443` and `dstport == "443"` matched the
same rows. Do not rely on that for fields holding mixed types.

When a function is missing, pull the rows and do the work in Python locally.
That is usually faster than hunting for a server-side equivalent.

## 7. A working first session

Prove the pipe:

```
dataset="cribl_logs" | limit 1
```

List what you can read. Query each Lake dataset with `| limit 1` over the last
15 minutes, one dataset at a time, waiting for each job to finish; a 500 permissions error tells you which ones the credential cannot see,
and a completed job with zero rows tells you which ones had no data in that
hour. Record both before the hunt starts, so a later zero is interpretable.

Then profile each dataset you intend to use, over 15 minutes:

```
dataset="<name>" | limit 500
```

piped through `field_profile.py`, and compare against `cribl-log-sources`.

## 8. Asking Claude for a hunt

> Query Cribl Search via cribl_search.py, datasets <list> only. Use absolute
> epoch-second windows. Follow the section 2 query budget: one dataset with a
> filter before the pipe, start at one hour and widen by the ladder, bounded
> output, one job at a time, --timeout=120 --max=1000. If Search slows or a
> job may be orphaned, stop and run the .cancel query from section 2. Before reporting a negative, prove the filter returns
> the expected count on a known-present value, and state the dataset's
> retention. Treat a permissions 500 as no access, never as no events.
> Base-rate anything you call malicious against the rest of the dataset.