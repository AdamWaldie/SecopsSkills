---
author: Adam Waldie
name: email-security
description: Use for authorized email security review including phishing analysis, header authentication (SPF/DKIM/DMARC), BEC patterns, and mailbox token abuse research.
---
# Email Security & Phishing Analysis

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Confirm authorization (analyze sample emails / review tenant configuration).
2. `NOW`: Do not deliver malicious samples to real users a second time.
3. `ACT`: Header authentication → Content/URL analysis → Sandbox attachment inspection → Tenant control plane recommendations.

## Applicable Scenarios

- Phishing email deconstruction and IOC identification.
- SPF/DKIM/DMARC configuration assessment.
- Business Email Compromise (BEC) fraud patterns.
- OAuth application phishing / email token abuse (joint LLM/cloud identity).
- Security awareness exercise design (authorization).

## Workflow

```text
□ Complete raw headers: Received chain, From/Return-Path consistency
□ SPF/DKIM/DMARC alignment results
□ URL sandbox and attachment static analysis (joint with malware-analysis)
□ Impersonated branding and reply address discrepancies
□ Tenant: Anti-phishing policies, external marking, MFA, OAuth app consent
```

## Toolchain

| Tool | Purpose |
|------|---------|
| Email client "View Source" | Headers |
| dig/nslookup | SPF/DMARC records |
| urlscan / Sandbox | Links and attachments |
| Tenant Management Center | Policies |

## References

- `references/email-auth-checklist.md`
- `../malware-analysis/` `../attack-chain/` (phishing phase) `../windows-ad/` (tokens)

## Routing Context

**Upstream**: MASTER R36  
**MUST NOT**: Unauthorized bulk phishing tests against third-party domains.

## Task Completion Self-Check

- [ ] Is the header authentication conclusion complete?
- [ ] Are IOCs detectable (joint with threat-hunting)?
- [ ] Checklist completed?
