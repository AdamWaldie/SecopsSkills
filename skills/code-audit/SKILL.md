---
author: Adam Waldie
name: code-audit
description: Use for authorized source-code security review and SAST workflows including Semgrep, CodeQL patterns, dangerous API hunting, and fix verification.
---
# Source Code Security Audit

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `../field-journal/precedent-pentest.md` or obtain code audit authorization.
2. `NOW`: Confirm **source code/repository access** is available (if no source/binary access → switch to RE skill).
3. `NOW`: Explicitly define the language stack and scope (directory/service/PR diff).
4. `NEXT`: Use tool-index; semgrep, etc.
5. `ACT`: Threat modeling sketch → automated scanning → manual verification.

## Applicable Scenarios

- White-box auditing, PR/differential security reviews.
- SAST tools such as Semgrep / CodeQL / Bandit / gosec.
- Vulnerabilities involving dangerous APIs, injection points, missing authorization, or misused encryption.
- Distinction from `supply-chain-security/`: This skill focuses on **proprietary code logic**, while supply chain focuses on dependencies and pipelines.

## Workflow

### 1. Scope and Threat Model

```text
□ Trust boundaries: User input, files, deserialization, SSRF, authorization middleware.
□ High-value assets: Authorization, payment systems, admin interfaces, key handling.
```

### 2. Automated Scanning

```bash
semgrep --config auto .
# Or project-specific rule packs
semgrep --config p/owasp-top-ten .
```

### 3. Manual Verification (MUST)

```text
□ For each SAST hit: Is it reachable? Exploitable? False positive?
□ Authorization: IDOR, privilege escalation, missing validation, incorrect multi-tenant isolation.
□ Injection: SQL, command, template, LDAP.
□ Encryption: Hardcoded keys, ECB mode, custom cryptography.
```

### 4. Output

```text
Finding: Location + Data Flow + PoC + Remediation suggestions.
Optional ATT&CK / CWE numbering.
```

## Toolchain

| Tool | Language/Scenario |
|------|-------------------|
| Semgrep | Multi-language quick rules |
| CodeQL | Deep data flow (GitHub) |
| Bandit | Python |
| gosec / staticcheck | Go |
| SpotBugs / FindSecBugs | Java |

## References

- `references/sast-review-checklist.md`
- `../supply-chain-security/`, `../api-security/`, `../llm-security/` (Agent code)

## Routing Context

**Upstream**: MASTER R26  
**Role**: `ops/role-map.md` cae  
**Downstream**: Dependency vulnerabilities → supply-chain; Runtime verification → pentest-tools

## Task Completion Self-Check

- [ ] Was manual verification performed instead of just pasting scanner output?
- [ ] Does the report include remediation suggestions?
- [ ] Is the scope limited to authorized repositories?
- [ ] Is a checklist used?
