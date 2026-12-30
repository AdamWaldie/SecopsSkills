# Continuous exercise programmes

A single annual exercise is now widely regarded as a compliance minimum
rather than good practice — treat "we ran one tabletop this year" as a
starting point to build from with a client, not a finished programme. This
file covers designing the programme, not any single exercise within it.

## Why cadence matters more than any one exercise

A single high-production exercise generates a rich set of findings once a
year and then goes quiet. A programme of smaller, more frequent exercises
does two things a single event cannot: it catches whether corrective actions
from the last cycle actually worked (see the retest discipline in
`references/evaluation-and-reporting.md`), and it keeps muscle memory live
across a team that inevitably changes membership over a year. Higher-
maturity organisations tend to exercise noticeably more often than the
low-frequency norm; if a client is only running one exercise a year, that
frequency gap is itself worth naming as a finding, not just accepted as
the status quo.

## Structuring a programme, not a single event

**Mix formats by cadence.** A workable pattern: quarterly short-form
discussion-based sessions (`references/discussion-based-format.md`,
60 to 90 minutes, rotating through different objectives and seed themes
from `references/scenario-library.md`) plus one annual full-scope
split-cell live-play exercise (`references/default-model.md`) that goes
deep on the objectives the quarterly sessions have been surfacing gaps in.
Add a hybrid technical/range component (`references/methodology.md`, cyber
ranges section) where the client's maturity and DORA/NIS2 exposure justify
it (`references/regulatory-context.md`).

**Rotate participants deliberately.** Running the same five people through
every session both under-tests the organisation (real incidents involve
whoever is actually on shift, not the exercise regulars) and produces
exercise fatigue in those five people. Plan rotation into the programme
from the start rather than defaulting to whoever attended last time.

**Chain the traceability record across cycles, not just within one
exercise.** The HSEEP-style chain (exercise need → objective → scenario
event → observed behaviour → finding → corrective action → retest) in
`references/methodology.md` should span the whole programme: this quarter's
objectives should visibly include last quarter's unresolved corrective
actions, not just whatever is newly interesting. A programme that never
revisits old findings is really just a sequence of unconnected one-off
exercises wearing a programme's name.

## A maturity dashboard

Track a small set of programme-level metrics across cycles, not just
per-exercise evaluation measures (which live in
`references/evaluation-and-reporting.md`):

- exercise frequency actually achieved versus planned;
- median and worst-case decision latency on the programme's core repeated
  objective (for an MSSP-client programme, this is usually the containment-
  authorisation time from `references/mssp-boundary-testing.md`);
- corrective-action closure rate by the next cycle;
- retest pass rate (corrective actions that were retested and actually held
  up under repeat testing, not just marked complete);
- repeat findings — the same root cause surfacing again is a stronger
  signal than any single exercise's finding list, and should trigger an
  escalation conversation with the sponsor rather than another routine
  action-plan line item.

## Triggers that should pull a session forward, off the planned cadence

A real incident, a major architecture change, a new client entering
regulatory scope (`references/regulatory-context.md`), or a corrective
action from the last cycle that specifically needs retesting are all
reasons to run a focused session ahead of the next scheduled slot, per Mode
7 (`references/evaluation-and-reporting.md`). A programme that only ever
runs on its fixed calendar and never responds to what is actually happening
in the client's environment is optimising for predictability over
usefulness.
