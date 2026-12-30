---
author: Adam Waldie
name: database-security
description: Use for authorized database security assessment covering PostgreSQL/MySQL/MSSQL/Mongo/Redis exposure, authz, UDF/command paths, and misconfiguration review.
---
# Database Security Assessment

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `precedent-pentest`; **Prohibitive destructive statements in production databases** unless explicitly permitted.
2. `NOW`: Clearly define scope, including instance details, account permissions, and whether write/delete operations are allowed.
3. `NEXT`: Client tool paths.
4. `ACT`: Verify exposure surface → Authentication → Authorization → Configuration → Exploitation chain (Security).

## Applicable Scenarios

- Unauthorized access/weak passwords/misconfigured bindings (e.g., 0.0.0.0)
- Excessive privileges/dangerous features (e.g., `xp_cmdshell`, `COPY PROGRAM`, UDFs)
- Lateral movement: From application accounts to DBA
- NoSQL injection and Redis file writes (in authorized environments)

## Workflow

```text
□ Network exposure and TLS
□ Account roles and grantee
□ Sensitive table access control
□ Dangerous configurations: file_priv, xp_cmdshell, load_file
□ Audit log status
□ Backup and snapshot permissions
```

## Toolchain

| Tool | Purpose |
|------|---------|
| Official CLI | Connection and enumeration |
| sqlmap | Injection verification (authorized) |
| nuclei | Known exposure templates |
| Cloud RDS Console Audit | Configuration review |

## References

- `references/db-misconfig-checklist.md`
- `../pentest-tools/` `../cloud-k8s/`

## Routing Context

**Upstream**: MASTER R35  
**Downstream**: Obtain OS commands → attack-chain; Cloud-hosted → cloud-k8s

## Task Completion Self-Check

- [ ] Did we avoid unauthorized write/delete operations?
- [ ] Did we distinguish between configuration issues and exploitable chains?
- [ ] Checklist completed?
