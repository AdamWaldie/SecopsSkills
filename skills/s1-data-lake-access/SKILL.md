---
author: Adam Waldie
name: s1-data-lake-access
description: >
  Give Claude working, read-only query access to the SentinelOne AI SIEM data
  lake (SDL) so it can hunt across CloudTrail, Okta, Windows Event Logs,
  Azure/Entra, O365, Cloudflare, firewall and EDR telemetry on your behalf.
  Use this skill whenever you want Claude to run S1 searches, threat hunts or
  incident queries directly against a customer tenant, when setting up SDL API
  access from the Claude CLI or the API, when an SDL query returns zero rows or
  obviously wrong results, or when you need the exact PowerQuery wire contract
  (endpoint, auth scheme, scoping, time units, response shape). Covers the
  safety rules for a multi-tenant console and the traps that silently produce
  wrong answers rather than errors.
---

# Giving Claude read-only access to the SentinelOne data lake

This skill sets up Claude to query the SDL directly, then keeps it from
drawing wrong conclusions. Most of the length here is the second part. The API
is small; the ways it quietly lies to you are not.

Everything below is read-only. Nothing in this skill performs an action on an
endpoint or an agent.

**Pairs with the `s1-log-sources` skill**, which maps every log source to the
fields that actually work in it, and lists the sources that are ingested but
unreadable. Load that one too before writing a hunt - this skill tells you how
to ask, that one tells you what the answer means.

---

## 1. Safety rules. Read these before writing a query.

**The console is multi-tenant.** One set of credentials can reach several
unrelated customers. If you do not scope a query to an account, you may query
somebody else's data, which is a client-confidentiality incident rather than a
mistake. **Every request must carry `accountIds`.** There is no safe default:
the API does not error on a missing scope, it just answers from wherever it
likes. Confirm the account ID belongs to the customer you are working before
the first query, and put it in the request body every time.

**Read-only discipline.** Use `GET` requests and the query `POST` described
below. Do not call agent-action endpoints - isolate, disconnect, kill,
quarantine, remediate, rollback. Those change the customer's estate. If an
action is genuinely needed, hand it to the person who owns the response, do
not issue it from a hunting session.

**Never print a token.** Not into a transcript, not into a commit, not into a
report appendix. If a token reaches a chat log, treat it as exposed and get it
rotated. Read it from the environment and keep it there.

**Tell Claude what it is allowed to do.** A useful opening instruction:

> You have read-only SDL access. Scope every query to accountIds
> ["<ACCOUNT_ID>"]. Never call agent-action endpoints. Never print the token.

---

## 2. Credentials

The token and account ID live in an environment file, not in the repo and not
in your prompt. Load them into the shell before Claude runs anything:

```bash
set -a; . /path/to/.env; set +a
```

Two variables matter:

| Variable | What it is |
|---|---|
| `S1_TOKEN_<CUSTOMER>` | API token. Read-only use only. |
| `S1_ACCOUNT_ID_<CUSTOMER>` | The account to scope every query to. |

One token often authorises several customers, which is exactly why the account
ID is not optional.

---

## 3. The wire contract

This is the part that costs hours if you guess. Every line matters.

```
POST https://<console>.sentinelone.net/api/powerQuery
Authorization: Bearer <token>
Content-Type: application/json

{
  "query":      "<S1QLv2 PowerQuery>",
  "startTime":  <integer epoch MILLISECONDS>,
  "endTime":    <integer epoch MILLISECONDS>,
  "priority":   "low",
  "accountIds": ["<account id>"],
  "tenant":     false
}
```

Five things go wrong here, all of them silently:

**The path is `/api/powerQuery`.** Not `/dv/events/pq`, and not anything under
`/web/api/v2.1/events/`. The older paths still respond, but they return zeros
for whole data sources - CloudTrail, Cloudflare, Okta and firewall data all
come back empty rather than erroring. An entire investigation once concluded
"CloudTrail is not ingested" from this. It was ingested.

**The scheme is `Bearer`.** The SentinelOne *management* API on a different
host uses `ApiToken <token>`. Same credential, different scheme. Using the
wrong one gets you an auth failure, which at least is loud.

**Scope goes in the body.** `accountIds` plus `tenant: false`. Omit it and you
get zero rows with a success status.

**Times are integer milliseconds.** Passing an ISO-8601 string does not error;
it silently falls back to a default lookback, so your carefully chosen window
is ignored and you reason about the wrong period.

**Results come back under `values`, not `data`.** A client reading `data` sees
an empty list on a populated response, which reads exactly like "no results".

Also read `omittedEvents` on every response. A non-zero value means the
platform dropped events from your answer, and the answer is incomplete.

A minimal working client is in
[references/sdl_client.py](references/sdl_client.py). It prints status, row
count and `omittedEvents`, and emits JSON so Claude can aggregate results
locally.

---

## 4. Traps that produce wrong answers rather than errors

These have each cost real time on a live incident. They are ordered by how
badly they mislead.

**`matches` is an unanchored substring match.** A pattern for the Cloudflare
range `172.64-71` also matches `54.172.67.32`, because the text "172.67."
appears inside it. A pattern for `162.158-159` matches `35.162.159.132`. An
unanchored sweep for "traffic from Cloudflare edge" once returned millions of
events across dozens of accounts, all of them unrelated. **Anchor every IP
regex with `^`.** Then sanity-check the result: if a range filter returns more
hosts than the range can contain, it is matching something else.

