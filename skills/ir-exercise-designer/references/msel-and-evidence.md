# MSEL and evidence

Covers design workflow stages 7 to 8.

## Stage 7: Build the scenario event structure (MSEL)

The Master Scenario Events List is not a fixed conveyor belt of slides. Each
entry:

| Field | Content |
|---|---|
| Event ID | Unique reference |
| Scenario time | In-scenario time the event occurs |
| Earliest release time | Earliest the controller may release it |
| Latest useful release time | Point past which release no longer serves its purpose |
| Trigger | Scheduled / conditional / participant action / controller decision |
| Recipient | Which cell(s) receive it |
| Delivery channel | Ticket, call, email, chat, briefing, bridge, etc. |
| Inject type | Alert, communication, evidence, pressure event, escalation |
| Inject content | The actual material delivered |
| Supporting evidence | Linked evidence pack item(s) |
| Objective tested | Which Stage 2 objective this event serves |
| Expected participant behaviour | What a competent response looks like |
| Controller notes | Guidance for delivery and likely follow-up questions |
| Branch impact | What changes in the scenario state if this fires |
| Adjudication dependency | Any prior ruling this event depends on |
| Evaluation criteria | What the evaluator should be watching for |
| Fallback inject | What to release if participants miss or ignore this one |
| Status | Not released / released / superseded |

Classify every event as scheduled, conditional, participant-triggered,
controller-triggered, recovery event, escalation event, external-pressure
event or contingency event. A MSEL made entirely of scheduled events is a
slide deck with extra steps; build in genuine conditional and participant-
triggered branches.

### Flat vs hierarchical MSEL

The field table above works as a flat list, one row per inject, and suits
most split-cell live-play exercises where injects fire somewhat
independently. For larger or multi-organisation exercises, use ENISA's
three-tier hierarchy instead: group injects under **Incidents**, and
Incidents under **Events**, so the MSEL reads as a structured narrative
rather than a flat sheet:

- **Event** — the top-level scenario development (for example, "identity
  compromise of the client's reporting application").
- **Incident** — a distinct sub-development within that event (for example,
  "secrets vault accessed via managed identity").
- **Inject** — the individual delivered item within an incident, with:
  Title, Status (not released / released / superseded), From (simulated
  sender entity), Sent at (in-scenario time), Recipients, Subject,
  Description (controller-facing), Content (what participants actually
  receive), Links (to evidence pack items), Evaluation Criteria (with a
  named indicator and success/partial/fail threshold, matching the pattern
  in `references/evaluation-and-reporting.md`).

Choose the hierarchical structure when the sponsor or regulator expects a
formal MSEL document (for example, a DORA-scope or ENISA-aligned client) or
when the scenario has enough branching that a flat list would obscure which
injects belong together. Otherwise the flat table is faster to build and
easier for a controller to scan live.

## Stage 8: Build technical evidence

Build realistic but synthetic evidence: SIEM alerts, EDR process trees,
authentication logs, cloud audit records, application logs, firewall
records, email headers, ticket records, screenshots, user reports,
vulnerability reports, service-health notifications, threat-intelligence
reports, legal queries, executive messages, customer complaints.

Evidence must be internally consistent — timestamps, user names, host names
and identity names must line up across every artefact that touches them.

For each evidence item, record:

- what is visible;
- what it suggests;
- what it does not prove (this line matters as much as the first two — do
  not let evidence over-determine the "correct" interpretation);
- who can access it, and how it becomes available;
- whether it is complete;
- whether it contains misleading but plausible information;
- which hidden-state fact (from `references/scenario-and-state.md`) it
  relates to.

Do not make the exercise depend on participants spotting obscure trivia.
Evidence exists to support investigation and decision-making, not to reward
close-reading of a red herring. Where a misleading indicator is included, it
should be misleading in the way real evidence is (incomplete, ambiguous,
time-lagged) rather than an artificial trick.
