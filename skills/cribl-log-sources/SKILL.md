---
author: Adam Waldie
name: "cribl-log-sources"
description: "Dataset-level map of the security telemetry held in Cribl Lake and queried through Cribl Search: which datasets exist, how long each is retained, which native fields carry identity, address, outcome and event time, and which fields mean something other than their name suggests. Use this skill when writing any Cribl Search hunt or incident query, when choosing which Lake dataset answers a question, when a Search query returns zero rows against data you expect to exist, when comparing what Lake holds against what reached the SIEM (SentinelOne SDL or otherwise), or when an investigation window reaches past SIEM retention. Covers CloudTrail, Okta, Office 365, Windows Event Logs, Cisco ASA/FTD/ISE/switch/router/vWLC, Check Point, Meraki, F5, Cloudflare, Mimecast, Delinea, Auth0, GuardDuty, Event Hub and Confluent datasets. Pairs with cribl-search-access, which covers the API and the query budget."
---

# Cribl Lake datasets, and what each one will not tell you

The access skill gets a job running. This one stops you reading the result
wrongly.

Three things first. **Dataset names are exact strings** and inconsistent
(`Okta_Logs_Lake`, `CloudTrail`, `Mimecast`, `Checkpoint_Logs_New`).
**Retention differs per dataset by a factor of fifty**, so one query window
can be fully covered in one dataset and empty by policy in another. And
**Lake usually holds the payload as the vendor sent it**, before any SIEM
normalisation, so the field names are the vendor's, not OCSF.

Every query written from this map stays inside the query budget in
`cribl-search-access` section 2: one named dataset, a field filter before the
first pipe, a window that starts at one hour, bounded output, one job at a
time. The long retention below is a reason to search back in bounded chunks,
not a reason to scan a year in one job. Oversized searches have been taking
the shared Lake down.

## 1. Discover before you trust

This map reflects one workspace on one date. Enumerate on the tenant in
front of you:

```
GET /api/v1/products/lake/lakes/default/datasets
```

gives every dataset and its `retentionPeriodInDays`. Then, per dataset you
plan to use:

```
dataset="<name>" | limit 1
```

over the last 15 minutes, one dataset at a time. Three outcomes, three
meanings. A row: readable and
live. An HTTP 500 "disallowed by permissions": the name is right and the
credential cannot see it, which says nothing about the data. A completed job
with zero rows: either nothing in that hour or the name is wrong, because a
nonexistent dataset also completes with zero rows. Check the name against the
Lake listing character for character, then widen the window one step at a
time, before concluding the feed is dead.

Then profile it:

```
dataset="<name>" | limit 500     piped through field_profile.py
```

A field at 0% exists for some records and is empty for these. A field
missing from the profile does not exist in this sample. Both have been
mistaken for "no activity".

## 2. Dataset inventory and retention

As read from the reference workspace (`main-example-org`):

| Dataset | Retention (days) | Likely content |
|---|---|---|
| `CloudTrail` | 365 | AWS API activity |
| `GuardDuty` | 365 | AWS findings |
| `Okta_Logs_Lake` | 365 | Okta System Log |
| `Auth0_Logs` | 365 | Auth0 tenant logs |
| `Office365_Logs_Lake` | 365 | O365 Management Activity |
| `Eventhub_Lake_Logs` | 365 | Azure Event Hub (Entra sign-ins and Azure activity typically arrive this way) |
| `Mimecast` | 365 | Mail gateway |
| `Delinea_Logs` | 365 | Secret Server / PAM |
| `Confluent_Lake` | 365 | Kafka-delivered data, check contents |
| `Windows_Event_Logs` | **7** | Windows Security and related channels |
| `Checkpoint_Logs_New` | 90 | Check Point firewall |
| `Cisco_ASA_Logs` | 90 | ASA syslog |
| `Cisco_Firewall_Logs` | 90 | FTD |
| `Cisco_ISE_Logs` | 90 | ISE (RADIUS, posture, NAC) |
| `Cisco_Router_Logs`, `Cisco_Switch_Logs`, `Cisco_vWLC_Logs`, `Meraki_Switch_Logs` | 90 | Network device syslog |
| `F5_onprem_LoadBalancer_Logs` | 90 | F5 |
| `Cloudflare_Logs` | 90 | Cloudflare |
| `default_logs`, `default_events` | 30 | Catch-all; check here when a source seems missing |
| `cribl_logs`, `cribl_metrics` | 30 | Cribl's own platform logs |
| `Test_dataSet` | 14 | Ignore |

**Windows at 7 days is the trap that matters most.** Lateral movement,
DCSync, scheduled-task persistence and logon-type questions all live there.
Anything older than a week is not retained in Lake. If the incident started
earlier, Lake cannot answer it; go to the SIEM or the endpoint.

