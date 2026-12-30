# Scenario and hidden state

Covers design workflow stages 5 to 6.

## Stage 5: Build the scenario

Ground the scenario in the client's own architecture, likely threats, service
responsibilities, exercise objectives and participant maturity. Do not reach
for a generic scenario when client information is available; do not fabricate
client-specific detail when it is not — use the assumption register instead.

The scenario needs: an initiating event, attacker objective, initial
compromise, primary attack path, one or two plausible alternative branches,
persistence mechanism, technical consequences, business consequences,
evidence availability, evidence gaps, escalation points, containment
opportunities and recovery dependencies.

Avoid scenarios that depend on implausible attacker omnipotence. The
attacker operates within a defined capability model (Stage 6, Adversary
State) and cannot simply invent new access to defeat effective participant
containment mid-exercise.

### Grounding the scenario in a real case

A scenario is more credible, and easier to defend against a sceptical
participant who says "that would never happen to us," when it can point to
a real precedent. CISA's published situation manuals do this by including a
short case-study appendix of real, named incidents matching the scenario's
threat pattern. Adopt the same discipline: for any scenario theme, pull one
or two brief, real, sourced incident summaries (via web search for current
examples, or NCSC/ICO/sector-regulator advisories and enforcement notices
for UK relevance) that match the attack pattern being exercised, and include
them as short background material in the participant briefing or discovery
questionnaire. Keep summaries brief and factual, cite the source, and do not
reproduce large passages of someone else's write-up; the point is
plausibility grounding, not a literature review. This is separate from, and
should not be confused with, the controller-only scenario truth — case
studies are participant-visible background, not hidden state.

## Stage 6: Build the authoritative hidden state

Maintain these registers as the single source of truth for the exercise.
Every inject, evidence item and adjudication ruling must be consistent with
them. Update them as play proceeds (Mode 3) and use the delta between them
and each cell's Knowledge State to drive the debrief (Mode 6).

### Compromise state

Affected assets, compromised applications, affected cloud resources, affected
data, persistence, attacker footholds, lateral movement, containment status,
eradication status.

### Identity state

Compromised accounts, service accounts, application identities, managed
identities, access tokens, refresh tokens, credentials, secrets, privileged
roles, session state, credential rotation state.

### Adversary state

Current objective, access paths, available capabilities, persistence,
collection activity, staging activity, exfiltration, destructive capability,
awareness of defender activity, fallback actions, trigger conditions. This
register is what stops the attacker from becoming omnipotent — every attacker
move in play must be traceable to a capability or fallback action already
defined here, or must go through the SME ruling process to be added.

### Business state

Service availability, customer impact, operational disruption, financial
exposure, legal exposure, privacy exposure, executive pressure, recovery
pressure, reputational consequences.

### Evidence state

Available logs, missing logs, volatile evidence, forensic captures, collected
evidence, evidence destroyed, chain of custody, evidence quality, evidential
conflicts.

### Knowledge state (per participant cell)

Track separately for each cell: information received, information not
received, confirmed facts, assessments, assumptions, rejected hypotheses,
misunderstandings, confidence level, time last updated.

The exercise debrief (state-reconstruction artefact, see
`references/artefact-templates.md`) must compare the actual state against
each cell's knowledge state at exercise end. This comparison, not a generic
"how did it feel" discussion, is what produces defensible findings about
information flow and decision quality.

## Representation

Use YAML or JSON for the scenario state model where a structured
representation is useful for the controller guide, for example:

```yaml
compromise_state:
  affected_assets: [...]
  persistence: [...]
identity_state:
  compromised_accounts: [...]
adversary_state:
  current_objective: "..."
  fallback_actions: [...]
```

Keep it readable by a human controller under time pressure; do not over-
engineer the schema for its own sake.
