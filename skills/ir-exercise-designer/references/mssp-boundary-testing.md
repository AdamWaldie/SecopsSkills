# MSSP-client boundary testing

This is the highest-value, most under-served exercise type an MSSP can
offer, and the research consistently points to it as a differentiator: most
published tabletop material (CISA, NCSC) is written for a single
organisation exercising itself, and says almost nothing about the seam
between a service provider and its client. This file is the detail behind
the "make the boundary a named objective" instruction in `references/scoping.md`
Stage 4.

## Why this seam matters more than it looks

A discussion-based single-organisation tabletop (`references/discussion-based-format.md`)
tests whether a plan is understood. It cannot surface an MSSP-client
coordination failure, because there is no second organisation with its own
information gaps to coordinate with. Coordination failures are asymmetric-
information failures — they only show up when two cells genuinely do not
know what the other knows, which is why this exercise type requires
split-cell live-play (`references/default-model.md`) as a baseline, not
conventional tabletop.

## What to actually test

Do not settle for a generic "test communication" objective. Pick from, or
adapt, this list of specific, testable boundary questions and turn the
chosen ones into Stage 2 objectives with real evaluation criteria:

- Who declares an incident, using what threshold, and does the MSSP's
  severity model match the client's own severity model or do they diverge
  in a way nobody has reconciled?
- Exactly which containment actions is the MSSP authorised to execute
  unilaterally under the current contract, and does the client's own
  security team actually know this list, or do they assume it is broader
  or narrower than it is?
- When the MSSP recommends an action requiring client approval, what is
  the client's actual authorisation route, and does it hold up when the
  named authority is unavailable (see the worked example in
  `references/worked-example.md`, which is built around exactly this
  question)?
- How does evidence and context actually get handed from MSSP tooling to
  client-side legal, HR or executive stakeholders, and in what format —
  is there a defined handoff, or does it happen ad hoc over email under
  pressure?
- Do the MSSP's SLA clock and the client's own regulatory clock (breach
  notification, SEC materiality, sector-specific reporting) run on the same
  assumptions, or does one party assume the other is tracking a deadline
  neither has actually confirmed?
- If the MSSP's own tooling or access is itself implicated (compromised
  credentials used to access the client environment, for example), does
  the client have a fallback path that does not depend on the MSSP, and do
  they know when to use it?

## Design techniques specific to this exercise type

**Give each cell only what they would actually know.** The MSSP SOC cell
should not automatically know the client's business-impact assessment of a
given asset; the client cell should not automatically know the MSSP's
internal technical confidence level in an alert. Route that information
through the same channels (call, ticket, email) the real relationship
uses, and make the group actually use them, rather than assuming shared
context.

**Build in at least one authority-ambiguity inject.** The single highest-
value inject type for this format is the one where it is genuinely unclear,
from the contract or from documented process, who can authorise the next
step. This is not a design flaw to fix before running the exercise; it is
often the whole point — see the worked example's Inject 3.

**Build in at least one unavailable-decision-maker inject.** The classic
version is the out-of-hours, key-person-unreachable scenario. This tests
whether authority is a person or a role — if the exercise falls apart the
moment one named individual is unreachable, that is the finding.

**Test the direction MSSPs usually don't exercise: the client acting
without the MSSP.** Most MSSP-designed exercises implicitly assume the
MSSP is available and functioning. Include at least one branch where the
client needs to act before or without MSSP input (out-of-hours gap, MSSP's
own systems affected, client's own emergency powers) to test whether the
client's plan actually stands on its own two feet, not just in partnership.

## Evaluation angle specific to this format

Score MSSP and client performance separately, then score the *coordination*
itself as a third, distinct dimension — a finding can legitimately be "both
parties acted correctly and quickly in isolation, but the handoff between
them added twelve minutes that neither party's individual plan accounts
for." This is the finding type most worth surfacing to a client relationship,
because it is invisible to either party's own internal exercise programme
and only shows up in a joint exercise.

## Commercial framing

Position this exercise type to clients as testing the *relationship*, not
grading either party. A client who hears "we're going to find out whether
you know what we can do without asking" is more receptive than one who
hears "we're going to test you." Keep this framing in the exercise charter
and participant briefing, consistent with the no-fault principle in
`references/discussion-based-format.md` and `references/facilitation.md`.
