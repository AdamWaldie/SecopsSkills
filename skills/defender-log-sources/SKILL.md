---
author: Adam Waldie
name: "defender-log-sources"
description: "Per-tenant/workspace discovery (XDRInternals, az, portal), coverage checks before negatives, and the field map for Defender XDR and Sentinel tables. Use for any AH or Sentinel KQL, IOC sweep, new tenant or unexpected zero rows."
---

# Defender Advanced Hunting schema: discover the tenant, then trust the map

The access skill gets you connected. This one is about writing the right
query for the tenant in front of you and not drawing the wrong conclusion
from what comes back.

The most important thing to take from this skill: **every tenant is a
separate mapping exercise.** Licensing, onboarding state, which Sentinel
workspace is attached, which connectors feed it, and which generation of a
renamed table is live all vary tenant to tenant. Section 0 is the discovery
pass that answers those questions in a couple of minutes. Its output goes in
the case folder (`00_case/environment.md`) and outranks anything general
written below.

Sourcing: sections marked field-confirmed were observed on live MSSP
customer tenants and workspaces (October 2026). Everything else comes from
Microsoft's published schema reference and changelog (checked September
2026). Where the two disagree on a tenant, trust the tenant, and if the same
disagreement shows up on a second tenant, correct this file.

## 0. Discovery per environment

Run this at the start of every case, including on tenants you've worked
before. It costs seconds and catches the rename and licensing traps before
they cost an hour. Write the results to `00_case/environment.md` using the
template at the end of this section. The method depends on the access path
from `defender-data-access`:

| Path | Defender tables | Sentinel tables |
|---|---|---|
| A. XDRInternals container | `Get-XdrAdvancedHuntingTableSchema` for the list, `HasData` flag and hot/cold retention; then the 0.1 query through `xdr_hunt.ps1` | 0.2 query through `xdr_hunt.ps1` (workspace selected from `.env`) |
| B. az CLI | n/a | `Usage` footprint (0.2b), never the ARM `/tables` catalogue |
| C. Portal | 0.1 query in Advanced Hunting | 0.2 query in Advanced Hunting |

On path A, `HasData` is a quick hint, not proof. The 0.1 counts are the
definitive answer.

### 0.1 Which XDR tables are populated

```
union isfuzzy=true withsource=Tbl
  AlertInfo, AlertEvidence,
  DeviceInfo, DeviceProcessEvents, DeviceNetworkEvents, DeviceFileEvents, DeviceRegistryEvents,
  DeviceEvents, DeviceLogonEvents, DeviceImageLoadEvents,
  IdentityLogonEvents, IdentityDirectoryEvents, IdentityQueryEvents, IdentityInfo, IdentityEvents, IdentityAccountInfo,
  EntraIdSignInEvents, EntraIdSpnSignInEvents, AADSignInEventsBeta, AADSpnSignInEventsBeta,
  EmailEvents, EmailAttachmentInfo, EmailUrlInfo, EmailPostDeliveryEvents, UrlClickEvents, CampaignInfo,
  CloudAppEvents, GraphAPIAuditEvents, OAuthAppInfo,
  MessageEvents, MessagePostDeliveryEvents, MessageUrlInfo, CallActivityEvents
| where Timestamp > ago(1d)
| summarize N=count(), Last=max(Timestamp) by Tbl
| project x=1, Tbl, N, Last
| order by Tbl asc
```

`isfuzzy=true` lets the query run when some tables don't exist. A table
missing from the output is either absent from the schema or empty in the
last day; the schema browser in the portal (or a direct `<Table> | take 1`)
tells you which. Record both kinds. Field-confirmed: on a tenant past the 19
October 2026 retirement, `AADSignInEventsBeta` and `AADSpnSignInEventsBeta`
had gone from the schema entirely, and `IdentityEvents` was listed but
returned nothing.

### 0.2 Which Sentinel tables are attached

When a Sentinel workspace is onboarded to the Defender portal, its tables
appear in Advanced Hunting under "LogManagement", "Microsoft Sentinel",
"Custom Logs" and "Security and Audit". They use `TimeGenerated`, not
`Timestamp`, so they need their own pack:

