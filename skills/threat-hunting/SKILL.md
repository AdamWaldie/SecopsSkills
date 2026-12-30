---
author: Adam Waldie
name: threat-hunting
description: Use for blue-team threat hunting, detection engineering with Sigma/YARA, SIEM query design, and incident detection validation.
---
# Threat Hunting & Detection Engineering

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Confirm Blue Team/Hunting authorization and data source scope (SIEM, EDR exports).
2. `NOW`: Define a hypothesis before querying to avoid mindlessly pinging alerts.
3. `NEXT`: Tooling and data ingestion methods.
4. `ACT`: Hypothesis → Query → Validate → Ruleize

## Applicable Scenarios

- Threat hunting (hypothesis-driven)
- Sigma / YARA detection engineering
- Alert tuning and false positive analysis
- Integration with `malware-analysis/`: Sample-side IOC → Implement detection via this skill
- Integration with `digital-forensics/`: Case artifacts → Lateral hunting

## Workflow

### 1. Build Hypothesis

```text
Example: Attacker uses living-off-the-land for lateral movement
→ Data sources: Sysmon 1/3/10, Windows Security 4624/4648
→ Success criteria: Detect anomalous parent processes or rare account log sources
```

### 2. Query and Stack

```text
□ Baseline: Normal admin activity times and hosts
□ Anomaly: New services, obfuscated PowerShell, unusual outbound connections
□ Correlation: Same account multi-host login within short timeframe
```

### 3. Ruleize

```yaml
# Sigma skeleton see malware-analysis; this skill emphasizes:
# - False positive surface
# - Data source field mapping
# - Response playbook links
```

### 4. Validate

```text
□ Atomic testing (Atomic Red Team) only in authorized labs
□ Replay historical logs to verify recall
```

## Toolchain

| Tool | Purpose |
|------|---------|
| Sigma CLI / sigmac | Rule conversion |
| YARA | File/memory scanning |
| SIEM (ELK/Splunk, etc.) | Querying |
| osquery | Endpoint hunting |
| Atomic Red Team | Detection validation (lab) |

## References

- `references/hunting-loop.md`
- `../malware-analysis/references/yara-sigma-rules.md`
- `../digital-forensics/`

## Routing Context

**Upstream**: MASTER R27  
**Downstream**: Confirm intrusion → forensics; Malicious sample → malware-analysis  
**MUST NOT**: Run attack simulations in unauthorized production environments

## Task Completion Self-Check

- [ ] Is there a clear hypothesis and conclusion?
- [ ] Does the rule document false positives and data sources?
- [ ] Checklist completed?
