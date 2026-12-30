# Penetration/Attack Chain Lifecycle Checklist

> Cross-reference with community pentest skill packages (e.g., Orizon claude-code-pentest six-stage model) and integrate this package's `attack-chain` + `ops`.  
> Source inspiration: Public Claude pentest lifecycle skills (retrieved 2026-07); **Commands and authorizations are subject to this package's scope**.  
> Date: 2026-07-17

## Pre-use Requirements

- [ ] `case-init` completed, `auth.status=granted`
- [ ] `network_profile` ≠ misused unrestricted access on production systems
- [ ] `lead` has assigned specialist_roles (`ops/role-map.md`)

## Phase Gates

| Phase | Role | Package Skill | Completion Criteria |
|-------|------|---------------|---------------------|
| 0 Scope | lead | ops/scope-contract | ready_for_act |
| 1 Recon | cie | pentest-tools | Assets list + timeline |
| 2 Enum/Vuln | cpe | pentest-tools / api-security | Candidate F-* drafts |
| 3 Validate | cpe | pentest-tools | E-* + validated Finding |
| 4 Post-ex (if authorized) | cpe/lead | attack-chain latter half | Within out_of_scope limits |
| 5 RE Assistance | cre | ida/apk/js/… | Only when client/binary needed |
| 6 Report | doc | docs-generator | Evidence→Finding→Path |
| 7 Journal | lead | field-journal | De-identified |

## Differences from "Fully Automated Domain Penetration" Skills (Features)

| Common in External Automation Packages | reverse-skill |
|----------------------------------------|---------------|
| Default aggressive domain scanning | Must use scoped asset list |
| Weak evidence directly written to report | Enforced E/F/P chain |
| Single session, no role handoff | Role-map handoff |
| No tool indexing | tool-index + bootstrap |

## Minimum One Timeline Entry Per Phase

Format reference: `ops/timeline-workitem.md`.