```
union isfuzzy=true withsource=Tbl
  SigninLogs, AADNonInteractiveUserSignInLogs, AADServicePrincipalSignInLogs, AADManagedIdentitySignInLogs,
  AuditLogs, AADUserRiskEvents, AADRiskyUsers, OfficeActivity,
  CommonSecurityLog, SecurityEvent, Syslog, SecurityAlert, SecurityIncident,
  AzureActivity, IntuneDevices, BehaviorAnalytics, ThreatIntelIndicators
| where TimeGenerated > ago(1d)
| summarize N=count(), Last=max(TimeGenerated) by Tbl
| project x=1, Tbl, N, Last
| order by Tbl asc
```

### 0.2b Sentinel footprint over az (path B)

```
az monitor log-analytics query -w <CustomerId> --timespan P30D -o json --analytics-query "Usage | summarize GB=round(sum(Quantity)/1000.0,2), LastSeen=max(TimeGenerated) by DataType | order by GB desc"
```

`Usage` is the metering table: it lists every table that billed data in the
window, with volume and last ingestion, without scanning the data. ARM's
`/tables` endpoint returns the whole Log Analytics catalogue (around 600
tables) for every workspace and says nothing about what's populated.
Telling whether a workspace is Sentinel-enabled: `SecurityIncident` or
`SecurityAlert` in the footprint.

Then list the custom tables (`*_CL`) from the footprint or the portal schema
browser under "Custom Logs" and add any that look relevant (proxy, ZTNA, firewall, AI
gateway) to a second fuzzy union. Custom tables are where a tenant's
third-party telemetry lives, and no general document can predict them.

### 0.3 Where users normally come from

Most "suspicious IP" noise in sign-in hunting is the tenant's own proxy or
office egress. Identify it before hunting:

```
EntraIdSignInEvents
| where Timestamp > ago(1d) and ErrorCode == 0 and isnotempty(IPAddress)
| summarize Users=dcount(AccountObjectId), N=count(), Cty=make_set(Country,3)
    by Net=iff(IPAddress contains ":", strcat_array(array_slice(split(IPAddress,":"),0,2),":"), format_ipv4_mask(IPAddress,24))
| top 15 by Users desc
| project x=1, Net=strcat("net ", Net), Users, N, Cty
```

Networks with many distinct users are egress: a cloud proxy, offices, or a
mobile carrier. Attribute each one before using it as an exclusion. A range
with a high user count and very low sign-in volume is often a SaaS
integration rather than people (filter by `Application` to tell), and
shouldn't be excluded blindly. For a single IP, a 30-day history
(`summarize dcount(AccountObjectId), count(), min(Timestamp)`) separates
long-standing egress from something that appeared during the incident.

Field-confirmed: on a Zscaler-fronted tenant the top networks were all in
165.225.0.0/16, 170.85.0.0/16, 136.226.0.0/16 and 147.161.0.0/16 across
several countries. Every Safe Links click in the incident came from those
ranges. Zscaler's published ranges are longer than this list, so check them
rather than hard-coding four /16s.

### 0.4 environment.md template

```
# <Customer> environment profile
Discovery <UTC time> by <agent>, tenant <id>, workspace <name> (<id>). Counts are last 24h.

## XDR tables
| Table | Rows 24h | Notes |
## Sentinel tables
| Table | Rows 24h | Notes |
Custom tables in schema: ...
## Sign-in table generation
EntraIdSignInEvents or AADSignInEventsBeta; interactive/non-interactive coverage.
## Egress and known-good networks
| Network | What it is | Evidence |
## Quirks
Anything that contradicts defender-log-sources, with the query that showed it.
```

## 1. Coverage before you record a negative

A clean result only means something if the source that would have recorded
the activity exists, covers the assets in question and was sending during
the window. Field-confirmed on a multi-customer IOC sweep: of 34 workspaces,
only eight held any DNS or URL telemetry, so "no hits" in the other 26 meant
nothing. Run a coverage query for the question before the IOC query, and
report the two together.

