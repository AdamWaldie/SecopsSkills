---
author: Adam Waldie
name: detection-engineer
description: >
  Standalone detection engineering skill covering the full rule lifecycle: design, author,
  validate, tune, deploy, review, and retire. Trigger on: "write a detection", "detection
  rule", "promote this query", "tune this rule", "FP rate too high", "deploy this rule",
  "detection gap", or any request to produce a persistent deployment-ready detection from
  a behaviour, technique, hunt finding, or incident debrief. Always use before writing
  any standalone detection engineering output.
---

# Detection Engineer

Standalone detection engineering skill covering the full rule lifecycle: design, author,
validate, tune, deploy, and retire. Inputs can be anything — MITRE technique, hunt query
promotion, incident debrief, vendor advisory, gap analysis, or a raw behaviour description.

Platform query syntax defers to installed skills. This skill owns detection logic, rule
structure, quality standards, documentation, and lifecycle management.

---

## Session Initialisation

Establish before proceeding:

1. **Input type** — MITRE technique, hunt query (for promotion), incident debrief,
   vendor advisory, gap analysis result, freeform behaviour description, or existing
   rule (for review/tune/retire).
2. **Target platforms** — Analyst chooses. Same set as threat-hunt-engineer.
3. **Lifecycle stage** — New rule, promotion from hunt, tuning existing, review,
   or retirement.
4. **Environment context** — Known table availability, log gaps, fleet size, or
   noise characteristics (optional but improves tuning guidance).

---

## Lifecycle Stages

### Stage 1 — Design

Define the detection before writing any query.

```
Detection ID:     DET-YYYY-NNN
Name:             [Descriptive — actor/behaviour/technique]
Hypothesis:       What behaviour is this detecting and why is it suspicious?
Trigger Logic:    What observable event or sequence triggers this rule?
MITRE Mapping:    [Tactic] > [Technique] > [Sub-technique] ([ID])
Data Sources:     What log sources / tables are required?
Confidence:       Low / Medium / High  (signal fidelity estimate)
Severity:         Critical / High / Medium / Low / Informational
Coverage Gaps:    Any required sources that may be absent?
Promotion Source: Hunt query ID if promoted (e.g. QRY-001 from HNT-2024-003), else N/A
```

Read `references/design-patterns.md` for detection logic patterns, signal types, and
common design pitfalls before writing rule logic.

### Stage 2 — Authoring

Write the rule for each target platform. Apply deferral logic:

| Platform                    | Defer to skill           | If absent — write inline |
|-----------------------------|--------------------------|--------------------------|
| Sentinel / Defender XDR     | `kql-engineer`           | KQL inline               |
| SentinelOne                 | `powerquery`             | S1QLv2 inline            |
| Network layer (any)         | `nsm-detection-engineer` | Inline                   |
| Splunk SPL                  | No skill                 | Inline                   |
| CrowdStrike LogScale        | No skill                 | Inline                   |
| Exabeam                     | No skill                 | Inline                   |
| Elastic EQL / ES\|QL        | No skill                 | Inline                   |
| IBM QRadar AQL              | No skill                 | Inline                   |

Check `available_skills` at session start. Defer to any newly installed platform skill.

Read `references/rule-formats.md` for deployment-ready rule structure per platform,
including all required metadata fields, scheduling, and output format.

All rules must be behaviour-based. IOCs may be referenced as optional enrichment via
lookup/reference set but must not be the primary trigger condition.

### Stage 3 — Validation and Test Cases

For every rule, produce:

- **True positive test case** — A concrete scenario or synthetic log entry that should
  fire the rule. Describe the activity, the expected matched fields, and expected output.
- **True negative test case** — A scenario that resembles the trigger but should not
  fire (e.g. known-good admin tooling performing similar actions).
- **Edge cases** — Boundary conditions: empty fields, encoded values, atypical but
  legitimate process paths, cloud vs on-prem variants.

Format per test case:

```
Test ID:        TC-001
Type:           True Positive / True Negative / Edge Case
Scenario:       [Description of the activity]
Key Fields:     [field: value, field: value ...]
Expected Result: Fire / No fire
Notes:          [Why this is a meaningful test]
```

