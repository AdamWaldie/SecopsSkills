---
author: Adam Waldie
name: "exabeam-log-sources"
description: "Per-tenant Exabeam New-Scale discovery (sources, parsing, retention, coverage, field population) and the field map per product. Use for any Exabeam hunt or IOC sweep, a new tenant, a source choice, or unexpected zero rows."
---

# Exabeam log sources: discover the tenant, then trust the map

The access skill gets you connected. This one is about asking the right field
of the right product for the tenant in front of you, and not drawing the
wrong conclusion from what comes back.

The thing to take from this skill: **every tenant is a separate mapping
exercise.** Which products are collected, which parsers handle them, which
fields those parsers fill, how far back retention goes and how late each
source lands all differ customer to customer. Section 0 answers those
questions in a few minutes. Its output goes in the case folder
(`00_case/environment.md`) and outranks anything general written below.

Pairs with `exabeam-data-access`, which holds the API contract, the filter
grammar and `exa_client.py`. Every command below uses that client.

Sourcing: sections marked field-confirmed were observed on a live UK MSSP
customer tenant in November 2026. They show what to look for, not what every
tenant will have. Where the tenant disagrees, trust the tenant, write the
difference into `environment.md`, and correct this file if a second tenant
agrees.

## 0. Discovery per environment

Run this at the start of every case, including on tenants you've worked
before. Parsers get updated, collectors stop, and retention moves. Write the
results to `00_case/environment.md` using the template in 0.7.

### 0.1 What is collected, and is it parsed

```bash
python3 exa_client.py inventory --hours 24
```

One row per vendor, product and parse state, with volume and the newest event
time. Read it three ways.

A product with `parsed: false`, or a row with no vendor or product, is raw
text only. No field filter will ever match it; quoted free text is the only
way in. Find out what it is before the hunt (0.4).

A `last_event` hours or days old means a source that has stopped, not a quiet
one. Note it.

Low-volume products are easy to dismiss and often the most useful. On the
field-confirmed tenant, the Exabeam `Correlation Rule` and `NG Analytics`
products were the record of detections firing, and `Audit Log` the record of
admin and API key activity.

Then list the event types behind the products you care about:

```bash
python3 exa_client.py search 'product=="<product>"' --hours 24 \
  --fields "msg_type,activity_type,count(*) as n" --group msg_type,activity_type --order "count(*) DESC" --limit 200
```

`msg_type` names the parser that handled the event, and it's the most
precise handle you have on "which kind of event is this". `activity_type` is
Exabeam's normalised class, and it's coarser and sometimes wrong (section 4).

### 0.2 Retention and daily coverage

```bash
python3 exa_client.py coverage '' --days 200 --workers 8
python3 exa_client.py coverage 'product=="<product>"' --days 60
```

One query per UTC day, run in parallel, because the API has no time
bucketing. Find the day volume steps up to its normal level: that's where
usable retention starts, whatever the oldest searchable event says.
Field-confirmed: full retention began in early June, but a sparse residue
dated back to the previous November (a few hundred thousand events against
roughly 90 million a day) was still searchable. A window inside the residue
returns hits and looks covered. It isn't.

For the products that matter to the case, look for days at zero or far below
their neighbours. Those are collector gaps, and nothing inside them can be a
negative.

Then measure ingest lag for the cloud sources, since the last hour of them is
always incomplete:

```bash
python3 exa_client.py search 'product=="<product>"' --hours 1 --ago 2 --fields approxLogTime,ingest_time \
  --order "approxLogTime DESC" --limit 50000 --json > lag.json
python3 -c "import json;r=json.load(open('lag.json'));l=sorted((x['ingest_time']-x['approxLogTime'])/6e7 for x in r if 'ingest_time' in x);print('median',l[len(l)//2],'p95',l[int(.95*len(l))],'max',l[-1],'minutes')"
```

Sample an hour that ended two hours ago (`--ago 2`). Sampling the newest
events understates lag, because the late ones haven't arrived yet. Aggregates
can't subtract, so lag has to be computed locally. Field-confirmed
medians and worst cases are in `exabeam-data-access` section 8: Microsoft 365
sat at a 30-minute median with an hour-long tail.

### 0.3 Which fields each product fills