**Which sources can answer a DNS/URL question:**

```
union isfuzzy=true
 (DnsEvents | summarize n=count() by T="DnsEvents"),
 (DeviceNetworkEvents | where isnotempty(RemoteUrl) | summarize n=count() by T="DeviceNetworkEvents(RemoteUrl)"),
 (DeviceEvents | where ActionType=="DnsQueryResponse" | summarize n=count() by T="DeviceEvents(DnsQueryResponse)"),
 (ASimDnsActivityLogs | summarize n=count() by T="ASimDnsActivityLogs"),
 (AZFWDnsQuery | summarize n=count() by T="AZFWDnsQuery"),
 (AzureDiagnostics | where Category=="AzureFirewallDnsProxy" | summarize n=count() by T="AzFW DnsProxy"),
 (CommonSecurityLog | where isnotempty(DestinationHostName) or isnotempty(RequestURL) | summarize n=count() by T=strcat("CEF ",DeviceVendor,"/",DeviceProduct))
| where n > 0
```

Build the equivalent for other questions (process execution, VPN logons,
firewall egress) from the tables in section 6.

**Where a vendor's logs live.** Appliance logs can arrive as CEF, Syslog or
a custom table, under different names per customer. Look in all three at
once:

```
union isfuzzy=true
 (CommonSecurityLog | where TimeGenerated > ago(30d) | where DeviceVendor has "<vendor>" or DeviceProduct has "<product>" | summarize n=count(), LastSeen=max(TimeGenerated) by Src="CEF", Key=strcat(DeviceVendor,"/",DeviceProduct), Host=tostring(DeviceName)),
 (Syslog | where TimeGenerated > ago(30d) | where ProcessName has_any ("<proc1>","<proc2>") | summarize n=count(), LastSeen=max(TimeGenerated) by Src="Syslog", Key=ProcessName, Host=HostName),
 (<Vendor>_CL | where TimeGenerated > ago(30d) | summarize n=count(), LastSeen=max(TimeGenerated) by Src="<Vendor>_CL", Key="", Host="")
| top 50 by n
```

Custom table names vary in case between customers (`NetScaler_CL` and
`Netscaler_CL` both seen), so list both spellings in the fuzzy union.

**Which assets report, since when, and with what gaps:**

```
<Table> | where TimeGenerated > ago(45d)
| summarize n=count() by Host=<host column>, bin(TimeGenerated, 1d)
| summarize days=count(), FirstSeen=min(TimeGenerated), LastSeen=max(TimeGenerated), total=sum(n),
    low_days=make_list_if(format_datetime(TimeGenerated,"MM-dd"), n < 1000) by Host
```

Run it over full retention as well as the incident window. Field-confirmed:
a 45-day view showed one appliance "starting" recently; full retention
showed a 173-day gap and two sibling nodes that had stopped sending months
earlier. Missing days don't appear in the first `summarize` at all, so
compare `days` against the window length. The `n < 1000` threshold is a
starting point; set it from the source's normal daily volume.

## 2. Discover before you trust a column

Before relying on a column, confirm it's populated:

```
<Table>
| where Timestamp > ago(1d)
| summarize total=count(), with_field=countif(isnotempty(<Column>))
```

`with_field == 0` means the column exists and is empty here, not that the
activity never happened.

## 3. Tables and columns that have moved

| Old name | New name | Status |
|---|---|---|
| `AADSignInEventsBeta` | `EntraIdSignInEvents` | Old table retired 19 Oct 2026. Field-confirmed absent from schema afterwards. Requires Entra ID P2. |
| `AADSpnSignInEventsBeta` | `EntraIdSpnSignInEvents` | Same migration and date, same field confirmation. |
| `AppFileEvents` | `CloudAppEvents` | Folded in 2021. |
| `DeviceTvmSoftwareInventoryVulnerabilities` | `DeviceTvmSoftwareInventory` + `DeviceTvmSoftwareVulnerabilities` | Split 2021. |
| `AIAgentsInfo` | `AgentsInfo` | Unified schema, July 2026. |

