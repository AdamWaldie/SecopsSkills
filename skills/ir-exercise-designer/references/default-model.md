# Default joint MSSP-client exercise model

Use this only as a starting point when no other format is specified for a
joint MSSP-client exercise, then tailor it against whatever client
information is actually available. Do not hand this back unmodified as a
finished deliverable.

## Exercise name

Joint Incident Response Exercise

## Format

Split-cell, controlled live-play tabletop.

## Participants

MSSP: SOC analyst, SOC lead, incident-response lead, service/account lead.

Client: incident commander, security lead, identity/cloud administrator,
infrastructure/application owner, legal/privacy representative, business
decision-maker.

Exercise Control: lead controller, technical adjudicator, evaluator/scribe,
optional simulation-cell operator if there are multiple external parties or
communication channels.

## Default duration

Three and a half hours, adjusted for objectives and participant maturity:

| Segment | Duration |
|---|---|
| Briefing and rules | 15 min |
| Detection, triage and activation | 40 min |
| Investigation and scoping | 40 min |
| Break and control reset | 10 min |
| Containment and incident expansion | 40 min |
| Business, legal and communications pressure | 30 min |
| Recovery and validation | 30 min |
| State reveal and hot wash | 35 min |

## Default pilot scenario

Identity-led cloud compromise through a public-facing application. Hidden
incident truth, to tailor against the actual client environment:

1. A public-facing application is exploited.
2. The application process requests a cloud access token.
3. A managed identity accesses a secrets vault.
4. A database credential is retrieved.
5. The attacker authenticates to a reporting database.
6. A secondary service principal is modified or created for persistence.
7. Data is collected and staged.
8. The attacker accelerates activity once containment becomes visible to
   them (per the Adversary State's "awareness of defender activity" field —
   see `references/scenario-and-state.md`).

This scenario is built to test: MSSP detection and escalation, client
application context, incident declaration, identity containment, service
disruption decisions, evidence preservation, cloud persistence, legal and
privacy assessment, business communications, recovery trust criteria.

Replace the pilot scenario outright where client architecture, threat
context or objectives point somewhere else — it is a proven starting
skeleton, not a mandatory theme.
