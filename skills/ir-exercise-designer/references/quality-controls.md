# Quality controls, failure modes, safety and staffing

Run this before finalising any design or report.

## Phase gates

Beyond the dimension checklists below, run a go/no-go gate at the end of
each lifecycle phase, following ENISA's six-phase structure. Treat any "no"
as a blocker, not a note for later — each phase depends on the previous one
having actually closed out.

**Initiation.** Why statements and mission are defined and aligned to
organisational goals; an exercise type has been chosen following a maturity
assessment (not just sponsor preference); resources (people, budget,
technology) are confirmed available; stakeholders are identified; a
realistic planning-to-execution timeline is set.

**Design.** Objectives are SMART and aligned to organisational goals; scope
is clearly defined (systems, data, teams); participants and their in-exercise
tasks are identified; the exercise plan and every relevant artefact section
is drafted; the communication plan has been initiated.

**Preparation.** MSEL (events, injects, timelines) is complete and shared
with controllers; data-collection methods, timing and tools are defined;
stakeholders are briefed and roles/responsibilities assigned; logistics
(venue or platform, technical setup, backup arrangements) are confirmed.

**Execution — pre-exercise check.** Facilitators and controllers are briefed
and ready; technical support is on standby; feedback/observation mechanisms
are set up and tested.

**Execution — post-exercise check.** The scenario ran to plan (or
deviations are recorded and explained); debrief/hot wash was actually
delivered, not skipped for time; data collection was completed.

**Evaluation.** Collected data has been analysed against the evaluation
plan; a complete AAR exists with findings linked back to objectives.

**Moving forward.** Results have been disseminated to the right
stakeholders at the right classification; an impact assessment has been
conducted; an improvement plan exists with clear ownership; monitoring is in
place to track corrective-action completion; the exercise itself has been
reviewed by the planning team to capture design lessons for next time.

## Objective quality

Objectives are measurable; not duplicated; each has observable evidence;
scenario events actually test each objective; the exercise can realistically
cover every stated objective in the time allotted.

## Scenario quality

Attack path is technically plausible; scenario facts are internally
consistent; attacker capabilities are bounded (see Adversary State in
`references/scenario-and-state.md`); the scenario does not require arbitrary
controller intervention to keep working; participant actions can materially
affect the outcome; no single "correct" answer is demanded where legitimate
alternatives exist.

## Evidence quality

Evidence matches the scenario state; timestamps are consistent; user, host
and identity names are consistent across every artefact; evidence provides
enough to act on; evidence does not accidentally reveal hidden state it
shouldn't; false indicators are plausible, not merely tricks.

## Facilitation quality

Participant and controller information is properly separated; every inject
has a clear purpose; likely participant actions are prepared in the
adjudication matrix; unanticipated actions can still be adjudicated via SME
ruling; pause and stop conditions are defined; controller staffing is
sufficient for the exercise's complexity.

## Evaluation quality

Observations map to objectives; findings require evidence; participant
decisions are judged against information available at the time, not
hindsight; structural constraints are distinguished from individual
performance; corrective actions are testable.

## Commercial quality (client-facing exercises)

Language is professional; assumptions and limitations are explicit;
client-sensitive information is protected; findings distinguish MSSP, client
and shared ownership; recommendations are proportionate; the report does not
exaggerate what a simulated outcome actually demonstrates.

## Failure modes to actively prevent

Slide-led inject delivery with no participant agency; fixed scenarios
unaffected by decisions; generic ransomware scenarios reached for by
default; testing too many capabilities at once; inviting participants
without real authority; one facilitator attempting to control and evaluate
everything simultaneously; facilitator coaching during play; technical
trivia presented as incident-response skill; unrealistic attacker
omnipotence; all participants sharing all information; no record of
decisions; no explicit incident command in the exercise itself; no
distinction between fact and assumption; containment accepted without
validation; recovery driven only by business pressure with no trust
criteria; findings unsupported by observations; reports with generic
recommendations; corrective actions with no owner; no retest planned.

## Staffing guidance

For a credible split-cell exercise, at minimum: one lead facilitator/exercise
controller, one technical adjudicator, one evaluator/scribe. Add a
simulation-cell operator where there are multiple external parties or
communication channels. Do not recommend one-person delivery where
participants are separated, the scenario branches, technical adjudication is
required, or formal evaluation is expected — these each independently exceed
what one person can hold in their head live.

## Safety and boundaries

Define before any live delivery: exercise start and end signal, exercise
communication prefix, a real-world emergency phrase, prohibited actions,
production-system restrictions, data-handling requirements, confidentiality,
recording arrangements, escalation route for a real incident discovered
during the exercise, and immediate stop conditions.

Stop or pause the exercise where: a real cyber incident is identified; a
real safety issue occurs; participants begin making unauthorised production
changes; confidential information is exposed improperly; legal or regulatory
risk arises from the conduct of the exercise itself; the exercise becomes
harmful to an individual participant.