| Table | Old column | New column | Notes |
|---|---|---|---|
| `DeviceInfo` | `DeviceObjectId` | `AadDeviceId` | 2021. |
| Entra sign-in tables | `AadDeviceId` | `EntraIdDeviceId` | Both may be present; `AadDeviceId` being phased out. |
| `IdentityInfo` | `SourceProvider` | `IdentityEnvironment` | `SourceProviders` (plural) is a different, newer column. |
| `EmailEvents`, `EmailAttachmentInfo` | `MalwareFilterVerdict`, `PhishFilterVerdict` | `ThreatTypes` | 2021. |
| `EmailEvents`, `EmailAttachmentInfo` | `MalwareDetectionMethod`, `PhishDetectionMethod` | `DetectionMethods` | 2021; `ThreatNames` added. |
| `EmailEvents` | `FinalEmailAction*` | `EmailAction*` | 2020. |
| `DeviceEvents` ActionType values | `UsbDriveMount`, `UsbDriveUnmount`, `WriteProcessMemoryApiCall` | `UsbDriveMounted`, `UsbDriveUnmounted`, `WriteToLsassProcessMemory` | Value renames; old strings match nothing. |
| `AlertInfo` `DetectionSource`/`ServiceSource` values | `WindowsDefenderAtp`, `MTP` | `EDR`, `Microsoft Defender XDR` | 2021 branding pass. |

**Booleans moved from `1`/`0` to `True`/`False` on 25 February 2026.** The
changelog doesn't enumerate every affected column, so check the declared
type before writing `== 1`.

Newer tables worth knowing exist (seen in a live schema, October 2026):
`GraphAPIAuditEvents` (Graph API calls made in the tenant, high volume),
`OAuthAppInfo` (app registrations and consented apps), `IdentityAccountInfo`,
`CampaignInfo` (MDO campaign grouping), `MessageEvents`,
`MessagePostDeliveryEvents` and `MessageUrlInfo` (Teams messages, the Teams
equivalents of the email tables), `FileMaliciousContentInfo`,
`DisruptionAndResponseEvents`, the `Cloud*Events` family, `ExposureGraph*`,
`DataSecurity*`, `ThreatIntelEntities` and `ConnectorStatusInfo`. Run section
2 before building on any of them; their columns are still settling.

## 4. Field maps by domain

### Device

Spine: `DeviceId`, `DeviceName`, `Timestamp`, `ReportId`. `ReportId` joins
back to `AlertEvidence`.

| Concept | Field |
|---|---|
| Process | `FileName`, `ProcessCommandLine`, `InitiatingProcessFileName`, `InitiatingProcessCommandLine` |
| Network | `RemoteIP`, `RemotePort`, `LocalIP`, `RemoteUrl`, `Protocol` |
| File | `FolderPath`, `SHA1`, `SHA256`, `MD5` |
| Registry | `RegistryKey`, `RegistryValueName`, `RegistryValueData` |
| Logon | `AccountName`, `AccountDomain`, `LogonType`, `IsLocalAdmin` |

`DeviceEvents` is security-control telemetry (AV, ASR, device control), not
general activity. `InitiatingProcess*` is the parent; unprefixed columns are
the process the row is about.

### Identity (on-prem AD via MDI)

`IdentityLogonEvents`, `IdentityDirectoryEvents`, `IdentityQueryEvents`;
`IdentityInfo` and `IdentityAccountInfo` are lookups, not event streams.
Fields: `AccountUpn`, `AccountName`, `AccountDomain`, `DeviceName`,
`IPAddress`, `Protocol`, `ActionType`, `Application`. Cloud sign-ins are in
the Entra tables, so "did this account authenticate anywhere" needs both.

### Entra sign-in (EntraIdSignInEvents, EntraIdSpnSignInEvents)

