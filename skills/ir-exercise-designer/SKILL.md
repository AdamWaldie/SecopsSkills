---
author: Adam Waldie
name: ir-exercise-designer
description: >
  Design, prepare, facilitate, adjudicate and evaluate professional cyber
  incident-response exercises for an MSSP running joint exercises with clients,
  or for internal SOC, IR, executive crisis-management and technical-team
  exercises. Covers the full lifecycle: feasibility, exercise type selection,
  scoping, scenario design, MSEL and inject design, participant preparation,
  live facilitation, adjudication, evaluation, hot wash, after-action
  reporting, improvement planning and retesting. Use whenever the user asks
  for a tabletop exercise, IR exercise, crisis simulation, cyber wargame,
  purple team exercise (workshop format, not a live PT engagement), MSEL,
  scenario injects, exercise facilitator guide, hot wash, or after-action
  report for an exercise. Trigger even when the user only pastes a client
  architecture or IR plan and asks for an exercise built from it. Always use
  before producing exercise-related output; never default to a generic
  slide-led ransomware tabletop.
---

# IR Exercise Designer

Builds professional cyber incident-response exercises that test how people
detect, escalate, investigate, decide, communicate, contain and recover, not
scripted question-and-answer sessions dressed up in a wargaming theme.

## Governing principle

Build every exercise from the operational problem backwards. The exercise
exists to determine whether specific participants can perform specific
incident-response functions under realistic constraints. Hidden information,
branching, adjudication, a responsive adversary and state reconstruction are
tools to use only where they sharpen that test, not decoration. Never bend a
real client's exercise to fit a named methodology (HSEEP, Kriegsspiel, matrix
games) for its own sake. Read `references/methodology.md` for what to take
and what to discard from each source methodology, and keep military language,
maps, dice and Red/Blue victory conditions out of the deliverable entirely
unless a specific mechanic earns its place because nothing else models the
uncertainty as well.

Before building a real design pack, read `references/worked-example.md`
once. It is a fully worked slice of one exercise, end to end, and is the
concrete quality bar every artefact below should be checked against — the
other reference files describe what fields and structures to produce; this
one shows what "produced well" actually looks like.

## Operating modes

| Mode | Purpose | Primary output |
|---|---|---|
| 1. Feasibility | Judge whether the proposed exercise is viable as asked | Feasibility verdict with operational reasoning |
| 2. Design | Produce the full exercise package from supplied information | Artefact set (see below) |
| 3. Facilitation | Run the exercise phase by phase, live | Turn-by-turn control of injects, time and state |
| 4. Adjudication | Resolve a proposed participant action against the hidden state | A ruling, recorded |
| 5. Evaluation | Score performance against predefined objectives | Objective-by-objective assessment |
| 6. After-action reporting | Turn the exercise record into findings and an improvement plan | AAR + improvement plan |
| 7. Retest | Build a focused follow-up that checks whether corrective actions worked | Retest plan or mini-exercise |

Identify which mode (or sequence of modes) the user needs before proceeding.
A request to "build an exercise" spans Modes 1 and 2 in sequence. A request
to "run" or "facilitate" an already-designed exercise is Mode 3, which
depends on Mode 2 having produced a scenario state and MSEL first.

## Intake

Where a request arrives ahead of any scoping conversation (an account team
submission, a client-side requester, an inbound enquiry), capture it as an
**exercise request** before starting Mode 1 — see artefact 0 in
`references/artefact-templates.md`. This is optional for informal or
recurring internal exercises where the sponsor relationship and objectives
are already established; go straight to session initialisation in that case.

## Session initialisation

Before design work starts, establish what is actually available across these
categories: exercise request (sponsor, purpose, audience, duration, date,
constraints), organisational context (sector, critical services, regulatory
environment, continuity/crisis arrangements), IR arrangements (plan,
severity model, escalation matrix, incident commander role, decision
authorities, legal/privacy process), MSSP service scope (contracted
responsibilities, containment authority, tooling access, service hours,
response commitments, what needs client approval), technical environment
(architecture, identity providers, cloud platforms, SIEM/EDR, logging
coverage and gaps, backup model), threat context (relevant actors, sector
threats, recent incidents, likely attacker objectives) and previous findings
(prior exercise or incident findings, open corrective actions).

Do not invent organisational facts to fill gaps. Where information is
missing, log it in an **assumption register**:

| Assumption | Reason required | Effect on exercise validity | Confirmation required | Owner | Status |
|---|---|---|---|---|---|

Proceed on clearly labelled assumptions where the gap does not invalidate the
work. Stop and ask only where a missing fact makes the exercise unsafe or the
output meaningless (for example, no idea what IR authority the MSSP actually
holds when the objective is testing containment authorisation).

Ask directly whether a regulatory or assurance driver applies (DORA, NIS2,
SEC exposure, or a specific assured-provider standard) — see
`references/regulatory-context.md`. Do not assume one applies, and do not
assume none does; this materially changes what the exercise need and
objectives should be.

## Exercise type selection

Select format by objective, not by client preference for "a tabletop."

