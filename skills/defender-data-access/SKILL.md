---
author: Adam Waldie
name: "defender-data-access"
description: "Read-only Defender XDR and Sentinel hunting for a named customer or a security.microsoft.com link, via the XDRInternals Workbench repo, container and relay, az/Lighthouse, portal or Graph. Use for any Defender link, tenant or multi-tenant hunt, XDRInternals setup, teardown or troubleshooting."
---

# Read-only access to Defender XDR and Sentinel, starting from a link or a customer

This skill takes an analyst from a pasted portal link, or a customer name, to a working, read-only
hunting session, with a shared case folder that other agents and analysts can
pick up. It describes the access the team actually uses, in order of
preference, and the safety rules that go with each.

**Pairs with `defender-log-sources`**, which owns per-environment discovery,
the table and field maps and the hunt patterns. This skill gets you connected
to the right tenant and keeps the evidence organised; that one tells you what
to query and what the answer means. Load both before the first hunt.

Everything here is read-only. Nothing in this skill isolates a device, runs
live response, disables a user, purges mail, revokes sessions, edits an
incident or writes into a customer workspace. Those actions belong to whoever
owns the response.

## 0. From a link to a hunting session

**1. Parse the link and bootstrap the case folder.** Run `bootstrap_case.py`
(section 9) with the link, the shared case folder and a short customer tag.
It pulls the tenant (`tid=`), case, incident, alert, device, user and
workspace IDs out of the URL and creates the standard layout, a README with
the write rules, a `.env`, and starter task, findings, IOC and query-log
files. It never overwrites an existing file, because other agents may already
be working there. Save the section 9 tools into the case folder's `tools/`.
If the user hasn't said where the case folder lives, use the folder they've
connected for this case; if none is connected, ask once.

A link without `tid=` means the portal opens in whatever tenant the browser
last used. Get the customer tenant ID before running a single query.

**Selecting the tenant.** Work out the customer from the link (`tid=`), the
ticket or the user. If none of them names it, ask; don't carry a tenant over
from an earlier case, chat or worked example. Resolve the name to a tenant ID
from the team's MTO list: in the Workbench repo, `tenants.local.csv` or the
MTO section of `tenants.txt` (`Start-XdrWorkbench.ps1 -ListTenants` prints
them, and accepts a unique partial name); in a live session,
`Get-XdrMtoTenantList`. If a name matches more than one tenant, show the
matches and ask. Write the chosen name and ID into the case `.env` and say
them back to the user before the first query.

**2. Choose the access path.** Take the first that's available, and record
it as `DEFENDER_ACCESS_PATH` in `.env`:

| Path | Reaches | Use when |
|---|---|---|
| W. XDRInternals Workbench repo (section 2a, skill `xdrinternals-workbench`) | Same as A, plus every XDRInternals cmdlet through a guarded wrapper Claude runs itself | The Workbench repo folder is connected to the session, or the user asks for the Workbench or `/xdrinternals-workbench` |
| A. XDRInternals container + XDR Docker Relay (section 2) | Defender XDR Advanced Hunting, incidents, alerts, timelines, schema; Sentinel tables onboarded to Defender | Team standard. The analyst has Docker and the relay extension, and is signed into the customer tenant in Chrome |
| B. az CLI over Lighthouse (section 3) | Sentinel / Log Analytics workspaces directly | Customers who log to Sentinel rather than Defender, or tables not exposed in Advanced Hunting |
| C. Portal through Claude in Chrome (section 4) | Same as A, slower | Container not running yet, or a quick look during the first minutes of an incident |
| D. Graph Security API (section 5) | Advanced Hunting | Only where an app registration with `ThreatHunting.Read.All` already exists for the tenant |

Tell the user in one line which path you took and why.

Where you are running decides what you can do on paths A and W. On path W,
Claude runs `tools/agent/Invoke-XdrAgent.ps1` itself in the device shell (or
Claude Code), once the analyst has relayed a session. Inside the
container (PowerShell 7 with `XDRInternals` importable, egress firewall up),
run the cmdlets yourself. In the cloud workspace or the desktop shell you
can't reach the analyst's Docker; give the analyst the exact commands, or
work through path C while they bring the container up.

**3. Read the case before hunting.** Get the alert title, first and last
activity, evidence entities and analyst comments, through `Get-XdrIncident`
and `Get-XdrIncidentAssociatedAlert` on path A or the case tabs on path C.
Comments often carry the response state you need to report against. Record
the **incident ID** as well as the case ID: on `casesv2` links the number in
the URL is the case ID, and the incident ID shown in Case details differs.

**4. Resolve the workspace.** If a Sentinel workspace is attached, you need
its **CustomerId** GUID (not the resource name), plus name, subscription and
resource group. Path A or C: the portal's Advanced Hunting "Selected
workspace" button opens a Workspace scope panel with all four (read them,
click Cancel, never Apply). Path B: `az monitor log-analytics workspace list`
or the `az graph` query in section 3. Write them into `.env`.

**5. Prove the session and discover the environment.** Run the control
checks (section 7), then the discovery pass in `defender-log-sources`
section 0. Write the results to `00_case/environment.md`.

**6. Hunt and keep the folder current.** Every query goes into
`04_queries/queries.kql` with an ID, UTC time, author, path and row count
(`xdr_hunt.ps1` does this automatically). Raw results go into `06_raw/`.
Evidence statements go into `01_findings/findings.md` with their query ID,
affected users and hosts into one CSV per question under `03_scope/`, and
indicators into `02_iocs/iocs.csv`. Append to `log/activity.log` after each
block of work and claim a task in `05_tasks/tasks.md` before starting it.

## 1. Safety rules

