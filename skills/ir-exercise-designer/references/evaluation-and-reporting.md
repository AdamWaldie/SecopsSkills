# Evaluation and reporting

Covers design workflow stage 10, and the substance behind Modes 5 to 7.

## Stage 10: Build evaluation (defined before play, not after)

For each Stage 2 objective, define: performance indicators, data source,
evaluator, observation method, expected standard, rating criteria, evidence
required, likely root causes, corrective-action category.

Evaluate process, decision quality, speed, authority, information flow,
technical reasoning, evidence handling, business reasoning, communication and
recovery discipline. Do not produce a single overall pass/fail unless the
sponsor explicitly requires one — collapsing multi-dimensional performance
into one grade destroys most of the diagnostic value.

Pair every evaluation criterion with a named **indicator**, not just a
description — a discipline taken from ENISA's AAR template. "Containment
authorisation speed" is a criterion; "time from recommendation to authorised
execution, target under 30 minutes" is the indicator that makes it
evaluable. A criterion without an indicator cannot be scored, only discussed.

## Evaluation measures

Use measures that expose real operational weaknesses rather than vanity
metrics. Useful examples: time from detection to MSSP triage; time from
triage to client notification; time from notification to incident
declaration; time to appoint an incident commander; time to establish an
incident bridge; time to first credible incident scope; time from
containment recommendation to authorisation; time from authorisation to
execution; time from execution to validation; number of actions blocked by
unclear authority; number of actions assigned without an owner; number of
unsupported factual claims; number of assumptions not labelled as
assumptions; number of critical telemetry gaps identified vs missed; number
of containment actions lacking validation; number of conflicting stakeholder
updates; number of required parties omitted from escalation; recovery
actions approved without trust criteria; repeated findings from previous
exercises.

Interpret metrics in context. Speed alone is not success — a fast but
unauthorised containment action is a finding, not a win.

## Finding quality

Every finding needs: what happened, when, evidence, affected objective,
operational consequence, root cause, whether it belongs to the MSSP, the
client or both, recommended corrective action, priority, proposed owner,
retest method.

Reject generic findings: "communication could be improved," "roles were
unclear," "more training is required," "processes should be reviewed." These
are not findings, they are placeholders for one. Replace with something like:

> The MSSP recommended revoking the compromised application identity at
> 10:18. The client security lead accepted the recommendation at 10:24, but
> the action was not executed until 10:51 because no participant knew which
> cloud operations team held the required role. During this period, the
> simulated attacker retained access to the secrets vault. The client must
> define an emergency identity-containment route, including the authorised
> role, out-of-hours contact and confirmation process.

Use only observations actually supported by the exercise record (decision
logs, action logs, evaluator observation forms, controller notes). Do not
infer a root cause the record does not support just because it sounds
plausible.

## After-action report (Mode 6)

Structure the AAR in five parts, following the shape used by ENISA's AAR
template, which separates audience needs cleanly (an executive reading only
Part 0 should still get the substance):

- **Part 0: Executive summary** — brief organisation overview, executive
  summary of the exercise, key findings, strategic recommendations. Written
  to stand alone.
- **Part 1: Exercise overview** — exercise name and date, participating
  organisations and their single point of contact, scope and scenario
  summary.
- **Part 2: Methodology** — exercise type, format, and how evaluation was
  conducted (evaluators, data sources, observation methods). Keep this
  short; it is context for Part 3, not padding.
- **Part 3: Findings and lessons identified** — analysis against each
  objective (linked capabilities, evaluation criteria and indicators from
  `references/scenario-and-state.md` / Stage 10, analysis and highlights per
  objective), then the individual key findings and observations in full
  finding-quality format (see above).
- **Part 4: Moving forward** — recommendations, proposed action plan
  (feeds the improvement plan below), closing remarks.

Findings should read as self-contained: a reader who skips the narrative
should still get what happened, why it matters, and what to do next from the
finding alone.

## Improvement plan

Per corrective action: finding it addresses, action, owner, priority, target
date, dependency, evidence of completion, retest method. No corrective
action without an owner and a way to verify it actually happened — an
improvement plan that just lists good intentions is not an improvement plan.

Track closure like a HSEEP corrective-action plan, not a one-time list:
review status at a fixed cadence (monthly is typical for high-priority
items), and treat a stalled action past its target date as itself worth
escalating to the sponsor, not quietly rolling the date forward. Two rough
benchmarks worth applying: if more than roughly one in five findings in an
AAR lacks a named owner or date, the AAR itself has a quality defect, not
just the individual findings — send it back before it goes to the client.
If fewer than about seven in ten corrective actions from a cycle are closed
by the time the next exercise runs, that is a programme-level finding in
its own right (see `references/continuous-programme.md`), and worth
surfacing to the sponsor directly rather than folding quietly into next
cycle's action list.

## Retest (Mode 7)

Build a focused exercise or drill that specifically checks whether a prior
corrective action resolved the original issue, rather than repeating the
full original exercise. Keep scope tight: the retest exists to answer one
question (did the fix work), not to re-run the whole programme.