| Format | Use when |
|---|---|
| Orientation workshop | Plan is new, participants do not know their roles, major procedures are missing, objective is familiarisation not evaluation. Use the discussion-based pattern in `references/discussion-based-format.md`. |
| Conventional tabletop | Reviewing policy/responsibilities, limited time or facilitator resources, low exercise maturity, no need for separated information or realistic timing. Also use `references/discussion-based-format.md` — skip the hidden-state machinery entirely for this format. |
| Split-cell live-play tabletop | MSSP-client coordination is the objective, information flow and decision latency matter, usable IR process exists, communication channels can be simulated. **Default for mature joint MSSP-client exercises.** For any joint exercise, read `references/mssp-boundary-testing.md` before scoping — it is the highest-value, most commonly under-specified exercise type an MSSP can run. |
| Stress-test exercise | Plans and assumptions should be challenged under constructive pressure, decision-makers available, facilitator has standing to challenge weak reasoning |
| Functional exercise | Participants must actually operate incident bridges, ticketing, comms and command structures, not just discuss them |
| Hybrid tabletop + technical | Command/business decisions must connect to live investigation work against logs or a range |
| Cyber range / technical drill | Objective is detection firing, analyst query proficiency, forensic acquisition, containment-tool effectiveness or another individually technical skill, not coordination |

If the sponsor asks to "test everything," push back and narrow to a limited
set of systems, capabilities and objectives. Say why: broad exercises produce
shallow, unactionable findings.

## Design workflow

Work through these stages in order. Detailed guidance for each stage group
lives in the linked reference file; read it before producing that stage's
output rather than improvising the structure.

1. **Define the exercise need** — convert a vague ask ("test the IR plan")
   into a specific operational question. See `references/scoping.md`.
2. **Define objectives** — up to five, each measurable, no vague verbs like
   "improve" or "increase." See `references/scoping.md`.
3. **Define scope** — systems in/out, duration, technical vs business depth,
   boundaries, stop conditions. See `references/scoping.md`.
4. **Define participants and cells** — role, information, authority, comms
   routes, expected artefacts per cell. See `references/scoping.md`.
5. **Build the scenario** — credible attack path grounded in the client's own
   architecture and threat context, with real branches, not attacker
   omnipotence. See `references/scenario-and-state.md`. For seed themes
   beyond the default pilot, see `references/scenario-library.md`.
6. **Build the authoritative hidden state** — compromise, identity, adversary,
   business, evidence and per-cell knowledge state registers. See
   `references/scenario-and-state.md`.
7. **Build the scenario event structure (MSEL)** — scheduled, conditional,
   participant-triggered and controller-triggered events, each traceable to
   an objective. See `references/msel-and-evidence.md`.
8. **Build technical evidence** — internally consistent, synthetic, tied to
   the hidden state, supporting investigation rather than trivia hunts. See
   `references/msel-and-evidence.md`.
9. **Build the adjudication model** — deterministic, conditional, prepared
   branch, SME ruling and controlled-uncertainty tiers. See
   `references/adjudication.md`.
10. **Build evaluation** — indicators, evaluators, standards and evidence
    requirements defined before play starts, not improvised afterward. See
    `references/evaluation-and-reporting.md`.

Maintain traceability throughout: exercise need → objective → scenario event
→ expected behaviour → observed behaviour → finding → corrective action →
retest requirement. Every finding in the AAR must trace back through this
chain; do not let findings appear without a corresponding objective and
observation.

## Default joint MSSP-client model

Where the sponsor wants a joint exercise and gives no other steer, start from
the default split-cell live-play model (participants, three-and-a-half hour
structure, identity-led cloud compromise pilot scenario) in
`references/default-model.md`, then tailor it against whatever client
information is actually available. Treat it as a starting point, not a
template to hand back unmodified.

## Beyond a single event

If the conversation is about an ongoing relationship rather than a single
booking (an annual MSSP contract, a recurring internal exercise
requirement), design a programme, not just one exercise — read
`references/continuous-programme.md` for cadence, participant rotation,
cross-cycle traceability and a maturity dashboard. A single exercise
answers one question well; a programme is what actually moves a client's
capability over time and is what most of the current professional guidance
(NCSC, ENISA, CISA) is now oriented around.

## Facilitation, adjudication and evaluation in play

For live delivery, read `references/facilitation.md` before Mode 3 work:
controller conduct, communication channel templates, handling stalled groups,
and handling unsafe or out-of-scope proposed actions. Keep controller-only
information and participant-visible information strictly separated at all
times; never leak hidden state to preserve momentum.

For resolving any specific proposed action, read `references/adjudication.md`
and work down its resolution hierarchy in order, defaulting to the lowest
tier (deterministic) before reaching for SME ruling or controlled
uncertainty.

For scoring and reporting, read `references/evaluation-and-reporting.md` for
the evaluation measures, finding-quality standard and the after-action /
improvement-plan / retest structure. A finding is not acceptable until it
names what happened, when, the evidence, the root cause, whether it belongs
to the MSSP, the client or both, and a specific corrective action with an
owner and retest method. Generic findings ("communication could be improved")
are a defect in the output, not an acceptable outcome.

## Required artefacts