| Concept | Field |
|---|---|
| Account | `AccountUpn`, `AccountObjectId`, `AccountDisplayName` |
| Outcome | `ErrorCode` (int, `0` = success) |
| Client | `Application`, `ApplicationId`, `UserAgent`, `ClientAppUsed` |
| Device | `EntraIdDeviceId`, `AadDeviceId` (legacy), `DeviceTrustType`, `IsManaged`, `IsCompliant` |
| Risk | `RiskLevelAggregated` (0, 1, 10, 50, 100), `RiskLevelDuringSignIn`, `RiskState`, `RiskEventTypes` |
| Location | `IPAddress`, `Country` (two-letter), `State`, `City`, `Latitude`/`Longitude` (strings) |
| Conditional Access | `ConditionalAccessStatus`, `ConditionalAccessPolicies` |

Field-confirmed: `EntraIdSignInEvents` volume matched `SigninLogs` plus
`AADNonInteractiveUserSignInLogs` (8.9M against 0.15M + 8.7M per day), so it
carries non-interactive sign-ins too. Use the live schema to find which
column separates the two before filtering on it.

Error codes you'll see most in compromise work:

| Code | Meaning |
|---|---|
| 0 | Success |
| 50126 | Invalid username or password |
| 50053 | Account locked |
| 50057 | Account disabled |
| 50074, 50076 | Strong authentication (MFA) required |
| 50140 | "Keep me signed in" interrupt |
| 50158 | External security challenge not satisfied |
| 50173 | Grant expired (password changed or token revoked) |
| 53003 | Blocked by Conditional Access |
| 70044 | Session expired |

A burst of 50173 after a password reset or session revocation is the reset
working, not an attack.

### Email (EmailEvents, EmailAttachmentInfo, EmailUrlInfo, EmailPostDeliveryEvents, UrlClickEvents)

`NetworkMessageId` joins all of them. `ThreatTypes` and `DetectionMethods`
hold verdicts.

Field-confirmed values and behaviour:

- `EmailDirection` takes `Inbound`, `Outbound`, `Intra-org` and `Unknown`.
  Outbound and intra-org rows with a campaign subject show the internal
  spread (replies, forwards, reports to the service desk). An outbound row
  whose `SenderFromAddress` is the external attacker's address means mail
  left the tenant carrying their From address. Look for redirect or forward
  rules on a mailbox.
- `LatestDeliveryAction` and `LatestDeliveryLocation` show where the message
  sits now, e.g. `Delivered` with `Inbox/folder` or `On-premises/external`,
  `Moved to quarantine` with `Quarantine`, `Soft delete` with `Deleted
  items`, `Blocked` with `Dropped`. Use these, not `DeliveryAction`, to say
  what still needs purging.
- Campaign subjects pull in auto-replies and NDRs ("Automatic reply:",
  "Undeliverable:"). Exclude them with `Subject !startswith` when counting
  recipients.
- `UrlClickEvents` for a Safe Links click let through with no warning page
  shows `ActionType` `ClickAllowed` and `IsClickedThrough` false. Clicks
  are attributed to `AccountUpn` and come from the user's egress IP, often
  the proxy.
- Defender mail cluster evidence includes the filter used, with fields such
  as `BodyFingerprintBin1`, `P2SenderDomain` and
  `XmiInfoTenantPolicyFinalVerdictSource`. A value of `PhishEdu` or
  `SecOps` there points at the advanced delivery policy (phishing
  simulation or SecOps mailbox overrides), which can stop ZAP from removing
  messages.

`EmailPostDeliveryEvents` records action after delivery (ZAP, manual
remediation). A message that's clean in `EmailEvents` and malicious here is
normal.

### Cloud apps and collaboration

`CloudAppEvents` covers OAuth activity, cloud file and sharing operations,
and Exchange/SharePoint audit actions. Its `ActionType` taxonomy is large and
varies by app, so enumerate it (`summarize count() by ActionType`) before
filtering. Inbox rule creation shows here as Exchange `ActionType` values
such as `New-InboxRule` and `Set-InboxRule`. Confirm the exact strings on the
tenant.

`UrlClickEvents` is Safe Links only (email, Teams, Office apps), not web
browsing. Browsing is `DeviceNetworkEvents` or proxy logs.

### Alerts

`AlertInfo` has one row per alert; `AlertEvidence` has one row per entity,
joined by `AlertId` and, where present, `ReportId`.

