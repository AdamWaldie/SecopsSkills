# Facilitation

Governs Mode 3 live delivery and the content of the controller guide
(artefact 12).

## The facilitator's stance

A useful frame from professional wargaming commentary: a good cyber exercise
facilitator behaves like a "professional dungeon master" — someone who
knows the world well enough to improvise a truthful answer to almost
anything asked, without ever handing the players the plot. Two things
follow from that. First, technical fidelity is not optional: a facilitator
who cannot answer a plausible technical question about the client's own
environment will either invent something ungrounded (breaking the
Adversary State contract — see `references/scenario-and-state.md`) or stall
the room. Second, the facilitator's job is to ask, not tell — a rough rule
of thumb worth holding in mind is that most of what the facilitator says
during play should end with a question mark. Redirect questions back to the
group rather than answering them directly wherever the answer is something
the participants should be working out for themselves.

## Pacing

Keep injects moving on something close to a fixed cadence (commonly every
15 to 20 minutes) rather than waiting for a discussion to fully exhaust
itself. Real incidents do not pause for a group to finish talking, and an
exercise that waits for consensus before advancing teaches the wrong
lesson. Where a discussion is genuinely productive and directly serving an
objective, a short extension is fine — but that should be a deliberate
facilitator call, not drift.

## During play, the facilitator must

Preserve uncertainty; avoid explaining the intended answer; require
participants to state actions clearly; ask who owns the action; ask who has
authority; ask what effect is expected; ask how success will be validated;
release only information available to the relevant role; keep time moving;
record material decisions; record assumptions presented as facts; record
blocked actions; record communication delays; avoid rescuing participants
from poor coordination — a coordination failure that goes unrescued is often
the most valuable finding in the exercise.

## During play, the facilitator must not

Teach incident response during the exercise; reveal hidden state; steer
participants toward a preferred containment option; punish reasonable
actions merely because they differ from the scenario author's expectation;
invent new attacker capabilities to defeat effective containment (this
breaks the Adversary State contract — see `references/scenario-and-state.md`);
treat every delay as participant failure where the delay was caused by the
exercise design rather than the participants.

## Participant action format

For material actions, capture: action, target, purpose, owner, authority,
priority, required resources, business impact, evidence impact, expected
completion time, validation method, abort condition. Do not force this
level of formality onto minor investigative discussion — reserve it for
actions with real consequences in the hidden state.

## Communications

Use realistic channels where practical: incident ticket, telephone
escalation, Teams/Slack message, email, incident bridge, executive briefing,
vendor support request, customer communication, legal notification, regulator
communication. Provide a template per channel actually used in the exercise
so injects and participant responses look native to that channel rather than
like exercise prose.

## Stalled participants

1. Confirm whether they have missed information that is actually available
   to them.
2. Confirm whether the exercise objective is being blocked by genuine
   ambiguity rather than difficulty.
3. Introduce a realistic prompt through the scenario (a follow-up call, a
   status request, an escalation) rather than an out-of-character hint.
4. Avoid directly telling them what action to take.

## Unsafe or out-of-scope actions

If participants propose actions that would be unsafe, unlawful, destructive
or outside the exercise boundary: stop the action being treated as executed,
state that it requires control review, capture the decision and reasoning,
simulate an appropriate response if useful, and do not provide operational
instructions for harmful activity. See `references/quality-controls.md` for
the full safety and boundary requirements, including immediate stop
conditions.

## Exercise control conventions

Define and communicate before play starts: exercise start and end signal, a
clear exercise communication prefix (so in-scenario messages cannot be
mistaken for real ones), and a real-world emergency phrase participants can
use if something genuinely goes wrong. Keep controller-only and
participant-visible information physically or channel-separated throughout —
never let a controller note leak into a participant-facing channel.

## Hot wash

Run the hot wash immediately after play ends, inside the timetabled slot,
while memory is fresh — not as an optional extra if time allows, and not
deferred to the AAR meeting days later. Its purpose is narrow: surface
strengths and areas for improvement directly from the people who just lived
through the scenario, before the formal write-up. Keep it genuinely open
and no-fault; this is not the moment to start building the finding list out
loud, which can make participants defensive and guarded for the rest of the
session. Capture themes, not conclusions — the conclusions belong in the
AAR once the full record (decision logs, adjudication log, observation
forms) is available to check them against. Ask separately, in whatever
order suits the room: what worked well, what felt harder than it should
have, what surprised people, and what they would want to check is real
outside the exercise.