```bash
python3 exa_client.py population '' --hours 24 \
  --fields user,src_user,dest_user,email_address,user_upn,user_id,src_host,dest_host,host,origin_name,src_ip,dest_ip,outcome,result,error_code,action,event_code,operation,process_name,process_command_line,url,session_id
```

`count(field)` against `count(*)`, per product, over a day. A dot means the
field is never filled for that product. This table is the field map for the
tenant, and it's the first thing to check when a filter returns nothing
against data you know is there. Add any field you're about to hunt on. A
field the schema doesn't know fails loudly ("Field X is unknown"); a field
the schema knows but this product never fills fails silently, which is why
the table matters.

Narrow it for a specific question, for example sign-ins:

```bash
python3 exa_client.py population 'activity_type=="app-login" OR activity_type=="endpoint-login"' --hours 24 \
  --fields user,email_address,user_upn,user_id,src_ip,outcome,error_code,device_name --group product,msg_type
```

### 0.4 What the unparsed events are

```bash
python3 exa_client.py search 'parsed:false' --hours 1 --fields rawLogs --limit 3000 --json > unparsed.json
python3 -c "
import json,collections
c=collections.Counter()
for r in json.load(open('unparsed.json')):
    p=r['rawLogs'][0].split()
    c[' '.join(p[3:5]) if r['rawLogs'][0].startswith('<') and len(p)>5 else r['rawLogs'][0][:40]]+=1
[print(v,k) for k,v in c.most_common(20)]"
```

That groups RFC 5424 syslog by sending host and application. Unparsed events
carry no vendor, product, host or origin fields at all, only `rawLogs`, so
this is the only way to say what they are. Field-confirmed: 3.3 million a day
of vCenter appliance service logs, including the vCenter SSO identity
service. vCenter SSO sign-ins were therefore searchable only as free text.

### 0.5 Where users normally come from

Most "suspicious address" noise in sign-in hunting is the customer's own
egress. The API can't collapse addresses to a /24, so pull and aggregate
locally:

```bash
python3 exa_client.py search 'activity_type=="app-login" AND outcome=="success" AND NOT src_ip:null' --hours 24 \
  --fields "src_ip,count(distinct email_address) as users,count(*) as n" --group src_ip --order "count(distinct email_address) DESC" --limit 50000 --json > egress.json
python3 -c "
import json,collections,ipaddress
agg=collections.defaultdict(lambda:[0,0])
for r in json.load(open('egress.json')):
    if 'src_ip' not in r: continue
    ip=ipaddress.ip_address(r['src_ip']); net=ipaddress.ip_network(f\"{ip}/{24 if ip.version==4 else 48}\",strict=False)
    agg[str(net)][0]+=r['users']; agg[str(net)][1]+=r['n']
for net,(u,n) in sorted(agg.items(),key=lambda x:-x[1][0])[:15]: print(f'{net:22s} users~{u:5d} signins={n}')"
```

Grouping includes a null row unless the filter excludes it, and the null
comes back with no `src_ip` key at all, hence `NOT src_ip:null` and the
guard. Summing distinct users per address over-counts users who appear on several
addresses in the same block, so treat the figure as an upper bound. Networks
with many users are egress: offices, a cloud proxy, a VPN pool or a mobile
carrier. Attribute each one before using it as an exclusion.

### 0.6 Detection state

```bash
python3 exa_client.py rules
```

Every correlation rule with enabled state, test mode and when it last fired.
Note rules that are disabled, in test mode or auto-disabled. A hunt that
assumes "a rule would have caught this" needs the rule to be on.

### 0.7 environment.md template

```
# <Customer> Exabeam environment profile
Discovery <UTC time> by <analyst>, tenant <sub_code>, region <api host>. Counts are last 24h unless stated.

## Products
| Vendor / product | Parsed | Events 24h | Last event | Notes |
## Unparsed
What the parsed:false volume is, by sending host and application.
## Retention and coverage
Usable retention from <date>. Residue back to <date>. Gaps: <product, dates>.
## Ingest lag
| Product | Median | Worst seen |
## Field map
Population table from 0.3, plus the identity field per product (section 4).
## Egress and known-good networks
| Network | What it is | Evidence |
## Detection state
Rules disabled, in test mode or auto-disabled that bear on the case.
## Quirks
Anything that contradicts exabeam-log-sources, with the query that showed it.
```