The 365-day datasets are often the reason to come here at all: they usually
outlast SIEM hot retention.

## 3. Lake versus the SIEM copy

These datasets line up one for one with the sources a downstream SIEM sees
(on the reference estate, the SentinelOne SDL sources in `s1-log-sources`).
That makes Lake a control:

A field empty in the SIEM and populated in Lake means the pipeline or the
SIEM parser dropped it. Several sources that are opaque in SDL (ISE, Cisco
switches, vWLC, Auth0, GuardDuty) may be readable here. Profile the Lake copy
before telling anyone a question cannot be answered.

A record in Lake and absent from the SIEM means it was filtered, sampled or
routed elsewhere on the way. That is a pipeline finding in its own right,
worth raising separately from the incident.

Counts will not match exactly between the two. Compare presence and field
population, not totals.

## 4. Time

Every row has `_time` in epoch seconds. What it represents depends on how the
pipeline set it: event time if the source's timestamp was parsed, arrival
time if not. Check before any time-sensitive conclusion by projecting
`_time` next to the vendor's own timestamp:

| Dataset | Vendor event time |
|---|---|
| CloudTrail | `eventTime` |
| Okta | `published` |
| Office 365 | `CreationTime` (UTC, no zone suffix) |
| Windows | `TimeCreated` / `SystemTime` |
| Entra via Event Hub | `time`, or `createdDateTime` inside `properties` |
| Syslog-based devices | header timestamp in `_raw`, often device-local time with no zone |

If they disagree by more than a few seconds, `_time` is ingest time. AWS
delivery lag has run to hours; filtering on `_time` then selects by arrival
and resurfaces old events as new. Filter with a `_time` window widened by the
observed lag (hours, not days) and apply the precise window on the vendor
field.

`source` on Lake rows is the S3 object path the row was read from. It is not
the originating host.

## 5. Per-dataset notes

Field names below are the vendors' native schema. Confirm each with the
profiler before you filter on it: a pipeline can flatten, rename or drop
fields, and a filter on a name that is not there returns zero without error.
If the JSON sits only in `_raw`, use `parse_json(_raw)` and read from that.

### CloudTrail

`eventName`, `eventSource`, `sourceIPAddress`, `userIdentity.arn`,
`userIdentity.type`, `userIdentity.userName`, `recipientAccountId`,
`errorCode`, `errorMessage`, `userAgent`, `requestParameters`,
`responseElements`, `eventTime`.

A **failed** `ConsoleLogin` usually has no `errorCode`. The outcome is in
`responseElements.ConsoleLogin` (`Success` / `Failure`). Scoring on
`errorCode` alone marks failed console logons as successes.

`sourceIPAddress` can be an AWS service name (`ec2.amazonaws.com`) rather
than an address. Exclude those before any address aggregation.

For IAM Identity Center events, `recipientAccountId` is the management
account. The account a credential was issued for sits in
`serviceEventDetails` or `requestParameters`; grouping on the recipient
under-counts affected accounts.

S3 data events (`GetObject`) are commonly not enabled. Seeing `ListBuckets`
and nothing after it does not show that nothing was read.

### Okta_Logs_Lake

`eventType`, `actor.alternateId`, `client.ipAddress`,
`client.geographicalContext`, `client.userAgent.rawUserAgent`,
`outcome.result`, `outcome.reason`, `target`, `authenticationContext`,
`securityContext`, `published`.

**`outcome.result` can invert meaning.** `security.request.blocked` records
`SUCCESS`: the block succeeded. Always read outcome with `eventType`.

`ABANDONED` on an MFA push means sent and never actioned. A query that scores
only `FAILURE` misses MFA fatigue entirely.

Rate-limit events (`system.client.rate_limit.notification`,
`system.operation.rate_limit.violation`) separate a spray (seconds-long
burst) from a noisy integration (sustained over days) by shape, not volume.

### Office365_Logs_Lake

`Operation`, `UserId`, `ClientIP`, `Workload`, `ResultStatus`,
`ObjectId`, `RecordType`, `CreationTime`.

For account abuse the operations that matter are `New-InboxRule`,
`Set-InboxRule`, `Set-Mailbox` (forwarding), `Add-MailboxPermission`,
`Consent to application`, `Add member to role`, and eDiscovery searches.
Their absence across a user's full window is a strong negative and worth
stating, once retention has been confirmed to cover it.

`ClientIP` can carry a port suffix or brackets on IPv6. Normalise before
joining on address.

### Eventhub_Lake_Logs

Mixed content: Entra sign-ins, audit, and Azure activity can share it. Split
by `category` first (`SignInLogs`, `NonInteractiveUserSignInLogs`,
`AuditLogs`, `MicrosoftGraphActivityLogs`). Useful fields under
`properties`: `userPrincipalName`, `ipAddress`, `status.errorCode`,
`riskLevelDuringSignIn`, `conditionalAccessStatus`, `deviceDetail`,
`appDisplayName`, `location`.

