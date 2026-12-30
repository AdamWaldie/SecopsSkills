---
author: Adam Waldie
name: s1-log-sources
description: >
  Field-level map of the log sources in a SentinelOne AI SIEM data lake - which
  sources exist, which fields actually work in each, which sources are ingested
  but unreadable, and which fields silently mean something other than what
  their name suggests. Use this skill when writing any SDL PowerQuery hunt or
  detection, when choosing which source answers a question, when a query
  returns zero rows against data you can see in a raw pull, when correlating
  across CloudTrail, Okta, Azure/Entra, O365, Windows Event Logs, EDR,
  Cloudflare, Mimecast, Delinea or firewall telemetry, or when a result looks
  right but is not. Pairs with the s1-data-lake-access skill, which covers the
  API contract itself.
---

# SDL log sources, and what each one will not tell you

The access skill gets you a connection. This one stops you drawing the wrong
conclusion from what comes back.

Three things to internalise before anything else. **Source names are exact
strings** and not always what you would guess. **Field names differ per source
even for the same concept**, so a filter that works on one source silently
returns nothing on another. And **several sources are ingested but unreadable**,
so a zero from them is not a finding.

---

## 1. Discover before you trust

Source availability differs per customer. Do not assume this document is
current for the tenant in front of you. Enumerate first:

```
dataSource.name != '' | group n = count() by dataSource.name | sort -n | limit 40
```

Then, before relying on any field, confirm it is populated rather than
assuming it exists:

```
dataSource.name = '<source>'
| group total = count(),
        with_field = sum(isempty(<field>) ? 0 : 1)
```

If `with_field` is zero, the field exists in the schema and is empty in the
data. That distinction has repeatedly been mistaken for "no activity".

---

## 2. The three tiers

**Rich.** Structured fields work, joins are reliable, you can hunt properly:
SentinelOne, CloudTrail, Windows Event Logs, Azure Platform, Microsoft O365
Graph Api, Okta (with a caveat), Cloudflare, Cisco ASA, CiscoFTD, Check Point,
Mimecast.

**Partial.** Present and useful but with a structural limitation that changes
what you can conclude: Delinea, Cloudflare, indicator, misconfiguration.

**Opaque.** Ingested, billed, visible in a source list, and useless. On the
tenant where this was measured, `alert`, `asset`, `vulnerability`, `CiscoISE`,
`CiscoSwitches`, `CiscovWLC`, `ActivityFeed`, `Auth0` and `AWS GuardDuty`
returned null on *every* identity field tested - hostname, user, address, and
the raw message itself. Only `metadata.product.name` was populated, and only
sometimes.

That matters more than it sounds. It means the `alert` source cannot tell you
whether a detection fired, and `vulnerability` cannot tell you whether a host
was vulnerable. Both questions have to go to the product console instead.
**Always verify opacity on your own tenant** rather than assuming - it is a
pipeline configuration, not a product limitation.

---

## 3. Per-source field maps

### SentinelOne (EDR)

The richest source and usually where a hunt should start.

| Concept | Field |
|---|---|
| Host | `endpoint.name` |
| Network category filter | `event.category = 'ip'` |
| Addresses | `src.ip.address`, `dst.ip.address` |
| Direction | `event.network.direction` |
| DNS query | `event.dns.request` |
| Process | `src.process.name`, `src.process.cmdline`, `src.process.user` |
| File | `tgt.file.path` |
| Event class | `event.type` |

Note the addresses are `src.ip.address`, **not** `src_endpoint.ip` - that is
the CloudTrail spelling and returns nothing here.

**The trap that matters most:** `endpoint.name` is the **observing agent**, not
the owner of the address in the record. Grouping a source address by
`endpoint.name` returns every agent that saw that traffic; one address once
returned twenty different hostnames. To map an address to its actual owner,
constrain to traffic the agent originated:

```
| filter event.category = 'ip'
| filter event.network.direction = 'OUTGOING'
| group n = count() by endpoint.name, src.ip.address
```

That returns exactly one host per address.