## 1. Coverage before you record a negative

A clean result only means something if the product that would have recorded
the activity was collected, parsed, filling the field you filtered on, and
sending through the window. Four checks, reported alongside the result:

1. The control. The same filter shape returns a known-present value in the
   same product and window.
2. Population. The field you filtered on is filled for that product (0.3).
3. Daily coverage. The product has no gap across the window (0.2).
4. Lag. The window ends far enough back that late events have landed.

For a question rather than an indicator ("would we see DNS to this domain?"),
find every product that could answer it first:

```bash
python3 exa_client.py population 'url:"*" OR web_domain:"*" OR activity_type=="dns-traffic"' --hours 24 \
  --fields url,web_domain,domain,dest_ip --group product,activity_type
```

Build the equivalent for process execution, VPN logons or firewall egress
from the table in section 6.

## 2. The common information model

New-Scale normalises every parsed event into one schema. The fields below
exist on every tenant; whether a product fills them is what 0.3 tells you.

| Concept | Fields | What to know |
|---|---|---|
| Source of the event | `vendor`, `product`, `msg_type`, `landscape` | `msg_type` is the parser. Hunt by it when `activity_type` is wrong or missing. |
| Event class | `activity_type`, `activity`, `subject`, `event_code`, `operation` | `activity_type` is null on about 3% of events, including whole email tables (section 4). |
| Verdict | `outcome` | Normalised to `success`, `fail` or null. Read this, not `result`. |
| Vendor result | `result`, `result_code`, `error_code`, `failure_reason`, `action` | Vendor-specific, and `result` in particular means different things per product. |
| Identity | `user`, `src_user`, `dest_user`, `email_address`, `user_upn`, `user_id`, `domain` | Which one is filled is per product. Cloud sources often leave `user` empty. |
| Host | `host`, `src_host`, `dest_host`, `device_name`, `origin_name` | `host` can be the endpoint or the log server that forwarded the event. |
| Address | `src_ip`, `dest_ip`, `src_translated_ip`, `dest_translated_ip`, `origin_ip` | IP-typed: exact match or range, no CIDR. |
| Process | `process_name`, `process_path`, `process_command_line`, `parent_process_id`, `process_guid` | |
| Time | `approxLogTime`, `time`, `raw_log_time`, `ingest_time` | The search window uses `approxLogTime`. Units differ (`exabeam-data-access` section 3). |
| Enrichment | `geo_src_ip`, `src_external_country`, `is_ioc`, `ioc_*`, `rarity_*` | `geo_src_ip` is an object with city, country, isp, latitude and longitude. |
| Raw | `rawLogs`, `rawLogIds`, `customFieldsJSON`, `metadataFieldsJSON` | `rawLogs` is a list of strings. Custom parser fields are queried as `c_<name>`. |

Names from the legacy Data Lake and Advanced Analytics schema don't all
carry over. Field-confirmed: `process_args`, `dest_process`, `raw_log`,
`user_name` and `@timestamp` are unknown (loud failure); `src_user` and
`event_id` exist but are sparsely filled. Translate before reusing older
content:

| Legacy | New-Scale |
|---|---|
| `process_args` | `process_command_line` |
| `dest_process` / `src_process` | `process_name` / parent fields |
| `@timestamp` | `approxLogTime` |
| `raw_log` | `rawLogs` |
| `event_id` | `event_code` (string: `event_code=="4624"`) |
| `src_user` as the actor | depends on product; check 0.3 |

## 3. Discover before you trust a field

The population table in 0.3 is the general answer. For one field in one
product:

```bash
python3 exa_client.py search 'product=="<product>"' --hours 24 --fields "count(*) as total,count(<field>) as filled"
```

`filled == 0` means the field exists and is empty here, not that nothing
happened. Null fields are dropped from each row, so a missing key in a raw
pull says the same thing.

Then check what the field holds before relying on its name. Pull a few rows
with the field and `rawLogs`, and find which raw element it was parsed from.
That's how the Entra `result` and the Windows `user` traps in section 4 were
found.

## 4. Field maps by product

Field-confirmed on one tenant. Treat each map as the first hypothesis for
another tenant, and confirm it with 0.3 before you rely on it.