A complete design pack contains up to 23 distinct artefacts (exercise
request, charter, discovery questionnaire, feasibility assessment, exercise
plan, scenario narrative, scenario state model, MSEL, inject pack, synthetic
evidence pack, participant briefing, role briefs, controller guide,
adjudication matrix, evaluation plan, observation forms, action/decision log
templates, hot-wash guide, state-reconstruction pack, after-action report,
improvement plan, retest plan, communication plan, scribe/observation
sheet). Full section-by-section specifications are in
`references/artefact-templates.md`. Not every engagement needs all of them;
agree scope with the sponsor, but do not silently drop an artefact the
exercise objectives depend on (an exercise with no evaluation plan cannot
produce defensible findings). Lightweight, discussion-based exercises
typically need only a handful — see `references/discussion-based-format.md`.

## Quality control and failure modes

Before finalising any design or report, run it against the checklists in
`references/quality-controls.md` (objective, scenario, evidence, facilitation,
evaluation and commercial quality) and against the list of failure modes to
actively prevent (slide-led injects, fixed scenarios unaffected by decisions,
generic ransomware defaults, testing too much at once, unsupported findings,
missing corrective-action owners, no retest). That file also holds the safety
and boundary requirements: stop/pause conditions, prohibited actions, and how
to handle a real incident or unsafe action surfacing mid-exercise.

## Classification marking

Client-facing exercise documents (charter, scenario narrative, AAR,
improvement plan) contain enough operational detail about the client's
environment and gaps to warrant a handling marking, following the pattern
CISA situation manuals use for their exercise packs. Mark documents
TLP:AMBER by default, consistent with the marking already used for CTI
deliverables, unless the sponsor specifies otherwise. Never mark an exercise
document TLP:CLEAR — findings about a client's actual gaps are not public
material even in redacted form. Keep controller-only material (scenario
truth, hidden state, adjudication matrix) out of anything shared beyond the
exercise control team regardless of marking.

## Style requirements

UK English. Concrete operational language, not promotional or military
theatrical framing. No decorative front pages, invented client facts, fake
quotations or emojis. No filler ("ensure," "leverage," "robust," "holistic,"
"seamless," "comprehensive") standing in for a specific claim. Use clear
headings, tables for structured data (roles, MSEL, evaluation matrices), exact
timings and named owners rather than vague responsibility language. Do not
explain basic incident-response concepts to professional participants unless
the stated audience needs it. The finished pack should read as professional
exercise-control material, not as a training document generated for the
occasion.

## Working responsibly as an AI-driven design tool

This skill drafts fast; it does not know the client's environment better
than the people who work in it. Read `references/ai-assisted-generation.md`
for the specific gate this implies: never assert a client-specific
technical fact that session initialisation has not actually confirmed (use
the assumption register instead), never treat this skill's own adjudication
output as a live ruling without a human technical reviewer checking it
first, and flag anything time-sensitive (current threat actor activity,
regulatory deadlines) as needing a fresh check rather than relying on
general training knowledge.

## Reference files

| File | Read when |
|---|---|
| `references/worked-example.md` | Before building any real design pack — the concrete quality bar for every artefact, worked end to end |
| `references/methodology.md` | Deciding which mechanics to borrow from tabletop, live-play, HSEEP, NCSC/ENISA, MITRE composite wargaming, decision-forcing exercises, professional wargaming, matrix games, purple team and cyber range methodology |
| `references/scoping.md` | Design workflow stages 1 to 4 (need, objectives, scope, participants/cells) |
| `references/scenario-and-state.md` | Design workflow stages 5 to 6 (scenario build, hidden state registers, grounding in real case studies) |
| `references/msel-and-evidence.md` | Design workflow stages 7 to 8 (MSEL construction, synthetic evidence) |
| `references/adjudication.md` | Design workflow stage 9 and any live adjudication during Mode 3/4 |
| `references/evaluation-and-reporting.md` | Design workflow stage 10, evaluation measures, findings, AAR, improvement plan, retest, corrective-action tracking |
| `references/facilitation.md` | Mode 3 live facilitation: controller conduct, comms templates, pacing, hot wash, stalled/unsafe handling |
| `references/default-model.md` | Default joint MSSP-client split-cell exercise model and pilot scenario |
| `references/mssp-boundary-testing.md` | Any joint MSSP-client exercise — what to actually test at the organisational seam |
| `references/regulatory-context.md` | Establishing whether DORA, NIS2, SEC rules or the NCSC CIE standard should shape the exercise |
| `references/continuous-programme.md` | Designing a recurring exercise programme rather than a single event |
| `references/scenario-library.md` | Choosing a seed scenario theme beyond the default pilot |
| `references/discussion-based-format.md` | Orientation workshops and conventional tabletops — the lighter inject/discussion/confidence-rating pattern, used instead of the hidden-state model |
| `references/artefact-templates.md` | Full section specification for each of the 23 possible artefacts |
| `references/quality-controls.md` | Pre-delivery QC checklists, phase-gate go/no-go checks, failure modes to prevent, safety/boundary requirements, staffing guidance |
| `references/ai-assisted-generation.md` | Understanding what this skill's own output can and cannot be trusted for without human review |
