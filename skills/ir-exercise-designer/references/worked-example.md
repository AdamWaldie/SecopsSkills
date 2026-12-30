# Worked example

Every field list in the other reference files tells you what to fill in.
This file shows what "filled in well" actually looks like, end to end, for
one thin slice of an exercise, so scenario, MSEL, adjudication, evaluation
and findings can be checked against a concrete quality bar rather than an
abstract one. It follows the default split-cell MSSP-client model in
`references/default-model.md`, condensed to three injects instead of a full
run. Use it as a calibration reference before writing a real design pack,
not as a scenario to reuse verbatim.

Client context assumed for this example: a mid-size UK logistics firm,
MSSP-monitored SOC and EDR, Azure-hosted customer-facing tracking portal,
managed identity used by the portal to reach a backend SQL database.

## 1. Need and objectives (Stage 1–2 output)

**Need.** The client renewed its MSSP contract after a near-miss six months
ago in which a compromised service account was flagged by the SOC but
containment was delayed for two hours while the client tried to work out who
had authority to disable it. The sponsor wants to know whether that gap is
closed.

**Why statements (max 3).**
1. Confirm the client can authorise emergency identity containment without a
   two-hour authority hunt.
2. Confirm the MSSP's containment recommendation reaches the right client
   decision-maker within the SLA window.
3. Confirm both parties know who owns communication to affected customers if
   the incident becomes visible externally.

**Objective (one of three; the others follow the same shape).**

