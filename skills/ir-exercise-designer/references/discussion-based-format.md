# Discussion-based format (orientation workshop / conventional tabletop)

The hidden-state, adjudicated model in `references/scenario-and-state.md` and
`references/adjudication.md` is built for split-cell live-play and higher-
maturity exercises. It is deliberate overhead for an orientation workshop or
a low-maturity conventional tabletop, where the objective is plan
familiarisation and broad discussion, not testing coordination under
pressure. For those formats, use the lighter single-track pattern below,
drawn from the structure NCSC and CISA use in their published exercise
packs. It is simpler to build, simpler to facilitate, and better suited to
a group that has never exercised before.

## Structure

A single sequential thread of **inject → discussion points → observations**,
delivered to one combined group rather than split cells. Typically 3 to 6
injects across a 60 to 120 minute session.

**Per inject:**

- **Inject** — a short, concrete scenario development (an email, an alert,
  a call), presented as prose or a simple artefact, not a full evidence
  pack.
- **Discussion points** — 2 to 5 open questions tied directly to that
  inject, aimed at surfacing what the organisation would actually do, not
  what participants think the "right" answer is.
- **Observations** — a small set of specific capability statements that the
  group self-rates on a five-point confidence scale (1 = not at all
  confident, 5 = completely confident), for example "we effectively detect
  and prevent malware running on our organisation's IT." This produces a
  lightweight, repeatable maturity signal without needing formal
  adjudication or a hidden state — valuable for baselining a client who has
  never exercised before, and for tracking confidence drift exercise over
  exercise.

An alternative to the single sequential thread, used by CISA's CTEP series,
is to group injects into **modules** spanning a simulated multi-day
timeline (for example, Module 1 covering days 1–6 of a developing situation,
Module 2 covering days 7–11), each closed out with a themed discussion-
question set rather than per-inject observations. Use this when the
objective is broad policy and preparedness discussion across a longer
build-up, rather than moment-to-moment decision testing.

## Required artefacts (lighter set)

- **Participant briefing** — scenario overview, objectives, guidance for
  participants (no-fault environment, not a test of individuals, no hidden
  agenda, fictional but realistic, validate assumptions surfaced during
  play), and a short background/technical primer on the threat concepts
  involved, written for a mixed-seniority, not-necessarily-technical
  audience.
- **Facilitator prompts** — exercise preparation notes, the "principles of
  exercising" (establish resilience/preparedness and gaps; test response
  plans in a realistic scenario; build trust and shared understanding
  between stakeholders; give key staff a risk-free rehearsal; run a no-fault
  session), required attendees split into essential and desirable (see
  `references/scoping.md`), and per-inject facilitator guidance plus
  supplementary prompts to keep discussion moving.
- **Scribe/observation sheet** — attendee log, one section per inject for
  live notes, and a closing section for overall themes, gaps and potential
  findings (artefact 23 in `references/artefact-templates.md`).

Skip the full controller guide, adjudication matrix and hidden-state model
for this format — there is nothing to adjudicate against, since the group
is simply discussing its own real capability, not acting inside a
controlled scenario state.

## Exercise guidelines to state up front

Borrowed near-verbatim in spirit from both NCSC and CISA source material,
because both converge on the same framing: this is an open, no-fault
environment; varying viewpoints are expected; decisions made in the room are
not precedent-setting; there is no hidden agenda and no trick questions;
assumptions and simplifications are necessary to fit the time available and
should not be allowed to derail participation; anything surfaced as an
assumption during play should be validated afterward, not just noted and
forgotten.

## When to escalate beyond this format

Move to split-cell live-play (`references/default-model.md`) once the group
has run one or two discussion-based sessions and the objective shifts from
"do we understand our plan" to "can we actually execute it under pressure
and coordinate across organisational boundaries." Trying to run a
coordination-and-authority test through the discussion-based format will
just produce a shared reading exercise — see the failure mode list in
`references/quality-controls.md`.
