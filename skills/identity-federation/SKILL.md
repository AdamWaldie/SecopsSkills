---
author: Adam Waldie
name: identity-federation
description: Use for authorized assessment of federated identity systems including SAML, OIDC, OAuth2 flows, SSO misconfiguration, and token confusion issues.
---
# Identity Federation (SAML / OIDC / OAuth)

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read the precedent pentest; add SSO test accounts and IdP/SP scope to the scope.
2. `NOW`: Disable brute-force attempts against real user accounts.
3. `NEXT`: Capture packets and gather documentation (metadata URLs).
4. `ACT`: Map protocol flows → identify common mismatches → verify.

## Applicable Scenarios

- SAML Response signature/assertion tampering (classic vulnerability pattern)
- OIDC implicit flow or authorization code flow missing PKCE
- `redirect_uri` / `state` / `nonce` issues
- IdP and SP metadata confusion, multi-tenant issuer mixing
- Complementary to `api-security` JWT attacks (this skill focuses on federation and SSO flows)

## Workflow

```text
□ Clarify: User → SP → IdP → Token → SP
□ Collect: /.well-known/openid-configuration, SAML metadata
□ Check: exact `redirect_uri` matching, `state` binding, PKCE
□ Check: SAML signature coverage, algorithm downgrade
□ Session fixation and logout bypass
```

## Toolchain

| Tool | Purpose |
|------|---------|
| Burp + SAML Raider, etc. | Assertion editing (authorization) |
| jwt_tool | JWT segments |
| Browser DevTools | Redirect chain tracing |
| IdP management logs | Audit |

## References

- `references/sso-flow-checklist.md`
- `../api-security/`, `../windows-ad/` (Enterprise IdP)

## Routing Context

**Upstream**: MASTER R37  
**Downstream**: Pure API JWT → api-security; Cloud IdP → cloud-k8s

## Task Completion Self-Check

- [ ] Is the complete SSO flow mapped?
- [ ] Does each Finding have reproduction and impact analysis?
- [ ] Checklist completed?