### Windows Security (`Event Viewer - Security`)

| Concept | Field | Source in the raw event |
|---|---|---|
| Event ID | `event_code` (string) | EventID |
| Account logged on (4624) | `user`, and the same value in `dest_user` | TargetUserName |
| Domain | `domain` | TargetDomainName |
| Machine the event came from | `host`, `dest_host` | Computer |
| Remote workstation | `src_host` | WorkstationName on about 80% of 4624s; something else on the rest |
| Remote address | `src_ip` | IpAddress |
| Logon type | `login_type` (number: `login_type:3`) | LogonType |
| Verdict | `outcome` | |

On a 4624, `user` is the target account, not the subject. `src_user` is
filled on about 14% of Security events; confirm which raw element it maps to
for the event IDs you hunt before reading it as the actor. `result` held the
audit keywords mask (`0x8020000000000000`), which is not a result.

Useful `activity_type` mappings seen: 4688 `process-create`, 4624
`endpoint-login`, 4634 `endpoint-logout`, 4769 and 4776
`endpoint-authentication`, 4662 `ds_object-modify`, 4703
`user-privilege-modify`, 5156 `network-session`.

### Windows PowerShell (`Event Viewer - PowerShell`)

Field-confirmed: 13 million events a day, nearly all event 800 (pipeline
execution) and 600, parsed by a parser named for the DNS Server log
(`microsoft-evdnsserver-xml-process-create-success-800-1`) and typed
`endpoint-notification`. A hunt on `activity_type=="process-create"` misses
all of them. Hunt PowerShell by `product` and `event_code`, with the command
in `process_command_line` (98% filled).

Event 4104 (script block logging) was absent entirely. Check for it on every
tenant before promising script block coverage:

```bash
python3 exa_client.py search 'event_code=="4104"' --days 7 --fields "product,msg_type,count(*) as n" --group product,msg_type
```

### Entra ID sign-ins (`Azure AD Sign-In Logs`)

| Concept | Field |
|---|---|
| User | `email_address` (UPN), `user_id` (object GUID). `user` and `user_upn` are empty. |
| Verdict | `outcome` with `error_code` (`"0"` is success) |
| Conditional Access | `result`: `success`, `notApplied` or `failure` |
| Address | `src_ip` |
| Location | `location` (a JSON string with city, state, country), `country_code`, `geo_src_ip` |
| Device | `device_name` (about 60%) |
| Session | `session_id` |
| Application, client | `app`, `user_agent` |

Two traps here, both silent. Every sign-in, successful or not, carried the
msg_type `microsoft-windows-sk4-app-login-fail-signin`, so filtering on "fail"
in `msg_type` selects everything. And `result` is the Conditional Access
outcome, not the sign-in result: 168 failed sign-ins in a day carried
`result: success`, and 3,810 successful ones `notApplied`. Use `outcome` and
`error_code`.

`location` is a string, so token-match into it (`location:"London"`) rather
than expecting nested fields.

Error codes seen most: `50126` bad password, `50053` account locked or sign-in
from a blocked address, `50140` "keep me signed in" interrupt, `53003` blocked
by Conditional Access, `50074` strong authentication required, `50097` device
authentication required, `50133` session invalid after a password change.
The interrupts (`50140`, `50074`) are part of normal flows and shouldn't be
read as attacks on their own.

### Microsoft 365 (`Microsoft 365`)

`user` was empty. Identity sits in `user_upn` and `email_address` (both UPNs
on `UserLoggedIn`), with `user_id` on some workloads. `operation` holds the
audit operation on 96% of events. The mail flow events (`email-send`,
`email-receive`) carry no `operation`, so filter those by `activity_type`.

`CrmDefaultActivity` (Dynamics) was the largest single operation by far.
Exclude it from estate-wide counts or it drowns everything else.
`MailItemsAccessed` (`mailbox-item-read`) was present, which makes mailbox
access questions answerable. `result` carries `Success` with a capital, and
`outcome` the normalised value.

### Microsoft Defender (`Microsoft Defender`)

