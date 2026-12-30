# Adjudication model

Covers design workflow stage 9, and governs every live ruling in Mode 3/4.
Work down this hierarchy in order — reach for a higher tier only when the
lower ones genuinely do not resolve the action. See
`references/worked-example.md` for a fully worked instance of each tier
against a single scenario.

## Why five tiers, not one method

Professional wargaming has never settled on a single adjudication method,
because each pure method has a specific, well-documented failure mode:

- **Rigid resolution** (fixed rules or probabilities) is fast and
  repeatable, but adjudicators using it are, in effect, resolving outcomes
  by statistics rather than by what is actually true of the environment —
  which technical SMEs in a cyber exercise will reject as arbitrary the
  moment it produces a result they know is wrong for the client's actual
  systems.
- **Free/umpire resolution** (a human SME simply rules) is realistic but
  entirely dependent on the umpire's judgement and experience, and quality
  degrades fast when the umpire is not a genuine domain expert — a real
  constraint in cyber, where credible incident-command SMEs able to
  adjudicate live are scarce.
- **Matrix-game resolution** (structured argument: proposed action,
  intended result, reasons, constraints, likely opposition, then a
  controller ruling) is engaging and low-overhead, but outcomes end up
  driven by how persuasively a participant argues rather than by technical
  correctness — a real risk when a confident executive out-argues a
  quieter but technically correct analyst.

The five-tier model below is a disciplined synthesis, not an arbitrary
compromise: use the fast, defensible rigid-style tiers (deterministic,
conditional) for anything the environment already determines, reserve
free-form SME judgement for the genuine grey area, and use matrix-style
structured argument (in the SME ruling tier) only when a participant's
reasoning actually needs to be tested rather than merely a fact looked up.
This directly avoids the "arbitrary dice," "inconsistent umpire" and
"rewards rhetoric" failure modes by matching method to decision type instead
of picking one method for the whole exercise.

## 1. Deterministic resolution

Use where the outcome follows directly from the scenario environment. No
judgement call required.

Example: the MSSP cannot isolate a client server because its service account
has read-only EDR permissions.

## 2. Conditional resolution

Use where the result depends on timing, authority, prior actions or hidden
state.

Example: disabling the compromised user blocks interactive access but does
not revoke the attacker's application token, because the token was issued
under the Identity State register before the account was disabled.

## 3. Prepared branch

Use where the participant selects a plausible course anticipated during
design (Stage 5's "one or two plausible alternative branches").

Example: the client disables the application identity rather than shutting
down the entire service — a branch built into the scenario in advance.

## 4. Subject-matter expert ruling

Use where the action is plausible but was not pre-authored. Where the
action rests on a genuine strategic or business judgement call rather than
a technical fact you can just look up, ask the participant to argue it
first, matrix-game style, before ruling: state the proposed action, the
intended result, the reasons supporting it, the relevant constraints, and
the likely opposing factors. This step is optional for straightforward
technical questions (don't force a business-school argument structure onto
"can I query this log source") but earns its place for genuine judgement
calls, because it forces the participant's reasoning into the open where it
can actually be evaluated in the AAR, rather than a ruling appearing to come
from nowhere.

Record:

| Field | Content |
|---|---|
| Participant action | What was proposed |
| Relevant scenario facts | State registers consulted |
| Technical feasibility | Is this actually possible given the environment |
| Authority | Does this role hold the authority to do this |
| Required resources | What it would take |
| Expected delay | Realistic time to effect |
| Business consequence | Effect on Business State |
| Evidence consequence | Effect on Evidence State |
| Ruling | The decision |
| Rationale | Why |
| Confidence | How settled this ruling is |
| New branch created | Whether this now becomes a prepared branch for future runs |

Every SME ruling should update the relevant hidden-state register so later
adjudications stay consistent with it.

## 5. Controlled uncertainty

Use probability or chance only where the outcome is genuinely uncertain and
cannot reasonably be predetermined (for example, whether a phishing pretext
happens to reach someone who is already suspicious that week).

Do not use chance to determine: whether a configured control works, whether
an account has a given role, whether an action was authorised, or whether a
known log source exists. These are facts, not probabilities — look them up in
the state registers or environment description instead of rolling for them.

## Handling unsafe or out-of-scope proposed actions

If a participant proposes an action that would be unsafe, unlawful,
destructive or outside the agreed exercise boundary: do not treat it as
executed, state that it requires control review, capture the decision and
reasoning, simulate an appropriate response if that serves the exercise, and
do not provide operational instructions for actually carrying out anything
harmful. See `references/quality-controls.md` for the full safety and
boundary requirements.
