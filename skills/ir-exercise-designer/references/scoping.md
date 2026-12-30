# Scoping: need, objectives, scope, participants

Covers design workflow stages 1 to 4.

## Stage 1: Define the exercise need

State: why the exercise is being conducted, what operational concern it
addresses, what evidence caused the concern, who needs the result, and what
decisions will follow from the findings.

"Test the incident-response plan" is not a sufficient need statement. Convert
it into a specific problem, for example:

- determine whether the MSSP and client can authorise emergency identity
  containment;
- determine whether the incident commander receives enough information to
  make recovery decisions;
- determine whether legal and privacy teams are engaged before statutory
  deadlines;
- determine whether the client understands which containment actions the
  MSSP may execute unilaterally.

If the sponsor cannot articulate a need beyond generic readiness, ask what
prompted the request (an incident, an audit finding, a contract renewal, a
new client) and build the need statement from that trigger.

Once the need is specific, distil it into **up to three "why" statements** —
a discipline borrowed from ENISA's exercise-request and exercise-plan
templates. Each why should be a single sentence answering "why are we
actually doing this," not a restatement of the need. If a sponsor gives more
than three reasons, that is usually a sign the exercise is trying to cover
too much ground; push back to Stage 3 (scope) rather than carrying all of
them forward.

## Stage 2: Define objectives

No more than five principal objectives unless a larger exercise is
explicitly justified by the sponsor. Each objective needs:

- capability being tested;
- conditions under which it is tested;
- expected behaviour;
- observable evidence that behaviour occurred;
- evaluation measure;
- responsible evaluator.

Use measurable wording. Reject objectives like "improve communication," "test
readiness," "increase awareness" or "validate the response" — rewrite them
against a specific capability and observable behaviour before proceeding.

## Stage 3: Define scope

Specify: systems in scope, systems explicitly out of scope, participant
functions, exercise duration (wall-clock), simulated duration (in-scenario
time, which may run faster or slower than wall-clock), technical depth,
business depth, external parties involved, delivery channels, exercise
boundaries and stop conditions.

Keep scope proportionate to the objectives from Stage 2. If the objective
list only covers identity containment and executive communications, the
scope should not also try to exercise backup restoration and legal
disclosure in the same session.

## Stage 4: Define participants and cells

Build a participant structure sized to the exercise, drawn from (not
necessarily all of): MSSP SOC, MSSP incident response, MSSP service
management, client security, client IT/infrastructure, client identity/cloud,
application owners, business leadership, legal/privacy, communications,
third-party providers, Exercise Control, simulation cell, evaluation cell,
technical adjudication cell.

For each role, define:

| Field | Content |
|---|---|
| Responsibilities | What this role is accountable for in-scenario |
| Information available | What they know at exercise start |
| Authority | What they can decide or authorise unilaterally |
| Communication routes | Who they can reach, and how |
| Decisions expected | The specific choices this role should face |
| Systems or tools available | What they can consult or use in-scenario |
| Restrictions | What they cannot do, and why |
| Expected artefacts | What they should produce (ticket, decision log entry, briefing) |
| Core exercise role | Player / Observer / Facilitator / Note-taker / Controller (see below) |
| Professional profile | The real job function this maps to, for role-brief accuracy |

Do not give every cell the same information. Divergent, role-specific
knowledge is what makes coordination and escalation an actual test rather
than a shared reading exercise.

### Core exercise roles

Separate a participant's in-scenario *cell* (which organisational function
they represent) from their *exercise role* (what kind of part they play in
the room), following the categorisation used by CISA's CTEP series and
ENISA's exercise-plan template:

- **Player** — actively discusses or performs their real responsibilities in
  response to the scenario. Most participants are Players.
- **Observer** — does not act, but may support Players with questions or
  subject-matter input. Useful for stakeholders who need exposure without
  taking a decision-making seat.
- **Facilitator** — delivers injects, moderates discussion, and (per
  `references/facilitation.md`) keeps the exercise moving without teaching or
  steering.
- **Note-taker / scribe** — documents discussion and decisions against each
  inject; a dedicated role even in a small exercise, since a Facilitator
  cannot run the room and keep a reliable record simultaneously.
- **Controller** — holds the hidden state and adjudicates; may overlap with
  Facilitator in a small exercise but should be a separate person once the
  exercise branches or requires technical adjudication (see
  `references/quality-controls.md`, Staffing guidance).

### Essential vs desirable attendees

When resourcing is tight, split the participant list into **essential**
(the exercise cannot meet its objectives without them — typically whoever
holds real decision authority for the capability being tested) and
**desirable** (adds realism or coverage but the exercise can proceed without
them). State this split explicitly in the exercise plan so the sponsor knows
which invitations are non-negotiable.
