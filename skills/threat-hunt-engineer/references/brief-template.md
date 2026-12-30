# Hunt Brief Template

Use this reference when producing a hunt brief `.docx` via the `docx` skill. It defines
the section structure, purpose of each section, formatting expectations, and placeholder
guidance for analyst-completed fields.

---

## Document Properties

- **File name**: `HuntBrief_<ActorOrTTP>_<YYYYMMDD>_v<N>.docx`
- **Classification**: Default to `TLP:AMBER` unless otherwise specified
- **Version**: Start at v1.0; increment minor on revision, major on significant scope change

---

## Cover Page

Fields:
- Hunt Name (descriptive — e.g. "Void Blizzard — LSASS Credential Access Hunt")
- Hunt ID (format: HNT-YYYY-NNN)
- Date Issued
- Author / Analyst
- Reviewed By (blank if not yet reviewed)
- Classification / TLP marking
- Version

---

## 1. Executive Summary

**Purpose**: 2–3 paragraphs. Intended for a manager or client who will not read the full
document. Must answer: what is being hunted, why now, and what the expected risk is if
the hypothesis is confirmed.

Populate fully during package creation. Not a findings section — this summarises the
rationale and scope of the hunt, not outcomes.

---

## 2. Threat Background

**Purpose**: Context on the actor, campaign, or technique that motivated this hunt.

Sub-sections:
- **Threat Actor / Campaign** — Name, aliases, suspected origin, targeting profile
- **Relevance** — Why this is relevant to the target environment or sector
- **Recent Activity** — Most recent confirmed reporting or observed campaigns
- **Known Tooling** — Malware families, frameworks, LOLBins observed in use
- **Infrastructure Patterns** — C2 characteristics, staging domains, cert patterns if known

Populate from CTI input (report, OPTIX JSON, or discovery phase research).

---

## 3. Hypotheses

**Purpose**: One hypothesis per TTP cluster. Each must be falsifiable.

Format per hypothesis:

```
Hypothesis ID:  HYP-001
Actor/Threat:   [Name or "Unknown Threat Actor"]
Hypothesis:     If [actor/malware] is present in the environment, we expect to observe
                [specific behaviour] via [log source / platform], because [grounding in
                TTP, reporting, or technique mechanics].
Confidence:     Low / Medium / High
Priority:       Critical / High / Medium / Low
MITRE Mapping:  [Tactic] > [Technique] > [Sub-technique] ([ID])
```

Confidence reflects confidence in data availability and TTP fidelity, not likelihood of
finding something. Priority reflects risk to the organisation if confirmed true.

---

## 4. MITRE ATT&CK Mapping

**Purpose**: Structured table of all techniques covered by this hunt.

Table columns:
| Tactic | Technique | Sub-technique | ID | Notes |

Populate from hypotheses. Include all techniques, even those flagged as data-gap.

---

## 5. Data Source Requirements

**Purpose**: What telemetry is needed, what platforms provide it, and where gaps exist.

Table columns:
| Log Source | Data Type | Required For (Hypothesis ID) | Platform / Table | Available | Gap Notes |

"Available" is a Yes / No / Unknown field. Flag unknowns — the analyst must confirm.
Gap Notes explain what the gap means for the hunt (e.g. "Without DNS logs, HYP-003
cannot be executed; recommend fallback to proxy logs if available").

---

## 6. Hunt Scope and Timeline

**Purpose**: Define the boundaries of this hunt.

Fields:
- Environment / tenant(s) in scope
- Time window (e.g. last 90 days, or a specific incident date range)
- Platforms to be queried
- Out of scope (explicitly state anything excluded)
- Estimated effort (analyst hours — optional)
- Scheduled execution date (blank if not yet planned)

---

## 7. Analyst Guidance

**Purpose**: Operational notes for the analyst executing the hunt. Not findings — this
is pre-populated guidance on what to look for and how to interpret results.

Sub-sections:
- **True Positive Indicators** — What a confirmed hit looks like (per hypothesis)
- **Common False Positives** — Known-benign activity that will produce matches; how to
  distinguish
- **Escalation Criteria** — What findings trigger IR escalation vs. continued
  investigation vs. tuning and closure
- **Related Hunts** — Reference to prior hunts, linked hypotheses, or follow-on work

---

## 8. Hunt Table

**Purpose**: Structured table of all TTPs, queries, and expected findings.

Insert the full hunt table here (can be a landscape-oriented table or appended as a
separate document/tab). See hunt table column definition in the main SKILL.md.

---

## 9. Query Reference

**Purpose**: Full query text per platform per TTP. Structured as named blocks.

Format:

```
Query ID: QRY-001
Hypothesis: HYP-001
Technique: T1059.001
Platform: Microsoft Sentinel (KQL)
Log Source: SecurityEvent / Sysmon
Purpose: Detect encoded PowerShell execution with low host prevalence

<query block>

Tuning Notes: Adjust host_count threshold based on fleet size. Exclude known
management hosts listed in watchlist 'IT_Admin_Hosts'.
False Positive Guidance: SCCM and Intune management tasks may trigger; validate
ParentImage and CommandLine before escalating.
```

Repeat per platform per TTP.

---

## 10. Findings

**Purpose**: Analyst-completed during and after the hunt.

Table columns:
| Finding ID | Hypothesis | Query ID | Host | User | Timestamp | Description | Assessment | Escalated? | Notes |

**Leave blank.** Do not pre-populate. Analysts fill this in during execution.

---

## 11. Recommendations

**Purpose**: Post-hunt output — what to do based on findings.

Sub-sections:
- **Detection Gaps Identified** — Data sources missing, coverage holes
- **Rule Recommendations** — Which hunt queries should be promoted to persistent
  detection rules
- **IR Actions** — Any findings that require IR follow-up
- **Hardening Recommendations** — Mitigations relevant to TTPs hunted

**Leave blank.** Analysts complete post-hunt.

---

## 12. References

**Purpose**: All sources used to build this hunt package.

Format: Plain hyperlinks, one per line. No embedded citation formatting.

Include:
- MITRE ATT&CK technique URLs
- CTI reports / vendor advisories used
- Government / CERT advisories
- OPTIX source reference (if applicable)
- Any tooling documentation referenced

---

## Formatting Notes

- Use Heading 1 for section titles, Heading 2 for sub-sections
- Tables use the standard document table style — no custom shading
- All query blocks use a monospace code style (Courier New or similar)
- Classification marking appears in header and footer on every page
- Page numbers in footer, right-aligned
- Document version and date in footer, left-aligned
- No horizontal rules between sections — use heading styles for visual separation
- Findings and Recommendations sections must include a visible "ANALYST TO COMPLETE"
  watermark text or placeholder row so blank sections are clearly intentional