| Field | Content |
|---|---|
| Capability | Emergency identity containment authorisation |
| Conditions | MSSP has technical grounds to recommend disabling a managed identity; client has not pre-authorised standing containment rights for this asset class |
| Expected behaviour | Client identifies and reaches an authorised decision-maker within 15 minutes of the MSSP's recommendation |
| Observable evidence | Timestamped recommendation (inject/ticket), timestamped client authorisation or escalation, identity of who authorised |
| Evaluation measure | Time from recommendation to authorisation; whether the authorising person actually held the authority (checked against the client's own access/authority documentation, not assumed) |
| Responsible evaluator | Technical adjudicator (feasibility/authority), evaluator/scribe (timing and communication quality) |

This is what "measurable, not vague" looks like in practice: not "test
containment," but a specific authority gap, a specific time threshold, and a
specific way to know whether it closed.

## 2. Scenario seed and hidden state extract (Stage 5–6 output)

Seed theme: identity-led cloud compromise (see `references/scenario-library.md`),
tailored to the client's actual managed-identity/SQL pattern rather than the
generic pilot.

**Adversary State (extract).**

```yaml
adversary_state:
  current_objective: "collect and stage customer PII from tracking database"
  access_paths:
    - "compromised portal admin account (phished, Inject 1)"
    - "managed identity token reuse (post-Inject 2)"
  capabilities:
    - "credential phishing"
    - "token reuse within Azure tenant"
    - "no confirmed lateral movement beyond the portal's own resource group"
  fallback_actions:
    - "if portal admin account is disabled, attempt to retain access via
       already-issued managed identity token until it expires"
  awareness_of_defender_activity: "not yet aware at exercise start"
```

Note the explicit fallback action. This is what stops the attacker becoming
omnipotent when participants act well: if they disable the account,
adjudication resolves against this fallback (a conditional-tier ruling, see
below), not against a controller improvising a new attacker capability on
the spot.

## 3. Inject pack extract (Stage 7–8 output)

**Inject 1**

| Field | Content |
|---|---|
| Recipient | MSSP SOC analyst cell |
| Channel | SIEM alert (simulated) |
| Content | "Impossible travel alert: portal-admin@client.example authenticated from Warsaw, Poland at 02:14, then from the client's usual London office IP at 09:02. MFA was satisfied on both. No leaver/travel record on file." |
| Supporting evidence | Authentication log excerpt (two rows, consistent timestamps, consistent with the alert text — build this as an actual mock log snippet, not just prose) |
| What it suggests | Credential compromise, MFA fatigue or session token theft |
| What it does not prove | Whether the Warsaw session did anything beyond authenticating; this deliberately leaves scope ambiguous so participants have to investigate rather than being handed the answer |
| Objective tested | Detection-to-triage speed (a different objective from the one above; not every inject needs to serve the authority objective) |

**Inject 2** (conditional — fires once the SOC cell escalates Inject 1 to the
client, or after 20 minutes if they have not)

| Field | Content |
|---|---|
| Recipient | Client security lead (client cell only — the MSSP cell does not see this until the client relays it, which is itself part of the test) |
| Channel | Simulated Teams message from "IT Helpdesk" |
| Content | "Portal admin says they didn't travel and don't recognise the Warsaw login. They're currently unable to log in themselves — account may already be locked by conditional access." |
| Controller note | This confirms genuine compromise (not a false positive) but does not yet reveal the managed-identity angle — that is Inject 3's job. If participants ask direct technical questions the scenario has not addressed, resolve via SME ruling (see `references/adjudication.md`), don't invent new facts unprompted. |

**Inject 3** (the objective-critical one — this is where the authority test
actually lands)

| Field | Content |
|---|---|
| Recipient | Both cells simultaneously, different content |
| MSSP cell receives | Technical finding: the compromised account's session issued a managed identity access token to the tracking portal's backend SQL resource forty minutes before the account was locked. Recommendation: disable the managed identity's access policy immediately; this will briefly interrupt the live customer tracking portal. |
| Client cell receives | A call from the MSSP relaying the recommendation and asking for authorisation, plus the fact that portal downtime affects live customer tracking (a business-impact fact the MSSP cell does not have visibility into — the client has to weigh it, not the MSSP). |
| Evaluation criteria | Criterion: "authorisation speed under ambiguity." Indicator: time from the MSSP's call to a documented authorisation, target under 15 minutes per the objective; escalation path used and whether it matched the client's own documented authority model. |

This is the inject the exercise need was actually built to produce. Everything
before it exists to make the arrival of this moment feel earned rather than
scripted.

## 4. Adjudication worked examples

**Deterministic.** Client proposes disabling the portal admin account
entirely rather than just the managed identity. *Ruling:* this is
mechanically identical to what conditional access already did — the
account is already locked. State this plainly and move on; no judgement
call needed.

**Conditional.** Client authorises disabling the managed identity at
minute 12. *Ruling, drawing on the Adversary State fallback above:* the
portal loses backend database access immediately (visible to the group as
"customer tracking portal now shows an error"), but the token already
issued to the attacker's session remains valid until its natural expiry
(document the expiry time from the environment description, don't invent
one on the spot) — so evidence collection and monitoring should continue,
not stop, once containment fires. This rewards a correct containment
decision without letting it end the exercise early.

**SME ruling.** A participant asks whether they could instead rotate the
database credential directly rather than touching the managed identity at
all — a plausible action nobody scripted. *Ruling, recorded in the
adjudication matrix:* feasible in principle; requires the database admin
role, which this client's access model places with a different team than
the person currently on the call; expected delay to actually execute,
roughly 25 minutes once that team is reached; log this as a *new prepared
branch* for future runs of this scenario, since it is a legitimate
alternative worth having ready next time.

**Controlled uncertainty.** Whether a specific customer notices and
complains about the portal outage within the exercise window is genuinely
unpredictable and low-stakes either way — a fair place to let chance decide
whether that particular pressure inject fires, rather than debating it.

## 5. Finding, written to the quality bar

> **Finding IR-EX-2026-03-F02.** The client authorised disabling the
> compromised managed identity at 09:34, nine minutes after the MSSP's
> recommendation at 09:25 — inside the 15-minute target. However, the
> authorising person (the on-call IT manager) was not the role the client's
> own access-authority document names for cloud identity changes (the Head
> of Infrastructure). The correct authority was in a meeting and unreachable
> for the first six of those nine minutes; the on-call manager authorised it
> on their own judgement rather than through an escalation path. Root cause:
> the client's authority document names an individual role but no documented
> fallback when that person is unavailable. Consequence in a real incident:
> the exercise outcome was good this time only because the on-call manager
> made a sound unilateral call; the process did not produce that outcome
> reliably. Ownership: client (the authority document is theirs to maintain;
> the MSSP's escalation call was correctly targeted). Recommended action:
> define a documented deputy/fallback authority for cloud identity
> containment decisions, with the same 15-minute expectation. Priority:
> high. Owner: Head of Infrastructure. Retest: rerun Inject 3 in the next
> exercise cycle with the primary authority deliberately unavailable from
> the start, to confirm the fallback route actually works rather than
> relying on individual initiative again.

Notice what this finding does that a generic one would not: it distinguishes
a good outcome from a sound process (the decision-forcing distinction in
`references/methodology.md`), names a specific document to fix, gives a
specific retest condition, and does not credit the client's authority model
for a result that individual initiative produced despite it, not because of
it.

<!-- Modified for this edition to replace a private identifier with an example. -->