Useful `event.type` values: `Process Creation`, `Command Script`, `IP Connect`,
`DNS Resolved`, `Behavioral Indicators`, `Open Remote Process Handle`,
`Duplicate Process Handle`, `Task Start`, `Task Trigger`.

This is one of the few sources where the `time` field is reliable.

### CloudTrail (AWS)

Powerful and full of sharp edges.

**Two field shapes coexist**, depending on the ingestion path. A filter written
for one silently returns nothing for records in the other:

| Concept | Flat shape | Dotted shape |
|---|---|---|
| Source address | `src_endpoint.ip` | `unmapped.sourceIPAddress` |
| Identity | `actor.user.name` | `unmapped.userIdentity.userName` |
| Service | `api.service.name` | `unmapped.eventSource` |
| Error | `api.response.error` | `unmapped.errorCode` |
| Account | `cloud.account.uid` | `unmapped.recipientAccountId` |

If a query returns zero against data you can see in a raw pull, try the other
shape before concluding anything.

Further specifics:

`api.operation` is frequently null. The operation name lives as `eventName`
inside the raw message, so pull raw and parse when you need it.

`timestamp` is **ingest time**, not event time. AWS delivery has lagged by up
to eight hours. Filtering an overnight window on `timestamp` selects by arrival
and resurfaces old events as new. Always read `eventTime` from the record.

A **failed** `ConsoleLogin` carries **no error field**. Scoring on errors alone
marks every failed console logon as a success. The outcome lives in
`responseElements.ConsoleLogin`. The generic `status` field is inert here,
reading `Other` on the overwhelming majority of records.

Grouping on `cloud.account.uid` for SSO events gives you the *management*
account, not the account the credential was issued for. That under-reported
affected accounts fourfold in one investigation; the per-account value is in
`serviceEventDetails.account_id`.

Re-ingested duplicate records appear with null source and identity fields, so
free-text counts can be inflated several times over. Structured field filters
do not have this problem.

S3 **data** events are often disabled, so `GetObject` is invisible. You may see
`ListBuckets` succeed and have no way to tell whether anything was read.

### Okta

Identity data is **not** in the top-level fields. `actor.user.name` and friends
are empty. Everything lives in the raw message JSON, so you filter with
`message contains '<value>'` and parse the result:

```
actor.alternateId              the user
client.ipAddress               source address
client.geographicalContext     country / city
client.userAgent.rawUserAgent  agent string
outcome.result                 SUCCESS / FAILURE / ALLOW / CHALLENGE / DENY /
                               ABANDONED / UNANSWERED / SKIPPED / DEFERRED
eventType                      the event class
target[]                       what was acted upon
```

**`outcome.result` can invert meaning.** `security.request.blocked` carries
`SUCCESS` - the *block* succeeded. Counting SUCCESS by source address reports
an attacker as having dozens of successes when they have none. Always read
outcome together with `eventType`.

`ABANDONED` on an MFA event means the push was sent and never actioned. A
query scoring only on `FAILURE` misses it entirely, which matters because
abandoned pushes are the signature of MFA fatigue.

Rate-limit events (`system.client.rate_limit.notification`,
`system.operation.rate_limit.violation`) are an under-used detection source. A
password spray produces a burst measured in seconds; a noisy integration is
sustained across days. The *shape* discriminates, not the volume.

### Azure Platform (Entra ID)

Scope with `category`, which takes typed Microsoft values:
`SignInLogs`, `NonInteractiveUserSignInLogs`, `MicrosoftGraphActivityLogs`,
`GroupManagement`.

Useful fields: `userPrincipalName`, `identity`, `callerIpAddress`,
`resultType`, `riskLevelDuringSignIn`, `riskState`, `conditionalAccessStatus`,
`deviceDetail`, `appDisplayName`, `clientAppUsed`, `location`.

**`location` is not always a user location.** On service-side and
non-interactive records it carries an **Azure region name** - `UK South`,
`Japan East`, `Southeast Asia`, `France Central`. Those read as impossible
travel in a raw export and are nothing of the sort. A genuine user location is
a dict with `city` and `countryOrRegion`.

