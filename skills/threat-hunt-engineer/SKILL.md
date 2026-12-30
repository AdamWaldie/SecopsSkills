---
author: Adam Waldie
name: threat-hunt-engineer
description: >
  End-to-end threat hunting skill. Use for hunt packages, hunt briefs (docx), hunt
  tables, detection queries, and detection rules across all major SIEM platforms.
  Trigger on: "build a hunt", "hunt package", "hunt brief", "hunt table", "hunting
  hypothesis", "threat hunt", "write detections for", "hunt for X", or any input
  (CTI report, OPTIX JSON, MITRE technique, actor name) that should produce a
  structured hunting output. Always use before writing any hunt-related output.
---

# Threat Hunt Engineer

Full lifecycle threat hunt skill — from raw input to analyst-ready package. Owns
methodology, structure, and output assembly. Delegates platform query syntax to
installed skills where available.

---

## Session Initialisation

Establish before proceeding:

1. **Input type** — CTI report, OPTIX JSON, MITRE technique ID(s), actor name,
   freeform hypothesis, or thin/unknown (triggers Discovery phase).
2. **Target platforms** — Analyst chooses from: Microsoft Sentinel (KQL), Defender
   XDR (KQL), Splunk (SPL), SentinelOne (PowerQuery), CrowdStrike LogScale,
   Exabeam, Elastic (EQL/ES|QL), IBM QRadar (AQL), or "all".
3. **Output scope** — Full package, or subset (brief only, queries only, etc.).
4. **Environment context** — Known log gaps or table availability (optional).

---

## Workflow

### Phase 0 — Discovery (thin input only)

When input is just an actor name, technique ID, or vague hypothesis, research first.
Web-search current public reporting, confirmed TTPs, tooling, C2 patterns, targeted
sectors. Synthesise into a mini-CTI brief. Tell the analyst what was found and what
gaps remain before proceeding. Do not skip silently.

### Phase 1 — Hypothesis Development

One hypothesis per TTP cluster. Format:

```
Hypothesis ID:  HYP-001
Actor/Threat:   [name or "Unknown"]
Hypothesis:     If [actor] is present, we expect [behaviour] via [log source]
                because [grounding in TTP/reporting].
Confidence:     Low / Medium / High  (data availability + TTP fidelity)
Priority:       Critical / High / Medium / Low
MITRE Mapping:  [Tactic] > [Technique] > [Sub-technique] ([ID])
```

Read `references/mitre-tactics.md` for tactic/technique quick reference.

### Phase 2 — TTP and Data Source Mapping

For each hypothesis:
- Map to MITRE ATT&CK (tactic > technique > sub-technique)
- Identify required data sources and cross-reference against environment context
- Flag any source that is required but likely absent as a coverage gap

Read `references/data-source-map.md` for the canonical source-to-platform table mapping.

### Phase 3 — Query and Detection Development

Write behaviour-based queries (not IOC-matching unless explicitly requested).
Produce for all platforms selected in session init.

**Platform deferral:**

| Platform                    | Defer to skill           | If absent — write inline |
|-----------------------------|--------------------------|--------------------------|
| Sentinel / Defender XDR     | `kql-engineer`           | KQL inline               |
| SentinelOne                 | `powerquery`             | S1QLv2 inline            |
| Network layer (any platform)| `nsm-detection-engineer` | Inline                   |
| Splunk SPL                  | No skill                 | Inline                   |
| CrowdStrike LogScale        | No skill                 | Inline                   |
| Exabeam                     | No skill                 | Inline                   |
| Elastic EQL / ES\|QL        | No skill                 | Inline                   |
| IBM QRadar AQL              | No skill                 | Inline                   |

Check `available_skills` at session start. If a new platform skill has been installed
since this file was written, defer to it and note the update.

Read `references/siem-syntax.md` for inline syntax standards and operator references.

For detection rules (not just hunt queries), include full rule metadata per platform.
See `references/siem-syntax.md` — each platform section includes rule metadata format.

### Phase 4 — Package Assembly

Assemble outputs per the formats below. Use the `docx` skill for the hunt brief.
Read `references/brief-template.md` for exact section structure and formatting.

---

## Input Handling

**CTI Report** — Extract actor, TTPs, tooling, infrastructure patterns, targeted
sectors. Discard raw IOC lists unless behaviour context is attached. → Phase 1.

**OPTIX JSON** — Parse by `type` field (STIX/TAXII-adjacent schema):
- `attack-pattern` → TTPs (use `name`, `external_references` for MITRE IDs)
- `malware` / `tool` → query logic (process names, artefacts, behaviours)
- `indicator` → enrichment notes only, not core query logic
- `campaign` → temporal and targeting context for the brief
- `threat-actor` → Actor section of the brief
Schema is WIP — re-parse based on fields present. Clarify ambiguous fields before
proceeding.

**MITRE Technique ID** — Fetch live ATT&CK page if web search available. Extract
tactic, description, procedure examples, data sources, detection notes. → Phase 1.

**Freeform hypothesis** — Validate it is falsifiable and behaviour-grounded. Rewrite
with analyst confirmation if not.

---

## Output Formats

### 1. Hunt Brief (.docx)

Use `docx` skill. Read `references/brief-template.md` for full section spec.

Sections: Cover | Executive Summary | Threat Background | Hypotheses |
MITRE ATT&CK Mapping | Data Source Requirements | Hunt Scope and Timeline |
Analyst Guidance | Hunt Table | Query Reference | Findings (blank) |
Recommendations (blank) | References

### 2. Hunt Table

| Hypothesis ID | Tactic | Technique | Sub-technique | MITRE ID | Data Source |
Platform | Query Ref | Expected Findings | Actual Findings | Status | Analyst Notes |

Pre-populate through Query Ref and Expected Findings. Leave the rest blank.

### 3. Hunt Queries

Structured block per platform per TTP:

```
[TTP: T1234.001 — Technique Name]
Platform: Microsoft Sentinel (KQL)
Hypothesis: HYP-001
Purpose: Detect X via Y log source

<query>

Tuning notes: ...
False positive guidance: ...
```

### 4. Detection Rules

Full rule metadata appropriate to the target platform. Formats covered in
`references/siem-syntax.md` under each platform section:
Sentinel (ARM/YAML), Defender XDR (JSON), Splunk (correlation search),
SentinelOne (STAR), CrowdStrike (Fusion/NG-SIEM), Exabeam (YAML),
Elastic (NDJSON), QRadar (custom rule export).

---

## Quality Standards

- All hypotheses falsifiable and behaviour-grounded
- Every TTP has a MITRE ID (technique level minimum)
- Queries are behaviour-first; no hard-coded IOCs in rule logic
- Detection rules include severity, MITRE mapping, and FP notes
- Coverage gaps explicitly flagged — never silently omitted
- Hunt brief reads as a standalone operational document
- Findings and Recommendations sections left blank with visible placeholder text

---

## Reference Files

| File                              | Load when...                                      |
|-----------------------------------|---------------------------------------------------|
| `references/data-source-map.md`   | Phase 2 — mapping TTPs to log sources/tables      |
| `references/siem-syntax.md`       | Phase 3 — writing inline queries or detection rules |
| `references/brief-template.md`    | Phase 4 — building the hunt brief docx            |
| `references/mitre-tactics.md`     | Phase 1/2 — hypothesis construction and TTP lookup |
