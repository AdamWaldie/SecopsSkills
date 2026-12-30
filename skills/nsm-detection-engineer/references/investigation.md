# NSM Detection Engineering — Investigation Workflow

Moving efficiently from an alert to a confirmed disposition using network telemetry, and starting from a threat model to surface evidence before an alert fires.

---

## The NSM pivot sequence

When an alert fires, work through this sequence before reaching a disposition.

1. **Validate the signal.** Is this a genuine match against the detection logic, or a data quality issue — malformed log, schema change, parsing error?

2. **Establish context.** What host? What time? What role does this host have in the environment? Is this behaviour anomalous for this specific host, or is it consistent with its function?

3. **Pivot to session data.** What other sessions occurred around the same time from the same source? What destinations were contacted before and after the triggering event?

4. **Pivot to transaction data.** What was the protocol-level content of those sessions? What were the request and reply patterns?

5. **Pivot to DNS.** What domains did this host query in the period leading up to and during the suspicious activity? DNS queries often precede C2 establishment and lateral movement initiation.

6. **Assess scope.** Has the same behaviour, same destination infrastructure, or same account appeared on any other host? Is this an isolated event or part of a broader pattern?

7. **Reach a disposition.** Confirmed incident — escalate with evidence chain. Suspected incident requiring further data — document reasoning and escalate for investigation. Documented false positive — record the specific reason and recommend suppression logic.

Never close an alert at step 1 or 2. Alerts that are closed without pivoting to session and transaction context are not triaged — they are discarded.

### The two-stage model

Every NSM investigation has two stages. Stage 1 — Detection: an initial signal (alert, anomaly, threat intelligence hit) identifies a potentially compromised host or suspicious behaviour. Stage 2 — Scope expansion: using session, transaction, protocol, and DNS logs, determine what else the identified host or actor touched, when, and what was transferred.

A detection programme that operates only at Stage 1 produces alert counts, not investigations. Stage 2 is where the actual value of NSM is realised — it converts a single alert into a scoped understanding of adversary activity. Apply newly developed detections or newly acquired threat intelligence to historical session data to assess how long the activity has been occurring and what else was affected.

---

## Hypothesis-driven hunting

### The hypothesis loop

1. State a specific adversary action — "adversary is staging data for exfiltration via DNS tunnelling"
2. Enumerate what observable evidence this action must produce in available NSM data types (session, transaction, DNS, statistical, full content)
3. Determine which data types must be present to observe that evidence
4. Write a detection or hunting query to surface it
5. Validate against known-good traffic to assess false positive rate
6. If no matches: determine whether the behaviour is not occurring, the data type is absent, or the detection logic is wrong — these are different problems requiring different responses

### Failure modes

**Hypothesis without data validation** — writing detection logic without first confirming that the required NSM data type is present and correctly parsed in the target environment produces detections that silently never fire.
