# Regulatory and assurance context

Regulation is now a primary driver of exercise rigour, not a background
concern. What follows is what actually changes in the design when one of
these applies. Confirm current detail with the client or a web search before
quoting specifics back to them; regulatory guidance moves faster than this
file can be kept current, and getting a regulatory citation wrong to a
client is worse than not citing one.

## NCSC Cyber Incident Exercising (CIE) — UK

NCSC assures providers, via CREST and IASME, to deliver two exercise types
to a published technical standard: tabletop and live-play (the standard's
own definition of live-play is that "different participants typically
receive different sets of injects," run under an exercise control function
in near-real-time — which is exactly the split-cell model this skill treats
as default). Delivering to this standard, and being able to say so, is a
genuine UK MSSP differentiator; it also gives a concrete, external
definition of "live-play" to anchor Stage 3 scoping conversations with a
client who has not exercised this way before.

## DORA (EU) — Digital Operational Resilience Act

In force since 17 January 2025. The Threat-Led Penetration Testing (TLPT)
Regulatory Technical Standards became applicable from 8 July 2025. TLPT is
intelligence-led red-teaming, not a tabletop, so it is not something this
skill designs directly — but two of its disciplines are directly
transferable and worth adopting even for non-TLPT clients in DORA scope:

- **Intelligence-led scenario grounding.** TLPT scenarios are built from
  actual threat-intelligence-derived attacker profiles, not generic themes.
  Apply the same discipline to Stage 5 scenario design for any DORA-scope
  client — pull from the client's own threat context, not a stock scenario.
- **Mandatory purple-team closure.** TLPT requires a purple-team session
  after the red-team phase to walk through findings jointly with the
  defenders. Apply the same principle to a hybrid tabletop-plus-technical
  exercise (`references/methodology.md`, cyber ranges section): close a
  technical component with a joint session, not just a written report.

For a significant entity in DORA scope, TLPT is required at least every
three years; a well-run annual tabletop programme is what fills the gap
between those cycles and is often the artefact a client points to when
asked what they do in the interim.

## NIS2 (EU)

Makes leadership personally accountable for cybersecurity risk management,
which is the direct justification for treating board/executive exercises as
a distinct exercise type rather than a scaled-down technical tabletop (see
`references/discussion-based-format.md` for the lighter format most
executive sessions should actually use). When a client cites NIS2 as the
driver, the exercise need (Stage 1) should usually resolve to something like
"can our board demonstrate it exercised oversight of a cyber incident," not
a technical capability question — and the objectives and evaluation
criteria should be written accordingly (decision quality and governance
process, not technical response speed).

## SEC cyber disclosure rules (US-listed or US-exposed clients)

The four-business-day materiality disclosure requirement (Item 1.05 8-K,
smaller reporting companies from 15 June 2024) means any scenario touching a
US-listed client or a client with significant US exposure should include an
explicit **materiality-determination inject**: who assesses whether an
incident is material, on what basis, and against what clock. This is a
distinct decision from "should we tell customers" or "should we tell the
regulator" — treat it as its own objective, not folded into a generic
communications objective, because the disclosure decision has its own
timeline and its own decision-maker in most clients' governance structures.

## When none of these apply

Most internal SOC/IR exercises and many smaller MSSP clients are not in
scope for any of the above. Do not manufacture regulatory framing where it
does not exist — an internal exercise for a client with no EU or US
exposure should be scoped against its own IR plan and contractual
obligations, not against a regulation that does not apply to it. Ask
directly whether a regulatory driver exists during session initialisation
rather than assuming one.