A location that reads `UK South` or `Japan East` is an Azure region on a
service-side record, not a user location, and not impossible travel.

`deviceDetail.deviceId` constant across a session is the quickest way to show
one managed device throughout.

### Windows_Event_Logs

7-day retention; see section 2.

`EventID` (sometimes `EventCode`, depending on collector), `Computer`,
`TargetUserName`, `SubjectUserName`, `IpAddress`, `LogonType`,
`TaskContent`. Check whether `EventID` is a number or a string before
comparing; Cribl coerces simple equality, but `in()` lists and joins may not.

4662 with the replication GUID `1131f6ad-9c07-11d1-f79f-00c04fc2dcd2` is
DCSync; a non-computer subject account is what makes it malicious. 4698
carries the task XML in `TaskContent`.

### Network devices (ASA, FTD, Check Point, ISE, switches, routers, vWLC, Meraki, F5)

Syslog. Expect the useful data in `_raw` unless the pipeline parsed it.
Profile first. If only `_raw` is populated, use `extract()` with anchored
regexes, and remember `contains` on an address is a substring match.
Regex and substring work over `_raw` is among the heaviest things this
Search group runs, so put an equality filter (`dataSource`, host, a parsed
field) before the pipe and keep these windows to hours.

Device timestamps are frequently local time with no zone. Establish the
offset against an event you can pin from another source before building a
timeline.

ISE is the dataset that maps an address to a user and MAC at a point in
time. If it is readable here and opaque in the SIEM, it is often the fastest
route from "this IP" to "this person".

### Cloudflare_Logs, Mimecast, Delinea_Logs, Auth0_Logs, GuardDuty

Profile before use; schemas depend on which log types were enabled at the
vendor. For Delinea, separate the field naming the **secret** from the field
naming the **user** who accessed it; SIEM mappings have been seen to put the
secret name in an actor field.

### cribl_logs

Cribl's own platform logs, including the leader's API access log. Fields
seen: `message`, `method`, `url`, `src`, `user`, `time`, `instance`,
`service`, `level`, `channel`, `cid`, `requestId`. `src` and `user` are only
on a minority of rows (API access lines), so filter on `isnotempty(url)`
first. This is where to look if
the question is "did anyone change the pipeline" or "who used this API
credential". It is also where your own hunting queries appear.

## 6. Joining across datasets

**Address** is the most reliable key. Normalise first: strip ports and
brackets, collapse IPv6 to /64 (privacy addressing rotates the host part),
and IPv4 to /24 for site-level questions.

**Identity** rarely matches across vendors. An Okta login, an O365 UPN, an
IAM user and a Windows SAM name for one person look nothing alike. Match on
email local-part or surname, then confirm with a second fact (same address,
same minute).

**Time** joins are safe within a dataset and dangerous across them until
section 4 has been checked on both sides.

`join kind=inner` works server-side, but do not run it across datasets.
Pull each side as its own bounded, filtered job, one after the other, and
join locally.

## 7. Which dataset answers which question

| Question | Go to |
|---|---|
| Who signed in, and did it work | `Okta_Logs_Lake`, then `Eventhub_Lake_Logs` sign-ins |
| What happened in AWS | `CloudTrail`; `GuardDuty` for AWS's own view |
| Mail rules, forwarding, consent, mailbox access | `Office365_Logs_Lake` |
| Inbound phishing delivery | `Mimecast` |
| Which user had this internal IP | `Cisco_ISE_Logs`, `Cisco_vWLC_Logs` |
| What crossed the perimeter | `Checkpoint_Logs_New`, `Cisco_Firewall_Logs`, `Cisco_ASA_Logs` |
| Web-facing attack traffic | `Cloudflare_Logs`, `F5_onprem_LoadBalancer_Logs` |
| Privileged secret access | `Delinea_Logs` |
| Lateral movement, DCSync, persistence on hosts | `Windows_Event_Logs`, **last 7 days only** |
| Anything older than SIEM retention | the 365-day datasets above |
| Whether the log pipeline itself was touched | `cribl_logs` |

## 8. Standing cautions

Prove a negative before recording it. Run the same filter against a value
you know is present, confirm retention covers the window, and confirm the
dataset was readable.

Base-rate before attributing. NAT egress, VPN concentrators, scanners and
shared SaaS ranges look hostile until you count how many other users or
hosts do the same.

An aggregation point is not a host. An address carrying hundreds of
accounts supports no per-host conclusion.

Stay inside the query budget. A question that seems to need a wide,
unfiltered scan is a question that needs a sharper filter first. If Search
slows or times out mid-hunt, stop and use the `.cancel` procedure in
`cribl-search-access` section 2.