**`contains` on a port or EventID is also a substring match.** `contains '80'`
matches port 8080 and 4801. Use `in ('80','443')` for exact values.

**Zero rows is not evidence of absence.** Free-text search over the raw message
is non-deterministic in this platform and does not index every field. The same
sweep for the same address returned 216 events on one run and zero on the next.
Before you record a negative, prove the filter works: run it against a value
you *know* is present and confirm it returns the expected count. If the control
fails, your zero means nothing.

**Some sources are ingested but opaque.** On at least one tenant, `alert`,
`asset`, `vulnerability`, `CiscoISE`, `CiscoSwitches`, `CiscovWLC`,
`ActivityFeed`, `Auth0` and `AWS GuardDuty` return null on *every* identity
field - no hostname, no user, no address, no raw message. A zero from those
sources means the source cannot be read, not that nothing happened. Check
whether a field is populated at all before concluding anything from its
absence.

**Outcome fields can invert meaning.** Okta `security.request.blocked` carries
outcome `SUCCESS` - the *block* succeeded. Counting SUCCESS by source address
reports an attacker as having dozens of successes when they have none. Always
read an outcome together with its event type. On CloudTrail, a failed
`ConsoleLogin` carries no error field at all, so scoring on errors alone marks
every failed logon as a success.

**`timestamp` is ingest time on some sources.** On CloudTrail it is when the
record arrived, not when the event happened, and AWS delivery has lagged by up
to eight hours. Filtering an overnight window on `timestamp` selects by arrival
and resurfaces old events as new. Read `eventTime` out of the record instead.
The same field is unreliable on Fortinet and Windows Event Logs, where `time`
returns null and quietly breaks any time arithmetic downstream.

**Free-text search returns duplicate unparsed copies.** Records re-ingested by a
second pipeline can appear with null source and identity fields. Four events
appeared three times each to a free-text query and once to a structured one.
Prefer structured field filters; they do not have this problem.

**Field shapes differ within one source.** CloudTrail arrives in both a dotted
shape (`unmapped.sourceIPAddress`) and a flat one (`src_endpoint.ip`) depending
on the pipeline. A filter written for one shape silently returns nothing for
records in the other. If a query returns zero against data you can see in a raw
pull, try the other shape.

**`endpoint.name` is the observing agent, not the owner of an address.**
Grouping a source address by `endpoint.name` returns every agent that *saw*
that traffic - twenty hostnames for one address. To map an address to its
owner, constrain to traffic the agent originated:
`| filter event.network.direction = 'OUTGOING'`. That returns exactly one host
per address.

---

## 5. What the query language does not have

There are **no string functions**. `substring`, `split`, `concat`,
`replace_regex` and `strip_suffix` are all rejected as unknown. That means you
cannot aggregate an address to a /24 server-side. Pull the rows and aggregate
in Python locally.

There is no `coalesce`. KQL reflexes generally do not survive the move:
`case`, `iff`, `tostring`, `bin`, `ago`, `dcount` and `parse_json` are all
absent. If you are writing detection content rather than ad-hoc hunting, load
the `powerquery` skill, which carries the full allowlist and the replacements.

---

## 6. Cost and limits

`limit` accepts values far above the default; 50,000 works. If you get exactly
5,000 rows back, that is almost certainly your own limit clause truncating the
answer, not the platform.

Query shape drives cost more than window length. Grouping by
`source x destination x port` across the estate exceeds the row cap for a
single /16 and times out; dropping the port dimension brings the same /16 to
about 15,000 rows in a few seconds. If a query times out, reduce the grouping
cardinality before you reduce the window.

Unbounded `contains` on a path or message field across the whole estate will
time out. Bound the window to two to seven days and apply exclusions inside the
same query rather than filtering afterwards.

Partitioning by address block and running several queries in parallel shell
processes is far faster than one broad query, and much cheaper than spawning
agents to do the same scripted work.

---

## 7. A working first query

Prove the pipe end to end before trusting anything:

```
dataSource.name = 'SentinelOne' | group n = count() by endpoint.name | sort -n | limit 10
```

Then confirm your scope is right - the hostnames should obviously belong to
the customer you intend to be querying. If they do not, stop and fix the
account ID before going further.

To enumerate what is actually available:

```
dataSource.name != '' | group n = count() by dataSource.name | sort -n | limit 40
```

Source names are exact strings and not always what you would guess:
`Microsoft O365 Graph Api`, `Check Point Next Generation Firewall`.

---

## 8. Asking Claude for a hunt

Claude works best here when told what a good answer looks like. A prompt that
produces reliable results:

> Query the SDL, scoped to accountIds ["<ID>"]. Before reporting any negative,
> validate the filter against a value you know is present. Before calling
> anything malicious, base-rate it - show me how common it is estate-wide.
> Read outcome fields together with event types. Quote `omittedEvents` on
> anything you rely on.

The base-rate instruction matters more than it looks. Shared infrastructure,
NAT egress points, corporate VPN ranges and security scanners all look like
attacker behaviour until you count how many other hosts do the same thing.
