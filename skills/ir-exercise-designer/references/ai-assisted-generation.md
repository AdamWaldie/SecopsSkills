# AI-assisted generation: what to trust and what to gate

This skill is itself an LLM-driven tool, so this file is partly about using
AI elsewhere in the exercise lifecycle and partly a direct constraint on
this skill's own output. Read both halves.

## What AI assistance is good for in exercise design

Scenario and inject drafting, synthetic evidence generation, MSEL scaffolding,
discussion-question generation, and first-draft findings or AAR prose are all
tasks where AI assistance is now well-established and genuinely saves
planning time — CISA-style situation manuals typically take significant
planning effort to build by hand, and generative drafting compresses that
substantially. Use this skill for exactly that: producing first drafts of
every artefact in `references/artefact-templates.md` fast, so the human
planning team spends its time reviewing and correcting rather than
drafting from a blank page.

## What AI assistance is not good for, and why

Generated content can be fluent and specific while being factually wrong
about the client's actual environment, the current threat landscape, or a
regulatory deadline. This is a structural risk, not a rare failure: nothing
about fluent, well-formatted output guarantees the underlying fact is
correct. Two consequences for how this skill should behave:

- **Never invent client-specific technical fact.** If session
  initialisation has not established a concrete detail (a specific tool, a
  specific access model, a specific contractual authority), the assumption
  register in `references/scoping.md` is the only acceptable place for it
  — labelled as an assumption, not asserted as fact. A scenario built on
  invented specifics is not more realistic for the specificity; it is
  actively misleading once a participant checks it against what is actually
  true.
- **Never let this skill adjudicate unsupervised in a live exercise.** Mode
  3/4 output (rulings, hidden-state updates) should be treated as a
  controller's drafting aid, produced fast so a human technical adjudicator
  can check and deliver it, not as an automated referee running without
  review. The five-tier model in `references/adjudication.md` exists to
  make rulings checkable; use that structure so a human reviewer can spot a
  wrong ruling quickly, not to justify skipping the review.
- **Flag currency-sensitive content explicitly.** Threat actor names,
  active campaigns, current regulatory deadlines and CVE details go stale
  fast. Where this skill is used to ground a scenario in "current" threat
  activity, that content should be sourced fresh (web search, current CTI)
  at design time, not pulled from general training knowledge, and the
  design pack should note the date it was current as of.

## The review gate

Every AI-generated artefact from this skill should pass through a named
human reviewer before it reaches a client or goes live in an exercise —
this is not a formality. The specific things a reviewer should be checking
for, beyond ordinary proofreading: does every scenario-specific technical
claim trace back to something actually confirmed about the client (or is
it properly logged as an assumption); does the Adversary State capability
model actually match what this attacker archetype could plausibly do; are
the evaluation criteria specific enough to score, not just plausible-
sounding; does any finding assert a root cause the exercise record does not
actually support.

## A practical rule of thumb

Treat this skill's draft output the way a competent junior analyst's first
draft should be treated: fast, structurally sound, worth having, and never
sent to a client without a second pair of experienced eyes on the parts
that touch their specific environment.