### Sentinel tables

| Table | Time | Key columns | XDR counterpart |
|---|---|---|---|
| `SigninLogs` | `TimeGenerated` | `UserPrincipalName`, `IPAddress`, `ResultType` (string), `AppDisplayName`, `ConditionalAccessStatus`, `LocationDetails` (dynamic) | `EntraIdSignInEvents` (interactive) |
| `AADNonInteractiveUserSignInLogs` | `TimeGenerated` | Same shape as `SigninLogs` | Non-interactive part of `EntraIdSignInEvents` |
| `AADServicePrincipalSignInLogs` | `TimeGenerated` | `ServicePrincipalName`, `IPAddress`, `ResultType` | `EntraIdSpnSignInEvents` |
| `AuditLogs` | `TimeGenerated` | `OperationName`, `InitiatedBy`, `TargetResources`, `Result` | none; MFA method registration, consent, role changes live here |
| `OfficeActivity` | `TimeGenerated` | `Operation`, `UserId`, `ClientIP`, `OfficeWorkload`, `Parameters` | Overlaps `CloudAppEvents` |
| `CommonSecurityLog` | `TimeGenerated` | `DeviceVendor`, `DeviceProduct`, `SourceIP`, `DestinationIP`, `RequestURL`, `Activity` | Firewall and proxy CEF |
| `SecurityEvent` | `TimeGenerated` | `EventID`, `Computer`, `Account`, `IpAddress` | Overlaps `DeviceLogonEvents` |
| `AADUserRiskEvents`, `AADRiskyUsers` | `TimeGenerated` | `UserPrincipalName`, `RiskEventType`, `RiskLevel`, `RiskState` | Identity Protection |
| `Syslog` | `TimeGenerated` | `HostName`, `ProcessName`, `SyslogMessage`, `Facility`, `SeverityLevel` | Appliances without CEF |
| `DnsEvents`, `ASimDnsActivityLogs`, `AZFWDnsQuery` | `TimeGenerated` | Query name and client IP (names differ per table) | `DeviceEvents` `DnsQueryResponse` |
| `AzureDiagnostics` | `TimeGenerated` | `Category` selects the source (e.g. `AzureFirewallDnsProxy`), then source-specific columns | none |
| `Usage` | `TimeGenerated` | `DataType`, `Quantity` (MB), `IsBillable` | Footprint only |
| `<Name>_CL` | `TimeGenerated` | Classic custom logs suffix columns by type (`_s` string, `_d` number, `_b` bool, `_t` datetime); DCR-based tables don't | none |

`ResultType` in the LA sign-in tables is a string (`"0"`, `"53003"`);
`ErrorCode` in the XDR table is an int. A filter copied between them stops
matching without an error. In LA tables `TenantId` is the workspace ID.

## 5. Joining across tables

`DeviceId` for device-to-device. It isn't the same ID space as
`EntraIdDeviceId`; map through `DeviceInfo`. `AccountObjectId` is the
strongest identity join across sign-in, email, cloud app and identity
tables; `AccountUpn` is more often populated but weaker. Lower-case UPNs
before joining (`tolower()`), because case differs between tables. `ReportId`
ties an event to its alert. `NetworkMessageId` is one email across all the
email tables.

Time is `Timestamp` on every XDR table and `TimeGenerated` on every Sentinel
table. When joining across the two families, rename one side so the join and
any time window apply to the same column.

## 6. Which table answers which question

| Question | Table |
|---|---|
| What ran on a device | `DeviceProcessEvents` |
| What a device talked to | `DeviceNetworkEvents`, proxy (`CommonSecurityLog` or a `_CL` table) |
| AV/ASR/device control | `DeviceEvents` |
| On-prem AD auth | `IdentityLogonEvents`, `IdentityDirectoryEvents` |
| Cloud sign-in and outcome | `EntraIdSignInEvents` (or `SigninLogs` + `AADNonInteractiveUserSignInLogs`) |
| Who received a message, where it is now | `EmailEvents` (`LatestDeliveryLocation`) |
| Who clicked a link in mail or Teams | `UrlClickEvents` |
| Post-delivery removal | `EmailPostDeliveryEvents` |
| Inbox rules, mailbox forwarding | `CloudAppEvents`, `OfficeActivity` |
| MFA method added, consent granted, role change | `AuditLogs` |
| OAuth apps present and their permissions | `OAuthAppInfo` |
| DNS lookups | Section 1 coverage query, then whichever sources it found |
| Appliance (VPN, ADC, firewall) activity | Section 1 vendor query: CEF, Syslog or `_CL` |
| What caused an alert | `AlertEvidence` via `ReportId` |
| Account metadata | `IdentityInfo` |