`resultType` is a **string**, so compare `= '0'` not `= 0`. Benign non-zero
values worth knowing: `50173` (grant revoked, i.e. someone force-cleared
sessions), `50011` (redirect URI mismatch), `65002` (first-party consent).

`deviceDetail.deviceId` is the cleanest way to prove a user was on one managed
device throughout, which is often the fastest way to close an account-compromise
question.

### Microsoft O365 Graph Api

Note the exact source name - `Microsoft O365 Graph Api`, not `O365` or
`O365 Graph API`. As with Okta, the content is in the message JSON:
`UserId`, `Operation`, `ClientIP`, `Workload`, `ResultStatus`, `ObjectId`,
`ActorIpAddress`.

For account-abuse questions the operations that matter are `New-InboxRule`,
`Set-Mailbox` forwarding, `Add-MailboxPermission`, `Add member`, consent
grants and `eDiscovery`. Their **absence** across a user's full record is a
strong negative and is worth stating explicitly.

### Windows Event Logs

`EventID`, `Computer`, `SubjectUserName`, `TargetUserName`, `IpAddress`,
`LogonType`, `TaskContent`, `Properties`.

The `time` field returns null here, which silently breaks `newest()`,
`oldest()`, `timebucket()` and any time arithmetic. Use `timestamp`.

Two high-value patterns: EventID `4662` carrying the
`DS-Replication-Get-Changes-All` GUID `1131f6ad` is DCSync, and the
discriminator for a malicious one is a **non-computer** subject account.
EventID `4698` carries the scheduled task definition in `TaskContent`.

### The rest, briefly

**Cloudflare** - `src_endpoint.ip` / `dst_endpoint.ip` populated on roughly a
fifth of records. Large volume, so bound the window tightly.

**Cisco ASA** - `message` and `status_detail` are the usable fields; endpoint
fields are sparse. **CiscoFTD** - `src_endpoint.ip`, `dst_endpoint.ip`, ports
and status all work. **Check Point Next Generation Firewall** (exact name) -
`description`, `reason`, and the endpoint fields.

**Mimecast** - full field set, behaves normally.

**Delinea** - a genuine trap: `actor.user.name` is the **name of the secret**
being accessed, **not the person accessing it**. Do not read it as an actor.
Coverage also tends to start later than the rest of the estate, so anything
before that date is invisible rather than absent.

---

## 4. Joining across sources

Three keys work.

**Address** is the most reliable, but collapse it correctly first: IPv6 to the
`/64` (privacy extensions rotate the interface identifier, so one home
connection produces dozens of addresses and looks like dozens of hosts), and
IPv4 to `/24` for site-level questions.

**Identity** rarely matches across sources. A GitHub handle, an Okta UPN, an
AWS IAM user and a Windows SAM account for the same human look nothing alike.
Match on surname or email local-part, then confirm with a second fact.

**Time** joins are fine within a source and dangerous across sources until you
have checked whether each side is event time or ingest time.

---

## 5. Which source answers which question

| Question | Go to |
|---|---|
| What ran on a host | SentinelOne |
| What a host talked to | SentinelOne, then firewall for the perimeter view |
| Who signed in, and did it work | Okta and Azure Platform together |
| What happened in AWS | CloudTrail, both field shapes |
| Mail rules, forwarding, consent | Microsoft O365 Graph Api |
| DCSync, scheduled tasks, logon types | Windows Event Logs |
| Did a detection fire | the product console - `alert` is opaque |
| Was a host vulnerable | the vulnerability console - the source is opaque |
| Who read a secret | not Delinea's `actor.user.name`, that is the secret |

---

## 6. Standing cautions

Prove a negative before recording it. Free-text search is non-deterministic and
does not index every field; the same sweep returned 216 events on one run and
zero on the next. Run the filter against a value you know is present first.

Base-rate before attributing. Shared infrastructure, NAT egress, corporate VPN
ranges, security scanners and vulnerability sweeps all look like hostile
behaviour until you count how many other hosts do the same thing. One address
that looked like a shared attacker target turned out to receive scan traffic
from over a million sources.

An aggregation point is not a host. A NAT egress address can carry hundreds of
thousands of logons for hundreds of accounts, and no per-host conclusion drawn
from it is safe.