Not endpoint telemetry on the field-confirmed tenant. About 97% was Defender
for Office email hunting data (EmailUrlInfo, failed sends) with no
`activity_type` at all, plus small volumes of IdentityInfo, UrlClickEvents
(`http-session`) and Defender alerts (`alert-trigger`). Identity and host
fields were almost entirely empty. Process and device questions had to go to
Windows Security (4688) or to Defender itself through `defender-data-access`.
Check which Defender tables a tenant forwards (0.1, `msg_type`) before
assuming either way.

### Check Point (`Check Point NGFW`, `SmartDefense`)

`host` held one value estate-wide: the log server. The gateways were in
`origin_name` and `origin_ip`. Grouping by `host` to find which gateway saw
something returns one row and tells you nothing.

`src_host` (about a third) and `user` (under a tenth) come from Identity
Awareness and are sparse. `action` and `outcome` are always filled, and
`msg_type` separates accept, drop, bypass and decrypt events, which is the
quickest way to split allowed from blocked traffic. NAT is in
`src_translated_ip` and `dest_translated_ip`.

### Other products seen

Cisco Meraki (`Cisco Network Security`, msg_type `cisco-mma-*`): addresses
filled, `url` on about a quarter, `user` empty. `host` is the reporting
device.

Citrix Gateway: `user` on about a quarter to a third, `src_ip` on half;
`vpn-session` and `app-notification` events. Citrix Web App Firewall:
addresses, no identity.

VMware: parsed `vCenter` and `VMware ESXi` events fill `user` on a minority
of events. Unparsed vCenter appliance logs (0.4) hold the SSO service.

Azure Monitor: mixed resource logs with `operation`, `src_ip`, and for
storage, `file_path` and `url`. Azure Key Vault: `src_ip`, `operation`,
`result` and `user_agent` fully filled; secret reads are `secret-read`.

Qualys: scan results with `src_host` and `dest_host` filled. Ingest lags by
up to an hour.

Exabeam itself: `Correlation Rule` and `NG Analytics` are detections firing,
with `user`, `src_ip` and `dest_host` on a minority. `Audit Log` is admin
and API key activity.

## 5. Joining across products

Address is the most reliable key. Remember NAT: firewall `src_ip` may be
internal while the cloud sees `src_translated_ip`. Collapse IPv6 to the /64
and IPv4 to the /24 locally for site-level questions.

Identity rarely matches across products as stored. Windows holds the
sAMAccountName in `user`; Entra holds the UPN in `email_address` and the
object GUID in `user_id`; Microsoft 365 holds the UPN in `user_upn`. Match on
the UPN's local part against the SAM name, then confirm with a second fact.
Use `==` on the exact value once you have it; token matching on a short name
pulls in every account that shares a token.

Time joins are safe within a product. Across products, check each side's
lag first (0.2).

## 6. Which product answers which question

Field-confirmed starting points. Confirm with 0.1 and 0.3 on each tenant.

| Question | Go to |
|---|---|
| Who signed in to Microsoft 365 or Entra, and did it work | Entra sign-ins: `outcome`, `error_code` |
| Who logged on to a Windows host, from where | Windows Security 4624/4625: `user`, `src_ip`, `src_host`, `login_type` |
| What ran on a host | Windows Security 4688, PowerShell 800 by `event_code` |
| PowerShell script content | 4104, if the tenant collects it (it may not) |
| Mailbox access, rules, sharing | Microsoft 365 by `operation` |
| What a host talked to | Check Point and Meraki: `src_ip`, `dest_ip`, `action` |
| VPN sessions | Citrix Gateway `vpn-session` |
| vCenter administration and SSO | parsed vCenter, then free text over unparsed vCenter logs |
| Did a detection fire | `exa_client.py rules`, the `Correlation Rule` product, Threat Center alerts |
| What an analyst or API key did in Exabeam | `Audit Log` |

## 7. Standing cautions

Prove a negative before recording it: control, population, coverage, lag.
Most filter mistakes in this platform return a clean zero.

Base-rate before attributing. Shared egress, VPN pools, scanners and
monitoring accounts look like hostile behaviour until you count how many
other users and hosts do the same thing.

A log server is not a host. When `host` has one or two values across a
firewall product, it's the collector, and the device that saw the traffic is
elsewhere (`origin_name`).

An empty field is not an absent event. Cloud products often leave `user`
empty and put identity somewhere else. Check 0.3 before concluding that a
user did nothing.