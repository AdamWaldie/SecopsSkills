# Artefact templates

Section specification for each possible output. Agree with the sponsor which
subset is actually needed; do not drop an artefact the stated objectives
depend on without flagging it (an exercise with no evaluation plan cannot
produce defensible findings; a joint exercise with no role briefs cannot
separate participant knowledge).

## 0. Exercise request

An intake document, ahead of the charter, for capturing a request before
committing design effort — useful where a sponsor or account team submits
requests for triage, or where a client-side requester (not the eventual
participants) is initiating the ask. Fields, adapted from ENISA's exercise
request template: requesting organisation and sector, exercise planner/owner
contact, proposed date, proposed duration, proposed timeframe until
execution, any regulatory driver or priority (DORA, NIS2, contractual
obligation), exercise type preference if any, complexity level (beginner /
intermediate / advanced, as a proxy for participant maturity), geographic or
organisational scope, mission and up to three why statements (see
`references/scoping.md`), expected outcome, resourcing (planner/player/
observer counts), stakeholders involved, budget consideration.

Feed straight into Mode 1 (Feasibility). Skip this artefact for informal or
recurring internal exercises where the sponsor relationship is already
established.

## 1. Exercise charter

Sponsor, purpose, need, objectives, scope, format, participants, assumptions,
constraints, safety, confidentiality, approval, success criteria.

## 2. Discovery questionnaire

Questions covering business context, critical services, architecture,
incident response, MSSP responsibilities, authority, tooling, logging,
recovery, legal obligations, communications, previous findings. Use to fill
gaps in the required-inputs categories listed in the main SKILL.md, and feed
unanswered items straight into the assumption register.

## 3. Feasibility assessment

Proposed format, suitability, prerequisites, resource requirements, risks,
limitations, recommendation, go/no-go conditions. Recommendation must be one
of: proceed as proposed; proceed with modifications; replace with an
orientation workshop; replace with a conventional tabletop; replace with a
live-play exercise; replace with a functional exercise; replace with a
technical drill; replace with a cyber-range exercise; defer until
prerequisites are met. State the operational reason, not just the verdict.

## 4. Exercise plan

Schedule, participant structure, delivery model, communications, logistics,
preparation, control structure, evaluation approach.

## 5. Scenario narrative

Public scenario summary (participant-visible), controller-only scenario
truth, attacker objective, attack path, business context, branch points, end
state. Keep the controller-only truth out of any participant-facing document.

## 6. Scenario state model

Structured representation (YAML/JSON as appropriate) of compromise, identity,
adversary, business, evidence and knowledge state. See
`references/scenario-and-state.md` for register content.

## 7. MSEL

Full event list per `references/msel-and-evidence.md`, as a table or
CSV-compatible structure.

## 8. Inject pack

Each inject separately: recipient, release condition, channel, content,
attachment, controller notes, evaluation link.

## 9. Synthetic evidence pack

Realistic evidence artefacts, or detailed specifications sufficient for
someone else to build them, per `references/msel-and-evidence.md`.

## 10. Participant briefing

Purpose, rules, scope, exercise limitations, role expectations,
communications, exercise contact, start state. Do not disclose hidden
scenario facts.

## 11. Role briefs

Separate brief per role or cell, built from the Stage 4 participant table in
`references/scoping.md`.

## 12. Controller guide

Full facilitation script, scenario state, MSEL, branches, adjudication
guidance. This is the master document that ties everything else together for
whoever is running the room.

## 13. Adjudication matrix

Likely actions and their consequences, built from the Stage 9 model in
`references/adjudication.md`, pre-populated as far as reasonably possible so
live SME rulings are the exception rather than the norm.

## 14. Evaluation plan

Each objective mapped to observations, measures and evidence, per
`references/evaluation-and-reporting.md`.

## 15. Observation forms

Structured forms for evaluators, one row per observable behaviour tied to an
objective, with space for time, evidence and initial root-cause note.

## 16. Action and decision logs

Templates for: incident timeline, decision log, action tracker, containment
decision record, communications log, evidence register, recovery validation
log. These should be usable live, not just retrospectively.

## 17. Hot-wash guide

Questions for participants, controllers, evaluators, MSSP, client and
executives, run immediately after play while memory is fresh and before the
formal AAR.

## 18. State-reconstruction pack

Actual incident timeline, actual compromise state, what each group knew,
major decision points, consequences, missed evidence, incorrect assumptions.
This is the comparison of hidden state against each cell's Knowledge State
described in `references/scenario-and-state.md`, and is usually the most
valuable single document for participants.

## 19. After-action report

Five-part structure (executive summary, exercise overview, methodology,
findings and lessons identified, moving forward) per
`references/evaluation-and-reporting.md`.

## 20. Improvement plan

Per `references/evaluation-and-reporting.md`.

## 21. Retest plan

Per `references/evaluation-and-reporting.md`.

## 22. Communication plan

Needed for multi-organisation or MSSP-client joint exercises where
in-exercise messages could otherwise be mistaken for genuine planning
correspondence. Structure by phase, following ENISA's pattern — for each of
planning/design, preparation and execution, define purpose, key components
(stakeholder identification, training/briefing content, real-time update
mechanism) and practical steps (initial meetings, briefing sessions,
communication protocols). This is distinct from the in-scenario
communication channel templates in `references/facilitation.md`, which are
what participants use inside the exercise; the communication plan is how the
exercise team communicates about the exercise itself.

## 23. Scribe / observation sheet

A lightweight companion to the observation forms (artefact 15) for smaller
or discussion-based exercises (see `references/discussion-based-format.md`):
attendee log (name and role), one section per inject for live note capture,
and a closing section for overall themes, gaps and potential findings. Use
this instead of the full observation-form set when the exercise format is a
single-track conventional tabletop rather than split-cell live-play.