**Session cookies are live credentials.** The relay moves `sccauth` and
`XSRF-TOKEN` (the Defender portal session) and, as a fallback, `ESTSAUTH`
(the analyst's Entra sign-in session) from Chrome into the container. Never
read, print, copy or forward any of them yourself: no cookie reads through
browser tools or page scripts, and no cookie values in chat, notes, logs or
the case folder. Only the analyst clicks the extension. The pairing code is
single-use and short-lived; the analyst reads it from the container output.

**Prefer the portal cookie.** `sccauth` is scoped to the Defender portal.
`ESTSAUTH` is the analyst's Entra SSO session for every app and, for an MSSP
analyst, every customer tenant they can reach. If the container reports that
only the Entra cookie arrived, say so and suggest signing in to
security.microsoft.com again rather than relying on the fallback.

**Name the tenant on every query.** `Invoke-XdrMtoAdvancedHunting` without
`-TenantIds` falls back to every tenant in the cached MTO tenant list, not
only the one selected in the browser. Section 1a explains how multi-tenant
hunting works and the rules that keep customers' data apart. In a multi-tenant session that can
run one customer's hunt across all of them. Always pass `-TenantIds` with the
case tenant (`xdr_hunt.ps1` enforces it and refuses to run if the live
session isn't on the case tenant). On path B, always pass `-w` with the
customer's CustomerId; the Lighthouse login reaches every delegated
workspace.

**Confirm the tenant after every relay.** `Connect-XdrByBrowserExtension`
prints `Tenant`, `Account` and `Tenant ID`. Check the ID against `.env`
before running anything. MSSP switching means switching customer in the
browser, re-running the cmdlet and relaying again.

**Read-only module use.** XDRInternals also contains commands that change
tenant state (device actions and isolation, live response, automated
investigation, tags, RBAC groups, critical-asset rules, custom collection
rules, AH functions, incident merge and alert moves, Sentinel and ADX
export, raw REST). Dot-source `xdr_readonly_guard.ps1` straight after
`Import-Module XDRInternals`; it shadows those commands with ones that
throw. Use only `Get-*`, `Invoke-XdrMtoAdvancedHunting`,
`Invoke-XdrXspmHuntingQuery`, `Invoke-XdrHuntingQueryValidation` and
`ConvertTo-XdrEncodedAdvancedHuntingQuery`.

**Read-only portal use.** On path C, click only navigation, case tabs, the
query editor, Run, and Cancel on panels. Don't change case status, severity,
assignment or tags, don't comment, and don't approve pending investigation
actions.

**Leave the egress firewall on.** `XDR_DISABLE_FIREWALL=1` is for debugging
the image only. Add a missing endpoint with `XDR_ALLOWED_DOMAINS` instead.

**Tokens persist in the container volume.** The compose file mounts the
named volume `claude-home` over `/root`, so `az login` tokens (`~/.azure`)
and Claude Code credentials survive `--rm`. With Lighthouse that is access
to every delegated workspace. Offer `az logout` when the analyst asks to tear
down.

**Where the saved session lives (path W).** `Save-XdrAgentSession.ps1`
writes `<repo>/.xdr-agent/session.json` (with `-InRepo`) or
`~/.xdr-agent/session.json`. `.xdr-agent` is in the repo's `.gitignore` and
`.dockerignore`, the file is locked to the analyst's account, and the script
refuses any path git would track. Never open, print, copy or commit it, and
never move it into a case folder.

**Clearance is on request.** Sessions, tokens and az logins stay until the
analyst asks to tear down, clear or log out, so they can return to a case
inside the 12-hour session window. Don't clear anything on your own
initiative; at the end of a piece of work, say the session is still live and
how to clear it (section 8a).

**The case folder is shared.** Anything written there is visible to every
agent and analyst with access, including a filled-in `.env`.

## 1a. Multi-tenant hunting and keeping customers apart

**How it works.** A relayed session is the analyst's identity, not a customer. It can reach every tenant in the analyst's MTO list (`Get-XdrMtoTenantList`): each customer where the analyst holds a Defender role. A hunt is one request to `mto.security.microsoft.com` that names tenant IDs. The service runs the KQL separately inside each named tenant, then appends the rows, each tagged with `TenantId` and `TenantName`. Single-tenant cmdlets (incidents, alerts, devices, timelines, identity, Cloud Apps, posture) ignore all of this and answer only for the session's own tenant.

What follows from that:

- KQL never sees two tenants at once. A `join` matches only inside one tenant, and an aggregate without `by` returns one row per tenant: `summarize count()` across three customers gives three rows, not one total. Correlate across customers afterwards, from the split per-tenant files, never by eye in a mixed table.
- Each tenant can fail on its own (Conditional Access, MFA challenge, missing role, quota) while the others return rows. Seen in practice: `MfaChallengeRequired (Status: 588)` for one customer in a three-tenant sweep, with the other two answering normally.
- Retention, onboarded tables and licensing differ by customer, so the same query has different reach in each.
- Without `-TenantIds`, the module takes its tenant list from cache, which can be every tenant the analyst can reach.
- Hostnames, UPN formats, private IPs and names like `DC01` repeat across customers. `DeviceId`, incident and alert IDs are only unique inside a tenant.

**What path W enforces** (`tools/agent/Invoke-XdrAgent.ps1`). On path A, `xdr_hunt.ps1` gives the same case lock from `.env` and refuses rows from any other tenant; direct cmdlet calls in the container have no guard, so apply the rules by hand.

| Guard | Behaviour |
| --- | --- |
| Case lock | The standup records the case tenant in `.xdr-agent/case.json` (git-ignored). Every hunt must then name exactly that tenant. `-CaseTenantId` sets it per call. Banner: `Case lock: hunts limited to ...` |
| One tenant per hunt | A hunt naming more than one tenant needs `-AllowMultiTenant`, which can't be combined with a case lock |
| No tenant-less hunts | Refused, including splatted calls and calls from scripts such as `xdr_hunt.ps1` |
| Row check | Any row whose `TenantId` no hunt named discards the whole result |
| MTO case | When the case tenant differs from the session tenant, every non-hunting Xdr cmdlet is refused, because it would return the session tenant's data |
| Not searched | A tenant that errors prints `TENANT NOT SEARCHED`, sets exit 2, and is listed in the `-OutFile` sidecar `<file>.tenants.json` |

Tenant guard refusals exit 7. Treat 7 as a stop: confirm the tenant with the analyst, never work around it.

**Rules.**

1. One case, one customer. Case work hunts only the case tenant, under the case lock. Hunt more than one customer only when the analyst asks for an estate sweep and names the tenants (or says all of them), and run it from a sweep folder, not a customer's case folder.
2. Keep `TenantId` and `TenantName` in every multi-tenant result. Don't `project` them away; aggregate `by TenantName` plus the entity.
3. Split before reading: `Split-XdrMtoResult.ps1 -InputFile <sweep>.json -OutDir <sweep folder>` writes one folder per customer and `sweep-summary.json`. Findings for a customer are written from that customer's file only, and copied into that customer's case.
4. Qualify every entity with its customer in notes and findings: "Customer A / DC01", never "DC01".
5. Report each tenant in a sweep as one of: hits, searched with no rows (with the coverage that makes that meaningful), or not searched (with the error). Never fold a not-searched tenant into "no hits".
6. Never add up, rank or compare customers in anything a client sees. A client deliverable holds only that client's data and never names another customer. Cross-customer summaries are internal.
7. Log, per query, the session tenant, the tenants named, the tenants that returned rows, and any not searched. The sidecar file records this.
8. Changing customer means a new standup and a new case lock. Never reuse a session, case lock or case folder across customers, and never carry a tenant over from an earlier chat or example.

## 2. Path A: XDRInternals container with the XDR Docker Relay

**One-time setup (analyst).** Load the extension unpacked from
`docker/browser-extension` in `chrome://extensions` (Developer mode), and
enable "Allow in Incognito" on its card. Build the image from the repo root
with `docker compose build`, and rebuild after any code change, because
`docker compose run` won't.

**Each session.**

```
docker compose run --rm --service-ports -v "<case folder>:/case" xdrinternals
```

`--service-ports` publishes `127.0.0.1:8787`; without it the extension
fails with "Failed to fetch". The `-v` mount puts the case folder at
`/case`, which the helpers write to. Then, in the container:

```
Import-Module XDRInternals
. /case/tools/xdr_readonly_guard.ps1
Connect-XdrByBrowserExtension            # prints a one-time pairing code, waits 5 min
```

The analyst signs in to security.microsoft.com in a Chrome **incognito
window**, opens the extension from that same window, pastes the code, leaves
the port at 8787 and clicks Relay. The extension reads the cookie from the
window it is clicked in, so it needs "Allow in Incognito" turned on, and a
relay from a normal window can carry a different account or tenant. Check the printed Tenant ID against
`.env`.

For parallel customers, run one container per customer on different ports
(`Connect-XdrByBrowserExtension -Port 8788`, the compose `ports:` entry and
the extension's port field all changed together).

**Hunting.** Use the helper rather than calling the executor directly:

```
/case/tools/xdr_hunt.ps1 -Id Q13 -Purpose "post-click sign-ins" -DaysAgo 3 -Query @'
EntraIdSignInEvents | where AccountUpn =~ "user@example.com" | summarize n=count() by IPAddress
'@
```

It reads the tenant and workspace from `/case/.env`, confirms the live
session is on that tenant, passes `-TenantIds` and (when a workspace is set)
`-SelectedWorkspaces @{ <tenant> = @(<workspace>) }`, refuses
`search *`/`union *` unless `-AllowWideScan` is given, writes JSON (query,
window, schema, quota, rows) and CSV to `06_raw/`, appends the query log and
activity log, and returns the rows. Use `-StartTime`/`-EndTime` for a fixed
window and `-NoWorkspace` for XDR-only tables.

The executor's return shape depends on the module build: the Workbench
checkout returns typed rows (each with `TenantId` and `TenantName`, and
`$null` for zero rows), older builds an object with `Schema`, `Results`,
`Quota` (per tenant) and `ChartVisualization`. `xdr_hunt.ps1` handles both
and records `Quota` when it's there. Watch it on heavy days.

**Other read-only cmdlets worth knowing:** `Get-XdrTenantContext`,
`Get-XdrMtoTenantList`, `Get-XdrAdvancedHuntingTableSchema` (tables with a
`HasData` flag and hot/cold retention), `Get-XdrIncident`,
`Get-XdrIncidentAssociatedAlert`, `Get-XdrAlert`, `Get-XdrIdentityUser`,
`Get-XdrIdentityUserTimeline`, `Get-XdrEndpointDevice`,
`Get-XdrEndpointDeviceTimeline`, `Get-XdrCloudAppsActivityTimeline`,
`Get-XdrActionsCenterHistory` and `Get-XdrActionsCenterPending` (to report
what the response side has already done). Most cache for 30 minutes per
tenant; pass `-Force` after a tenant switch.

**Field-confirmed gotchas.**

- AADSTS50058 ("session information is not sufficient for single-sign-on")
  means only `ESTSAUTH` arrived and silent SSO failed. Sign in to the portal
  again so `sccauth` exists, then relay again.
- `Connect-XdrByBrowser` (spawns its own Chromium) doesn't work in the
  container. Use the relay.
- Use `summarize Rows = count()`, not `| count`: a `Count` column collides
  with PowerShell's intrinsic `.Count`.
- "No tenant list found in cache" on a single-tenant session is benign, but
  it means the executor guessed the tenant. Another reason to pass
  `-TenantIds`.

## 2a. Path W: the XDRInternals Workbench repo

The Workbench repo (GitHub `example-org/XDRInternals-Workbench`) carries the
module, the relay extension (`chrome-ext/`), and a wrapper that restores the
analyst's session, refuses state-changing cmdlets and tenant-less hunts, and
returns JSON. The `xdrinternals-workbench` skill and the repo's own
`.claude/skills/xdrinternals/` hold the detail, including a usage page for
every cmdlet (`reference/usage/INDEX.md`). Load it when you take this path.

**Setup, when the analyst asks for it.**

0. Find the clone: a connected folder holding `tools/agent/Invoke-XdrAgent.ps1` and `XDRInternals/XDRInternals.psd1`, the path the analyst gives, or the usual `C:\Users\<username>\OneDrive\Documents\GitHub\XDRInternals-Workbench` (`xdrinternals-workbench` step 1). For a new machine, the user steps and the extension install are in that skill's step 3 and `reference/setup.md`.
1. Claude, in the device shell from the repo root: `bash tools/agent/setup.sh`
   (installs PowerShell 7 for the user if missing, loads the module, checks
   network and session). Use the pwsh path it prints.
2. Analyst, in PowerShell 7 on the machine with Chrome:
   `./tools/agent/Start-XdrWorkbench.ps1 -Tenant <name, partial name or ID> -Case <ref>`.
   It resolves the tenant, checks the Windows URL reservation and the relay
   port, opens a Chrome incognito window on that tenant's Advanced Hunting
   page, checks the extension is allowed in incognito, runs the relay,
   confirms the live tenant and saves the session. `-NoCaseFolder` when the
   case folder from section 0 already exists.
3. Claude: `Get-XdrTenantContext -Force` through the wrapper, say the tenant
   name, ID and account back to the analyst, then pass `-ExpectTenantId` on
   every call.

**Hunting into the case folder.** `xdr_hunt.ps1` (section 9) runs inside
the wrapper, so path W keeps the same query log, raw files and activity log
as path A. Put the call in a `.ps1` file and run it with `-CommandFile`:

```
& '<case>/tools/xdr_hunt.ps1' -CaseRoot '<case>' -Id Q07 -Purpose "post-click sign-ins" -DaysAgo 3 -Author "<analyst name>" -Query @'
EntraIdSignInEvents | where AccountUpn =~ "user@example.com" | summarize n=count() by IPAddress
'@
```

```
pwsh -NoProfile -File tools/agent/Invoke-XdrAgent.ps1 -ExpectTenantId <session tenant> -CommandFile <case>/notes/q07.ps1
```

Pass `-Author` with the analyst's name: the default names the container.
For one-off lookups that don't belong in the case log, call cmdlets through
the wrapper directly, with `-OutFile` into `06_raw/` for anything large.

**Tenant reach.** Hunting reaches any tenant in the session's MTO list,
because every hunt names its tenant. The standup's case lock holds every hunt
to the case tenant (section 1a). Incidents, alerts, devices, timelines,
identity and posture cmdlets act only on the session's own tenant; for
those the analyst switches tenant in the incognito window and reruns the
standup.

## 3. Path B: Sentinel and Log Analytics over az CLI

In the container, sign in with `az login --use-device-code` (plain `az
login` can't open a browser there). The analyst completes the code in their
own browser. Lighthouse-delegated customer subscriptions come with it.

**Find the customer's workspace** (control plane, no query cost):

```
az graph query --first 1000 -o json -q "resources | where type =~ 'microsoft.operationalinsights/workspaces' | project subscriptionId, name, resourceGroup, location, customerId=tostring(properties.customerId), id"
```

Read `.data` from the JSON; `-o table` only shows counts. Match on
subscription name or resource group, confirm with the analyst if more than
one workspace could be the customer's, and write the CustomerId to `.env`.

**Footprint first** (cheap, reads the metering table, not the data):

```
az monitor log-analytics query -w <CustomerId> --timespan P30D -o json --analytics-query "Usage | summarize GB=round(sum(Quantity)/1000.0,2), LastSeen=max(TimeGenerated) by DataType | order by GB desc"
```

Don't treat ARM's `/tables` list as the footprint; it returns the whole
Log Analytics catalogue (around 600 tables, mostly empty) for every
workspace.

**Queries.** Always pass `-w <CustomerId>` and `--timespan`; save `-o json`
output into `06_raw/` and log the query in `04_queries/queries.kql` with the
path `az-la ws=<CustomerId>`.

## 4. Path C: the portal through Claude in Chrome

Load the `chrome-browser` skill first. Open a new tab at
`https://security.microsoft.com/v2/advanced-hunting?tid=<tenant>`.
Field-confirmed mechanics:

- Close the Copilot promo modal if it covers the page.
- Click into the editor, `ctrl+a`, `Delete`, `type` the query,
  `shift+Return`, wait 6 to 10 seconds. Batch with `browser_batch`.
- An autocomplete dropdown can leave the grid showing old rows or a loading
  skeleton. Press `Escape`, wait, re-read. Zero rows straight after Run
  usually means still loading.
- Read results with `grid_dump.js` (section 9): inject once with
  `javascript_tool`, then `__dump(start, end)`.
- The extractor can't see the first column, so put `| project x=1, ...`
  first, and wrap IP/URL columns (`IP=strcat("ip ", IPAddress)`) because
  entity links come back empty.
- Output truncates near 1,500 characters. Summarise in KQL and page with
  `__dump(0,10)`, `__dump(10,20)`.
- Grid times are the analyst's local zone. Convert to UTC before filing.
- Copy every query into `04_queries/queries.kql` by hand; portal history
  isn't shared.

## 5. Path D: Graph Security API

```
POST https://graph.microsoft.com/v1.0/security/runHuntingQuery
{ "Query": "<KQL>", "Timespan": "P30D", "workspaceId": "<GUID>" }
```

`ThreatHunting.Read.All` (application or delegated). `Timespan` is optional
ISO 8601 (default 30 days); with an in-query time filter as well, the
shorter window wins silently. A missing or inaccessible `workspaceId`
silently falls back to the caller's primary workspace. Response keys are
lowercase `schema` and `results`. Available in global, US Gov L4 and L5, not
21Vianet. Don't build against the legacy
`api.security.microsoft.com/api/advancedhunting/run` (capital
`Schema`/`Results`, retiring since January 2026). The client and secret are
never in the link; the analyst fills them in `.env`. Don't create app
registrations or grant consent. For an MSSP, use one app registration per
tenant or one multi-tenant app consented into each tenant through its own
GDAP relationship, and request a fresh token per tenant per session.

## 6. Traps that produce wrong answers rather than errors

**Wrong tenant or all tenants.** See section 1: `-TenantIds` on path A,
`-w` on path B, `tid=` on path C, the token on path D.

**Field-confirmed: the workspace is what goes wrong.** `-SelectedWorkspaces`
on path A and `workspaceId` on path D both decide which Sentinel workspace
answers. Confirm which one a query ran against, not only the tenant.

**Workspace name is not workspace ID.** az and the APIs want the CustomerId
GUID.

**Case ID is not incident ID.** Record both.

**Booleans changed on 25 February 2026** from `1`/`0` to `True`/`False`.
Check the declared type before writing `== 1`.

**Not every boolean-looking field is boolean.** `IsExternalUser` is `-1`,
`0`, `1`. `RiskLevelAggregated` takes only `0, 1, 10, 50, 100`.

**ID columns renamed more than once** (`DeviceObjectId`, `AadDeviceId`,
`EntraIdDeviceId`). A join on the wrong generation is empty.

**A fuzzy union hides missing tables.** Absence from `union isfuzzy=true`
output means absent or empty; say which.

**Zero rows is not evidence of absence.** Show the source exists and the
filter matches known data first. `defender-log-sources` has the coverage
patterns.

**HTTP 429 or quota exhaustion** is a CPU allowance, not a blip. Narrow the
window, drop joins and free-text `contains`, and don't loop retries.

## 7. Control checks, every session

1. Tenant: the relay's printed Tenant ID, or `(Get-XdrTenantContext -Force).AuthInfo`, matches `.env`. On path W, also check the `TenantId`/`TenantName` columns of the first hunt result.
2. Data: `DeviceInfo | where Timestamp > ago(1d) | summarize arg_max(Timestamp, DeviceName, OSPlatform) by DeviceId | take 10` returns the customer's devices.
3. Workspace: `Usage | where TimeGenerated > ago(1d) | summarize count() by TenantId` returns the CustomerId in `.env` (in Log Analytics tables `TenantId` is the workspace).

## 8. Cost

Broad windows, wide joins and unanchored `contains` on free text are what
blow up. Never run `search *` or `union *` across a workspace for routine
work; target the tables discovery says hold the data. For a last-resort IOC
sweep, narrow the window to the incident and note why in the query log.

## 8a. Setup and teardown on request

Run setup when the analyst asks to start, connect or set up a session, and
teardown only when they ask to end, clear, disconnect or log out.

| Path | Setup | Teardown |
|---|---|---|
| W | Section 2a steps 1 to 3 | Analyst runs `./tools/agent/Stop-XdrWorkbench.ps1`: deletes the saved session from the repo and profile, clears the in-memory session, purges module temp folders (timeline spill files hold customer telemetry), checks git can't see case or session files, and lists case folders without deleting them. `-RemoveUrlAcl` in an elevated window drops the port reservation. If only the token should go: `pwsh -NoProfile -File tools/agent/Save-XdrAgentSession.ps1 -Clear -InRepo` from the device shell. Then close the incognito window |
| A | Section 2 | Exit the container (`--rm` removes it), `az logout` inside it first if Lighthouse was used, close the incognito window |
| B | `az login --use-device-code` | `az logout`, and `az account clear` if the analyst wants every cached account gone |
| C, D | Section 4 or 5 | Close the tab; clear the client secret from the local `.env` if the analyst asks |

Case folders, `06_raw/` and query logs are evidence: teardown never deletes
them.

## 8b. Setup assistance and bug hunting

When setup fails, a call misbehaves, or the analyst asks for help, diagnose
before guessing. On path W:

```
pwsh -NoProfile -File tools/agent/Test-XdrWorkbench.ps1 -Live -Json
```

It checks PowerShell and the module, the tenant list, the relay port and
Windows URL reservation, Chrome and the relay extension (installed, enabled,
allowed in incognito), saved sessions (tenant, age, git-ignore status,
permissions), `.dockerignore`, tracked case data, portal reachability, and
with `-Live` one read-only call through the wrapper. Each failure carries
its fix. Run it on the analyst's machine for the Chrome and Windows checks;
a Linux shell skips those.

| Symptom | Cause | Fix |
|---|---|---|
| `Failed to listen on port 8787 ... Access is denied` | Windows HTTP.sys refuses `http://+:8787/` without a reservation | Once, elevated: `netsh http add urlacl url=http://+:8787/ user="$env:USERDOMAIN\$env:USERNAME"` |
| Same error with the reservation present | An earlier listener holds the port | Close it, or change the port in the cmdlet, extension (and compose file on path A) |
| Extension "Failed to fetch" | Container started without `--service-ports`, or ports differ | Restart with `--service-ports`; one port everywhere |
| Relay carries the wrong account or tenant, or nothing | Extension clicked from a normal window, or not allowed in incognito | chrome://extensions > XDR Docker Relay > Details > Allow in Incognito; sign in and relay from the incognito window |
| Banner names the wrong customer | Portal opens in the last-used tenant; `?tid=` doesn't travel with the cookie | Hunt through MTO with the case tenant in `-TenantIds`, or switch tenant in the portal and relay again |
| AADSTS50058 | Only `ESTSAUTH` relayed | Sign in to security.microsoft.com again in the incognito window, relay again |
| Wrapper exit 3 on a hunt | `Invoke-XdrMtoAdvancedHunting` without `-TenantIds` | Name the case tenant (`xdr_hunt.ps1` does this) |
| Wrapper exit 4 | No session, or older than 12 hours | Rerun the standup |
| Wrapper exit 5 | Saved session is for another tenant than `-ExpectTenantId` | Confirm the tenant with the analyst; rerun the standup for the right one |
| Wrapper exit 7, `TENANT GUARD` | Hunt named a tenant other than the case lock, several tenants without `-AllowMultiTenant`, an entity cmdlet in an MTO case, or rows came back from an unnamed tenant | Stop and confirm the tenant with the analyst (section 1a). Don't work around it |
| `TENANT NOT SEARCHED`, exit 2 | That customer refused the hunt (MFA or Conditional Access challenge, missing role, quota) | Report it as not searched; the analyst satisfies the challenge in the portal for that tenant, then rerun |
| 403 on one cmdlet, others fine | The analyst's role in that customer tenant doesn't cover that API (the AH schema call is common) | Probe tables with `union withsource=T isfuzzy=true ... \| summarize count() by T`, or ask for the role |
| `Argument types do not match` from the wrapper | Older wrapper on PowerShell 7.4 | Pull the current `tools/agent/Invoke-XdrAgent.ps1` (emits with `.ToArray()`) |
| `xdr_hunt.ps1` logs `results: [null]` or `Export-Csv` fails on null | Older copy of the helper; current module returns rows, not `{Schema, Results, Quota}` | Replace the case's `tools/xdr_hunt.ps1` with the section 9 version |

If the cause isn't in the table, reproduce with the smallest command through
the wrapper, read stderr and the exit code, check the cmdlet's usage page,
and look at the module function before changing anything. Report what
failed, the evidence, and the fix to the analyst.

## 9. Tools

Save these into the case folder's `tools/`.

### bootstrap_case.py

```python
#!/usr/bin/env python3
"""Bootstrap a shared Defender case workspace from a single portal link.

usage: bootstrap_case.py "<security.microsoft.com link>" "<case folder>" [CUSTOMER]

Parses tenant (tid), case/incident/alert/device/user IDs from the link, then
creates the standard case layout without overwriting anything that already
exists (other agents may share the folder). Prints what it found as JSON.
"""
import json, os, re, sys, datetime, urllib.parse

def parse(link):
    u = urllib.parse.urlparse(link.strip())
    q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
    p = u.path
    out = {"link": link.strip(), "host": u.netloc, "tenant_id": q.get("tid", "")}
    pats = {
        "case_id": r"/casesv2/incident/(\d+)",
        "incident_id": r"(?<!casesv2)/incidents?2?/(\d+)",
        "alert_id": r"/alerts/([A-Za-z0-9_\-]+)",
        "device_id": r"/machines?/([0-9a-f]{40})",
        "file_sha": r"/files?/([0-9a-fA-F]{40,64})",
        "ip": r"/ip/([0-9a-fA-F\.:]+)",
        "url_entity": r"/url/(.+?)(?:/|$)",
    }
    for k, rx in pats.items():
        m = re.search(rx, p)
        if m:
            out[k] = urllib.parse.unquote(m.group(1))
    for k in ("aad", "upn", "sid", "workspaceId", "tab"):
        if k in q:
            out["user_object_id" if k == "aad" else k] = q[k]
    if not re.fullmatch(r"[0-9a-fA-F-]{36}", out["tenant_id"] or ""):
        out["warning"] = "no tid= in link: the portal will use your home tenant; get the customer tenant ID before hunting"
    return out

LAYOUT = ["00_case", "01_findings", "02_iocs", "03_scope", "04_queries",
          "05_tasks", "06_raw", "notes", "log", "tools"]

def write_new(path, text):
    if os.path.exists(path):
        return False
    with open(path, "w", newline="\n") as f:
        f.write(text)
    return True

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    info = parse(sys.argv[1]); root = sys.argv[2]
    cust = (sys.argv[3] if len(sys.argv) > 3 else "CUSTOMER").upper()
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    for d in LAYOUT:
        os.makedirs(os.path.join(root, d), exist_ok=True)
    ref = info.get("case_id") or info.get("incident_id") or info.get("alert_id") or "unknown"
    env = f"""# {cust} Defender access, bootstrapped {now} from portal link
# Shared file. Fill CLIENT_ID/SECRET locally; never paste the secret into chat, notes or logs.
# Load with:  set -a; . ./.env; set +a
# Access path in use: xdr-container | az-la | portal | graph
DEFENDER_ACCESS_PATH=
XDR_RELAY_PORT=8787
DEFENDER_TENANT_ID_{cust}={info['tenant_id']}
DEFENDER_CLIENT_ID_{cust}=
DEFENDER_CLIENT_SECRET_{cust}=
# Workspace ID is the Log Analytics CustomerId GUID, not the resource name.
# Resolve via portal (Advanced hunting > Selected workspace > Workspace scope, then Cancel)
# or az (az monitor log-analytics workspace list / az graph query).
DEFENDER_WORKSPACE_NAME_{cust}=
DEFENDER_WORKSPACE_ID_{cust}={info.get('workspaceId','')}
AZURE_SUBSCRIPTION_ID_{cust}=
AZURE_RESOURCE_GROUP_{cust}=
DEFENDER_HUNT_URL=https://graph.microsoft.com/v1.0/security/runHuntingQuery
DEFENDER_CASE_ID={info.get('case_id','')}
DEFENDER_INCIDENT_ID={info.get('incident_id','')}
DEFENDER_ALERT_ID={info.get('alert_id','')}
DEFENDER_SOURCE_LINK={info['link']}
"""
    created = {}
    created[".env"] = write_new(os.path.join(root, ".env"), env)
    created["README.md"] = write_new(os.path.join(root, "README.md"), README.format(cust=cust, ref=ref, tid=info["tenant_id"]))
    created["00_case/case-summary.md"] = write_new(os.path.join(root, "00_case/case-summary.md"),
        f"# {cust} case {ref}\n\n## References\n\n| Item | Value |\n|---|---|\n| Source link | {info['link']} |\n| Tenant | {info['tenant_id']} |\n| Case / incident | {info.get('case_id','')} / {info.get('incident_id','')} |\n\n## Status\n\n## Timeline (UTC)\n\n| Time | Event | Source |\n|---|---|---|\n")
    created["01_findings/findings.md"] = write_new(os.path.join(root, "01_findings/findings.md"),
        "# Findings\n\nOne evidence statement per line: UTC time recorded | author | finding | source query ID.\n\n")
    created["02_iocs/iocs.csv"] = write_new(os.path.join(root, "02_iocs/iocs.csv"),
        "type,value,context,first_seen_utc,action_status,added_by\n")
    created["04_queries/queries.kql"] = write_new(os.path.join(root, "04_queries/queries.kql"),
        "// Query log, append only. Header: // Qnn | UTC run time | author | where run | rows | purpose\n\n")
    created["05_tasks/tasks.md"] = write_new(os.path.join(root, "05_tasks/tasks.md"),
        "# Tasks\n\nClaim by writing your ID in Owner before starting.\n\n| ID | Task | Owner | Status | Notes |\n|---|---|---|---|---|\n| T01 | Fill client ID/secret in .env or confirm portal-only access | | open | |\n| T02 | Resolve workspace name/ID and run the control query | | open | |\n| T03 | Run environment discovery pack; write 00_case/environment.md | | open | |\n")
    with open(os.path.join(root, "log/activity.log"), "a", newline="\n") as f:
        f.write(f"{now} bootstrap_case.py created layout from {info['link']}\n")
    print(json.dumps({"parsed": info, "created": created, "root": os.path.abspath(root)}, indent=2))

README = """# {cust} case {ref}: shared IR workspace

Shared staging and ops area. Several agents and analysts write here concurrently.

| Path | Contents | Write rule |
|---|---|---|
| .env | Tenant, workspace, case refs; client ID/secret filled locally | Fill blanks only; never copy the secret elsewhere |
| 00_case/case-summary.md | References, status, UTC timeline | Keep timeline in time order |
| 00_case/environment.md | Per-tenant discovery results: populated tables, sign-in table generation, egress IPs, quirks | Update when discovery is re-run |
| 01_findings/findings.md | Evidence statements with author and source query | Append only |
| 02_iocs/iocs.csv | Indicators with action status | Append rows; update status column only |
| 03_scope/ | Affected users/hosts, one CSV per question | Replace only with a complete re-pull |
| 04_queries/queries.kql | Every query run, with time, author, row count | Append only |
| 05_tasks/tasks.md | Open work with owner and status | Claim before starting |
| 06_raw/ | Raw exports, named YYYYMMDD-HHMMZ_<source>_<what>.ext | Add only, never edit |
| notes/<agent-id>.md | Per-agent scratch | Owner only |
| log/activity.log | UTC time, agent ID, action | Append only |
| tools/ | xdr_hunt.ps1, xdr_readonly_guard.ps1, grid_dump.js, defender_hunt.py, query packs | Add; do not change a tool in use |

All times UTC (the portal renders local time; convert). Tenant {tid}: confirm before every query. Hunting is read-only; containment and resets are recorded in 05_tasks with who did them. Never write tokens, session cookies, pairing codes, secrets or passwords here. Defang URLs outside 02_iocs/iocs.csv.
"""

if __name__ == "__main__":
    main()
```

### xdr_hunt.ps1 (paths A and W)

```powershell
<#
.SYNOPSIS
    Run one Advanced Hunting query through XDRInternals against the case tenant only,
    and file the result and the query log in the shared case folder.

.EXAMPLE
    ./tools/xdr_hunt.ps1 -Id Q13 -Purpose "clickers" -DaysAgo 3 -Query @'
    UrlClickEvents | where Url has "example" | summarize n=count() by AccountUpn
    '@
#>
[CmdletBinding(DefaultParameterSetName = 'Days')]
param(
    [Parameter(Mandatory)][string]$Id,
    [Parameter(Mandatory)][string]$Purpose,
    [string]$Query,
    [string]$QueryFile,
    [Parameter(ParameterSetName = 'Days')][int]$DaysAgo = 7,
    [Parameter(ParameterSetName = 'Range', Mandatory)][datetime]$StartTime,
    [Parameter(ParameterSetName = 'Range')][datetime]$EndTime = (Get-Date),
    [string]$CaseRoot = '/case',
    [string]$Tag,
    [string]$Author = ($env:XDR_AGENT_ID ?? 'xdr-container'),
    [switch]$NoWorkspace,
    [switch]$AllowWideScan
)
$ErrorActionPreference = 'Stop'

if ($QueryFile) { $Query = Get-Content -Raw -Path $QueryFile }
if (-not $Query) { throw 'Provide -Query or -QueryFile.' }
if ($Query -match '(?im)^\s*(search\s+(in\s*\(\s*\*\s*\)|\*)|union\s+\*)' -and -not $AllowWideScan) {
    throw 'search * / union * scans every table and burns tenant CPU. Target tables, or pass -AllowWideScan with a narrow time window.'
}

# --- read the case .env (KEY=VALUE, comments ignored) ---
$envPath = Join-Path $CaseRoot '.env'
if (-not (Test-Path $envPath)) { throw "No .env at $envPath. Mount the case folder at $CaseRoot (docker compose run ... -v '<case folder>:/case')." }
$cfg = @{}
foreach ($line in Get-Content $envPath) {
    if ($line -match '^\s*([A-Za-z0-9_]+)\s*=\s*(.*)$') { $cfg[$Matches[1]] = $Matches[2].Trim() }
}
if (-not $Tag) {
    $tags = $cfg.Keys | Where-Object { $_ -like 'DEFENDER_TENANT_ID_*' } | ForEach-Object { $_.Substring(19) }
    if (@($tags).Count -ne 1) { throw "Pass -Tag; .env has tenant entries for: $($tags -join ', ')" }
    $Tag = @($tags)[0]
}
$tenantId = $cfg["DEFENDER_TENANT_ID_$Tag"]
$workspaceId = $cfg["DEFENDER_WORKSPACE_ID_$Tag"]
if ($tenantId -notmatch '^[0-9a-fA-F-]{36}$') { throw "DEFENDER_TENANT_ID_$Tag is missing or not a GUID." }

# --- confirm the live session is on the case tenant before running anything ---
if (-not (Get-Command Invoke-XdrMtoAdvancedHunting -ErrorAction SilentlyContinue)) { Import-Module XDRInternals }
$ctx = Get-XdrTenantContext -Force
$liveTenant = $ctx.AuthInfo.TenantId
$tenantList = @()
try { $tenantList = @(Get-XdrMtoTenantList | ForEach-Object { $_.tenantId }) } catch { }
if ($liveTenant -ne $tenantId -and $tenantList -notcontains $tenantId) {
    throw "Session is on tenant $liveTenant ($($ctx.AuthInfo.TenantName)); case tenant is $tenantId. Re-run Connect-XdrByBrowserExtension from a browser signed into the case tenant."
}

$p = @{ QueryText = $Query; TenantIds = @($tenantId); ErrorAction = 'Stop'; WarningAction = 'Continue' }
if ($PSCmdlet.ParameterSetName -eq 'Range') { $p.StartTime = $StartTime; $p.EndTime = $EndTime } else { $p.DaysAgo = $DaysAgo }
if ($workspaceId -and -not $NoWorkspace) { $p.SelectedWorkspaces = @{ $tenantId = @($workspaceId) } }

$runUtc = (Get-Date).ToUniversalTime()
$r = Invoke-XdrMtoAdvancedHunting @p
# Module versions differ: some return {Schema, Results, Quota}, current ones return typed rows
# (and $null for zero rows). Handle both, and never count a null as a row.
$wrapped = $r -and @($r)[0] -and @($r)[0].PSObject.Properties['Results']
$rows = @($(if ($wrapped) { @($r)[0].Results } else { $r }) | Where-Object { $null -ne $_ })
$schema = if ($wrapped) { @($r)[0].Schema } else { $null }
$quota = if ($wrapped) { @($r)[0].Quota } else { $null }
# Every row must belong to the case tenant. Anything else is another customer's data: file nothing.
$foreign = @($rows | Where-Object { $_.PSObject.Properties['TenantId'] -and "$($_.TenantId)" -ne $tenantId } | ForEach-Object { "$($_.TenantName) ($($_.TenantId))" } | Select-Object -Unique)
if ($foreign) { throw "Rows from another tenant came back for case tenant ${tenantId}: $($foreign -join ', '). Nothing was filed." }

# --- file outputs ---
$stamp = $runUtc.ToString('yyyyMMdd-HHmm') + 'Z'
$raw = Join-Path $CaseRoot '06_raw'
New-Item -ItemType Directory -Force -Path $raw, (Join-Path $CaseRoot '04_queries'), (Join-Path $CaseRoot 'log') | Out-Null
$base = Join-Path $raw "${stamp}_ah_${Id}"
[pscustomobject]@{ id = $Id; tenantId = $tenantId; workspaceId = $(if ($p.SelectedWorkspaces) { $workspaceId } else { $null })
    runUtc = $runUtc.ToString('o'); window = $(if ($p.DaysAgo) { "P$($p.DaysAgo)D" } else { "$($StartTime.ToUniversalTime().ToString('o'))/$($EndTime.ToUniversalTime().ToString('o'))" })
    query = $Query; schema = $schema; quota = $quota; results = $rows } |
    ConvertTo-Json -Depth 12 | Set-Content -Encoding utf8 "$base.json"
if ($rows.Count) { $rows | Export-Csv -NoTypeInformation -Encoding utf8 "$base.csv" }

$hdr = "// $Id | $($runUtc.ToString('yyyy-MM-dd HH:mm'))Z | $Author | XDRInternals tenant=$tenantId ws=$(if ($p.SelectedWorkspaces) { $workspaceId } else { 'none' }) | $($rows.Count) | $Purpose"
Add-Content -Encoding utf8 (Join-Path $CaseRoot '04_queries/queries.kql') "`n$hdr`n$($Query.Trim())"
Add-Content -Encoding utf8 (Join-Path $CaseRoot 'log/activity.log') "$($runUtc.ToString('yyyy-MM-ddTHH:mm'))Z $Author ran $Id ($Purpose): $($rows.Count) rows -> 06_raw/$(Split-Path -Leaf $base).json"

Write-Host "$Id rows=$($rows.Count) tenant=$tenantId workspace=$(if ($p.SelectedWorkspaces) { $workspaceId } else { 'none' }) -> $base.json"
if (-not $rows.Count) { Write-Warning 'Zero rows: validate against known-present data before recording a negative.' }
$rows
```

### xdr_readonly_guard.ps1 (path A)

```powershell
# Dot-source after Import-Module XDRInternals:  . /case/tools/xdr_readonly_guard.ps1
# Shadows every XDRInternals command that changes tenant state with a function that
# throws, so a hunting session cannot isolate a device, run live response, edit an
# incident or push data into a customer workspace by accident. Read-only Get-*
# cmdlets and the hunting executors are untouched. The module-qualified name
# (XDRInternals\<cmdlet>) still works, deliberately, for the response owner.
$xdrWritePatterns = @(
    'Set-Xdr*', 'New-Xdr*', 'Remove-Xdr*', 'Merge-XdrIncident', 'Move-XdrAlertToIncident',
    'Invoke-XdrEndpointDeviceAction', 'Invoke-XdrEndpointDeviceLiveResponseCommand',
    'Invoke-XdrEndpointDeviceAutomatedInvestigation', 'Invoke-XdrEndpointDevicePolicySync',
    'Connect-XdrEndpointDeviceLiveResponse', 'Disconnect-XdrEndpointDeviceLiveResponse',
    'Stop-XdrEndpointDeviceAction', 'Export-XdrToSentinel', 'Export-XdrAzureDataExplorer',
    'Invoke-XdrRestMethod'
)
# Local preferences the analyst may legitimately change in-session.
$xdrAllowed = @('Set-XdrConnectionSettings')
$blocked = foreach ($cmd in (Get-Command -Module XDRInternals -ErrorAction SilentlyContinue)) {
    if ($xdrAllowed -contains $cmd.Name) { continue }
    foreach ($p in $xdrWritePatterns) {
        if ($cmd.Name -like $p) {
            $n = $cmd.Name
            Set-Item -Path "function:global:$n" -Value ([scriptblock]::Create(
                "throw `"$n is blocked by the read-only hunting guard. Hand this action to the response owner.`""))
            $n; break
        }
    }
}
Write-Host ("Read-only guard active: {0} state-changing XDRInternals commands blocked." -f @($blocked).Count)
```

### grid_dump.js (path C)

```javascript
// Paste via javascript_tool once per page load, then call __dump(start, end).
// Returns "N rows" then pipe-joined rows. Tool output truncates near 1,500
// characters, so page through in slices of about 8 to 12 rows.
window.__dump = (a = 0, b = 50) => {
  const g = document.querySelector('[role=grid]');
  if (!g) return 'no grid on page';
  const rows = [...g.querySelectorAll('[role=row]')].slice(1).map(r =>
    [...r.querySelectorAll('[role=gridcell]')].slice(1).map(c => {
      let t = c.innerText.trim();
      if (!t) { const s = c.querySelector('[title]'); t = s ? s.getAttribute('title') : c.textContent.trim(); }
      const l = t.split('\n').map(s => s.trim()).filter(Boolean);
      return (l[0] || '').replace(/, 20\d\d/, '');
    }).join('|'));
  return rows.length + ' rows\n' + rows.slice(a, b).join('\n');
};
__dump(0, 10);
```

### defender_hunt.py (path D)

```python
#!/usr/bin/env python3
"""Read-only Advanced Hunting client (Graph runHuntingQuery), multi-customer.

usage: set -a; . ./.env; set +a
       python3 tools/defender_hunt.py TAG "<KQL>" [ISO8601 timespan] > 06_raw/<YYYYMMDD-HHMMZ>_ah_<what>.json

Reads DEFENDER_TENANT_ID_<TAG>, DEFENDER_CLIENT_ID_<TAG>,
DEFENDER_CLIENT_SECRET_<TAG>, DEFENDER_WORKSPACE_ID_<TAG>. Sends the workspace
ID on every call when set, because a missing or wrong one silently falls back
to the caller's primary workspace. Status, row count, tenant and workspace go
to stderr; JSON to stdout.
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request

TOKEN_URL = "https://login.microsoftonline.com/{t}/oauth2/v2.0/token"
HUNT_URL = os.environ.get("DEFENDER_HUNT_URL", "https://graph.microsoft.com/v1.0/security/runHuntingQuery")


def need(name):
    v = os.environ.get(name, "").strip()
    if not v:
        sys.exit(f"{name} is not set; fill it in .env and re-source it")
    return v


def token(t, c, s):
    data = urllib.parse.urlencode({"client_id": c, "client_secret": s,
        "scope": "https://graph.microsoft.com/.default",
        "grant_type": "client_credentials"}).encode()
    req = urllib.request.Request(TOKEN_URL.format(t=t), data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req) as r:
        tok = json.load(r).get("access_token")
    if not tok:
        sys.exit("no access_token returned; check app registration and consent")
    return tok


def hunt(tok, query, timespan, ws, tenant):
    body = {"Query": query}
    if ws:
        body["workspaceId"] = ws
    if timespan:
        body["Timespan"] = timespan
    req = urllib.request.Request(HUNT_URL, data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {tok}",
                 "Content-Type": "application/json; charset=utf-8"}, method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            status, p = r.status, json.load(r)
    except urllib.error.HTTPError as e:
        sys.stderr.write(f"HTTP {e.code}: {e.read().decode(errors='replace')}\n")
        if e.code == 429:
            sys.stderr.write("CPU quota hit: narrow the window or simplify; do not loop retries\n")
        sys.exit(1)
    schema, rows = p.get("schema", []), p.get("results", [])
    sys.stderr.write(f"status={status} rows={len(rows)} cols={len(schema)} tenant={tenant} workspace={ws or 'NOT SET'}\n")
    if not ws:
        sys.stderr.write("no workspaceId sent: Sentinel tables resolve to the caller's primary workspace\n")
    if not rows:
        sys.stderr.write("zero rows: run a control query against known data before recording a negative\n")
    return {"schema": schema, "results": rows}


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    tag = sys.argv[1].upper()
    t = need(f"DEFENDER_TENANT_ID_{tag}")
    c = need(f"DEFENDER_CLIENT_ID_{tag}")
    s = need(f"DEFENDER_CLIENT_SECRET_{tag}")
    ws = os.environ.get(f"DEFENDER_WORKSPACE_ID_{tag}", "").strip()
    print(json.dumps(hunt(token(t, c, s), sys.argv[2],
                          sys.argv[3] if len(sys.argv) > 3 else None, ws, t)))
```