## 7. Hunt pattern: credential phish and AiTM (field-confirmed sequence)

This sequence scoped a live supplier-compromise phish from case link to an
attacker IP in about fifteen queries. Substitute the campaign's subject,
sender domain and URL host.

**Campaign scope.** Summarise `EmailEvents` by sender, subject and direction
over three days: message count, distinct recipients, first and last time,
delivered count, and a count still in `Inbox/folder` or
`On-premises/external`. Look for earlier mail from the same sender. A
compromised supplier usually sends routine-looking mail first.

**Internal spread.** The same filter with `EmailDirection != "Inbound"`,
grouped by `SenderFromAddress`, with `make_set(RecipientEmailAddress, 5)`.
Forward recipients inside the tenant need adding to the purge and click
scope.

**URLs.** Collect `NetworkMessageId`s, join `EmailUrlInfo`, and group by
`UrlDomain` and `UrlLocation`. The host that appears in many messages and
isn't the supplier's or the tenant's own is the landing page.

**Clicks.** `UrlClickEvents | where Url has "<host>"`, summarised by
`AccountUpn`: count, first and last click, `ActionType`, `IsClickedThrough`,
`IPAddress`.

**Post-click sign-ins.** Join clickers to `EntraIdSignInEvents` from five
minutes before their first click onward. Drop known egress with
`ipv4_is_in_any_range()`, then summarise by account and IP.

**Shared-IP pivot.** Re-summarise that output by `IPAddress` with
`dcount(AccountUpn)` and keep IPs seen for more than one clicker. An AiTM
relay replaying several victims' sessions shows up here. Field-confirmed
signature: one IP, six clickers, all through `Microsoft Authentication
Broker` with a Windows browser user agent, every attempt `ErrorCode` 53003
(blocked by Conditional Access), and no history in the tenant before the
campaign.

**IP history.** Over 30 days, across user and service-principal sign-ins,
summarise the candidate IP's distinct accounts, successes, first and last
seen. Attacker infrastructure appears with the campaign; egress has weeks of
history.

**Then, for every account in scope** (clickers plus anyone the pivot found,
including accounts with no click record): non-interactive sign-ins and
token reuse, `AuditLogs` for MFA method registration and consent,
`CloudAppEvents`/`OfficeActivity` for inbox rules and forwarding,
`OAuthAppInfo` for new apps. A CA block on the interactive attempt doesn't
rule out a replayed token elsewhere.

Single-account attacker IPs won't appear in the pivot. Review per-account
non-egress sign-ins as well.

## 8. KQL habits that bite (field-confirmed)

- `last` and `first` are reserved words. Don't use them as column aliases;
  use `LastSeen`, `FirstSeen`.
- `has` matches whole terms. `has "NSPPE"` misses `diedNSPPE`. Use
  `contains` when the string can be embedded in a longer token, and accept
  the cost.
- Through XDRInternals in PowerShell, name count columns (`summarize Rows =
  count()`) rather than `| count`: a `Count` column collides with
  PowerShell's intrinsic `.Count`.
- Never run `search *` or `union *` across a workspace as routine. For a
  last-resort IOC sweep across every table (`search in (*) "<ioc>"`), narrow
  the window to the incident and log why.

## 9. Standing cautions

Prove a negative before recording it, with a coverage query (section 1)
alongside the hunt. Licensing and onboarding gate whole tables silently.
Treat every rename above as live until the tenant confirms otherwise. None
of this replaces section 0: check the tenant, not just this document.