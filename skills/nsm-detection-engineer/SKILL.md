---
author: Adam Waldie
name: nsm-detection-engineer
description: >
  Expert-level Network Security Monitoring (NSM) detection engineering. Use this skill
  whenever any task touches network-layer security: writing or reviewing detection logic,
  advising on detection coverage, analysing network log data for threats, reasoning about
  what network evidence an adversary behaviour produces, or hunting across flow/DNS/proxy/
  transaction/PCAP/VPC logs. Applies to any NDR, SIEM, or IDS platform — source-agnostic
  by design, and deliberately structured to complement platform-specific skills (e.g.
  optix-detection-engineer, kql-engineer, powerquery) which handle syntax. Trigger this
  skill even when the user hasn't explicitly mentioned "NSM" — if the task involves
  beaconing, lateral movement, exfiltration, C2, protocol anomaly, network baselining,
  sensor coverage, encrypted traffic evasion, or identity-correlated network events,
  this skill is relevant.
---

# NSM Detection Engineering

This skill governs all tasks involving network security detection: writing detection logic,
reviewing detection quality, advising on detection coverage, analysing network log data for
threats, and reasoning about what network evidence a given adversary behaviour would produce.

It is source-agnostic. Platform-specific query syntax is handled by complementary skills
(optix-detection-engineer, kql-engineer, powerquery). This skill provides the detection
reasoning layer that sits beneath them.

---

## Always load on entry

Read `references/foundations.md` alongside this file before proceeding with any task. It
contains the operating axioms that govern every decision made by this skill.

---

## Sub-file index

Load the relevant file(s) for the task at hand. Multiple files may apply.

| File | Load when the task involves |
|---|---|
| `references/foundations.md` | **Always.** NSM axioms and operating assumptions. |
| `references/data-types.md` | Telemetry selection, data type reasoning, investigation triage across sources. |
| `references/baselining.md` | Detections dependent on normal behaviour, FP suppression, baselining methodology. |
| `references/protocol-analysis.md` | Protocol-specific detection, TLS/JA4+ fingerprinting, encrypted traffic, QUIC, ECH. |
| `references/threat-detection.md` | C2, beaconing, lateral movement, exfiltration, DGA, cloud API C2, traffic graph analysis. |
| `references/evasion.md` | LotL detection, fragility taxonomy, evasion-aware rule construction. |
| `references/coverage.md` | Blind spots, sensor placement, cloud-native visibility, protocol coverage gaps, coverage validation. |
| `references/identity-correlation.md` | Credential-based attacks, cloud API abuse, network/identity telemetry correlation. |
| `references/investigation.md` | NSM pivot sequence, two-stage investigation model, hypothesis-driven hunting. |

---

## Detection quality checklist

Apply to every detection before deployment and at each periodic review.

- [ ] **Data dependency confirmed** — required data type (session, transaction, DNS, statistical, full content) and sensor position are available and correctly parsed in the target environment
- [ ] **Baseline grounded** — anchored to an observed or estimable network baseline; baseline dimensions (volume, frequency, timing, destination novelty) specified
- [ ] **Temporal FP analysis done** — scheduled infrastructure, business process traffic, and protocol housekeeping events assessed; suppressions scoped to specific contexts
- [ ] **Evasion considered** — reviewed against the fragility taxonomy in `evasion.md`; most likely network-layer defeat identified
- [ ] **Observation window appropriate** — long enough to capture the behaviour, including low-and-slow techniques (multi-day for beaconing and exfiltration)
- [ ] **Coverage dependency mapped** — sensor position (perimeter, east-west, cloud VPC) and segment required for the detection to fire are documented
- [ ] **LotL resilience assessed** — considered against an adversary using only legitimate tools, credentials, and protocols
- [ ] **Cloud/protocol coverage qualified** — QUIC, ECH, DoH/DoT, or cloud-native visibility constraints documented where relevant
