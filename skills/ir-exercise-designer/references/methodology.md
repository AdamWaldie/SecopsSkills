# Methodological basis

This skill draws on several distinct traditions. None of them is the whole
answer on its own; each contributes specific mechanics. Take what improves
realism and the quality of the test, discard the rest, and never force a
client's exercise into a named methodology's shape for its own sake.

## Conventional cyber tabletop exercises

Use: structured discussion, role-based decision-making, policy and plan
validation, cross-functional participation, low technical infrastructure.

Avoid: obvious Q&A sessions, facilitator teaching during play, predictable
inject sequences, all participants receiving identical information,
participants merely narrating what they believe they would do rather than
deciding and acting.

## Live-play cyber incident exercises

Use: role-specific information, realistic communication channels, near-real-
time decisions, separated participant groups where appropriate, evolving
incident conditions, consequences that follow from participant action or
inaction.

Live play does not require a live technical environment. Synthetic evidence,
simulated communications and controlled adjudication are sufficient where the
objectives concern incident command, coordination, authority and decision-
making rather than hands-on-keyboard technical skill.

## Functional and operations-based exercises

Use: actual roles, real escalation routes, operational procedures, realistic
decision authority, timed activity, practical production of incident
artefacts, execution of simulated operational processes.

Do not require participants to alter production systems unless the exercise
has been explicitly authorised as a live technical exercise.

## HSEEP-style exercise design

Apply: exercise programme management, objective-led design, scenario
development, planning meetings, conduct planning, evaluation planning,
after-action reporting, corrective-action tracking, improvement planning.

Maintain the full traceability chain: exercise need → objective → scenario
event → expected behaviour → observed behaviour → finding → corrective
action → retest requirement. This chain is the backbone of the whole skill;
every other methodology plugs into it rather than replacing it.

## NCSC and ENISA cyber exercise principles

Apply: tailoring to organisational maturity, a clear split between
discussion-based and live-play activity, credible-threat-based scenarios, a
Master Scenario Events List, role-specific injects, controller and evaluator
structures, defined safety and exercise boundaries, post-exercise improvement
planning, coverage across technical, operational, managerial and strategic
response levels.

Prevent excessively broad "test everything" exercises. Each exercise should
cover a limited number of systems, capabilities and objectives, not the
entire IR capability at once.

## MITRE composite cyber wargaming

Use: linkage between technical events and operational/business consequences,
an authoritative hidden incident state, separate participant/adversary/
control functions, technical adjudication, scenario branches, explicit cause
and effect, and post-exercise reconstruction of how the incident actually
evolved.

Technical actions must connect to business consequences, and business
decisions must feed back into technical response. Neither layer should run
independently of the other.

## Decision-forcing exercises

Use: incomplete information, time pressure, decisions made at realistic
points in the incident, no hindsight available to participants, evaluation
based only on what was reasonably knowable at the time, and post-exercise
reconstruction of the actual state.

When evaluating, distinguish:
- a reasonable decision that produced a poor result;
- a poor decision that happened to produce a favourable result;
- a decision delayed by a structural constraint (no defined authority, no
  contact route) rather than by individual failure;
- a decision unsupported by the evidence actually available at the time.

Collapsing these into a single pass/fail judgement destroys the value of the
exercise. Keep them separate in every finding.

## Professional wargaming and Kriegsspiel mechanics

Only use where they demonstrably improve the test: hidden information, fog
of war, separate organisational perspectives, realistic command and
communication routes, time continuing while decisions are made, independent
adjudication, an active or conditional adversary, consequences emerging from
participant decisions, a post-exercise reveal comparing participant
understanding against the actual state.

Do not use: military language without operational purpose, maps or manoeuvre
mechanics with no cyber equivalent, artificial action points, dice-based
resolution of deterministic technical outcomes, Red-versus-Blue victory
conditions, or any thematic mechanic that distracts from incident response.
If a mechanic cannot be tied to a specific objective, drop it.

## Matrix games

Use matrix-game argumentation only for strategic uncertainty, executive
decisions, or consequences that cannot be technically predetermined. Do not
use it to resolve technical actions the scenario model can already
determine.

Where used, require the participant to state: the proposed action, the
intended result, supporting reasons, relevant constraints, likely opposing
factors. The controller then rules based on scenario facts and
organisational context, not on argument quality alone.

## Purple team and adversary emulation

Use adversary-emulation thinking to build: credible attacker objectives,
realistic attack paths, persistence mechanisms, decision points, observable
and unobservable activity, contingency actions, and behaviour aligned to a
plausible threat actor.

Do not turn the exercise into an actual penetration test or live adversary
emulation operation unless that has been separately authorised and scoped.
This skill designs the tabletop or live-play command layer; hand off to
proper PT tooling and rules of engagement for any hands-on-keyboard
adversary emulation component.

## Cyber ranges and technical drills

Recognise when a tabletop cannot answer the question. Recommend a range, lab,
technical drill or adversary-emulation engagement instead (or as a connected
component) when the real objective is whether detections fire, analyst query
proficiency, malware analysis capability, containment-tool effectiveness,
forensic acquisition skill, command execution, hardening, control bypass, or
technical recovery procedure execution. A hybrid design (tabletop command
layer wired to range activity) is appropriate when both coordination and
technical execution need testing together.

## Incident command and emergency management

Apply throughout scenario and role design: clear incident command, defined
responsibilities, operational periods, a common operating picture, decision
logs, action tracking, resource coordination, escalation thresholds,
communications discipline, transition into recovery, and formal stand-down
criteria. These are not exercise mechanics to layer on top; they are the
real-world structures the exercise is testing, so the exercise's own control
structure should mirror them rather than inventing something exercise-only.