### Stage 4 — False Positive Documentation

Produce a structured FP profile for every rule. Read `references/fp-guide.md` for
common FP sources by technique category and documentation standards.

Format:

```
FP Profile: DET-YYYY-NNN
Known FP Sources:
  - [Source]: [Description of benign activity that matches trigger]
    Distinguishing signals: [What differentiates a TP from this FP]
    Recommended exclusion: [Watchlist / lookup / field condition]

FP Likelihood:  Low / Medium / High
Tuning Priority: [Which exclusions to apply first in a noisy environment]
```

### Stage 5 — Tuning Guidance

Separate from FP documentation. Tuning guidance covers:

- Threshold recommendations (count, ratio, time window) with rationale
- Field-level exclusion logic (process paths, usernames, hostnames, IP ranges)
- Watchlist / reference set integration points
- Environment-specific tuning notes (e.g. "in large fleets, increase dc(host) threshold")
- Recommended review cadence (how often to revisit this rule's FP rate)

### Stage 6 — Logic Notes / Detection Summary

A plain-language explanation of what the rule does and why, suitable for:
- An analyst receiving an alert from this rule
- A peer reviewing the rule logic
- Audit or compliance documentation

Format:

```
Detection Summary: DET-YYYY-NNN
What it detects:    [1–2 sentences, no jargon]
Why it fires:       [The observable behaviour and why it is suspicious]
What to do:         [First 2–3 investigative steps on alert]
What it does NOT detect: [Explicit scope boundaries — variants not covered]
Related detections: [Other rule IDs that complement this one]
```

### Stage 7 — Deployment

Produce deployment-ready output per platform. Read `references/rule-formats.md`.

Include:
- Rule file in the correct format for the target platform
- Deployment notes (dependencies, required tables, connector prerequisites)
- Recommended alert grouping / incident correlation settings
- Suppression window recommendations
- Initial tuning state (start broad or narrow, and why)

### Stage 8 — Review and Retirement

For existing rules under review:

- Re-evaluate trigger logic against current MITRE ATT&CK procedure examples
- Assess FP rate based on analyst-provided data or described noise
- Recommend: keep as-is / tune / rewrite / retire
- If retiring: document reason, effective date, and whether a replacement rule exists

---

## Input Handling

**Hunt query promotion (QRY-NNN from hunt package)**
Treat the hunt query as Stage 2 input. Do not skip Stage 1 — complete the design
block using context from the hunt package. Produce full deployment-ready rule with
all Stage 3–7 outputs. Reference the source hunt ID in the Detection ID metadata.

**MITRE technique** — Fetch live ATT&CK page if web search available. Extract
procedure examples and detection notes. Complete Stages 1–7.

**Incident debrief** — Extract the observed attacker behaviour as the trigger basis.
Design the rule to detect that behaviour class, not the specific incident IOCs.
Note in the Detection Summary that this rule was informed by an incident.

**Vendor advisory / threat report** — Extract confirmed TTPs and observable behaviours.
Discard IOCs as primary logic. Proceed from Stage 1.

**Gap analysis** — Input is a coverage gap (technique with no detection). Treat as
a MITRE technique input and build from Stage 1.

**Existing rule for review/tune** — Skip to Stage 4/5/8 as appropriate. Re-validate
Stage 1 design intent before tuning.

---

## Quality Standards

- Every rule has a Detection ID, MITRE mapping, severity, and data source list
- All rules are behaviour-based; IOCs are enrichment only
- Every rule has at least one TP and one TN test case
- FP documentation is populated before deployment recommendation is made
- Detection Summary is written for analyst consumption, not engineer consumption
- Deployment output is ready to use — no placeholders in rule logic or metadata
- Rules promoted from hunts retain a traceable reference to their source hunt ID

---

## Reference Files

| File                            | Load when...                                        |
|---------------------------------|-----------------------------------------------------|
| `references/design-patterns.md` | Stage 1 — detection logic design and pitfall avoidance |
| `references/rule-formats.md`    | Stage 2 / 7 — deployment-ready rule structure per platform |
| `references/fp-guide.md`        | Stage 4 — FP documentation and common FP sources   |
