---
author: Adam Waldie
name: windows-ad
description: Use for authorized Active Directory and Windows identity attacks including Kerberos, AD CS, BloodHound paths, NTLM relay, and domain privilege escalation research.
---
# Windows / Active Directory Security

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `../field-journal/precedent-pentest.md`
2. `NOW`: **Domain/AD testing must have explicit authorization scope** (including DC status, permission to poison/relay)
3. `NOW`: Init case; clearly define `network_profile` and prohibited actions
4. `NEXT`: Review `tool-index` (e.g., impacket/certipy/bloodhound often require manual setup)
5. `ACT`: Begin with identity enumeration and BloodHound graphing; do not start with destructive exploitation

## Applicable Scenarios

- Domain penetration, Kerberoasting, AS-REP, Delegation
- AD CS (ESC1–ESC8 etc.) certificate attacks
- BloodHound / SharpHound attack paths
- NTLM Relay / Coercer forced authentication
- Local privilege escalation to domain path (e.g., Potato as a pivot)

## Relationship with `attack-chain`

- **Multi-stage from external network to DC** → PRIMARY may still be `attack-chain/`; this skill is **AD specialist**
- **Already inside domain focusing on identity** → PRIMARY = this skill

## Workflow

### 1. Enumeration

```bash
# Example Impacket / Built-in (requires credentials and authorization)
nxc smb <range> -u user -p pass
bloodhound-python -d domain.local -u user -p pass -c All -ns <DC>
```

### 2. Common Paths (Graph first, then exploit)

```text
□ Kerberoast / AS-REP → Offline cracking
□ ACL abuse (GenericAll/WriteDacl)
□ Delegation (Unconstrained/Constrained/Resource-based)
□ AD CS template errors → Certipy
□ Relay: LLMNR/NBT-NS + ntlmrelayx (verify authorization)
```

### 3. Credentials and Lateral Movement

```text
□ secretsdump / lsassy / mimikatz (strict authorization and cleanup required)
□ PtH / PtT / Golden tickets only within authorized red team scope
□ Document evidence at each step; require high-risk user confirmation
```

## Toolchain

| Tool | Purpose |
|------|---------|
| BloodHound / SharpHound | Path graphing |
| Certipy | AD CS |
| Impacket / NetExec | Lateral movement and enumeration |
| Rubeus / Mimikatz | Tickets and credentials (authorization required) |
| Coercer / Responder | Forced authentication / Poisoning |

## References

- `references/ad-attack-paths.md`
- `../pentest-tools/references/network-attack-defense.md`
- `../attack-chain/`
- seeds: `field-journal/seed-005_ad-certipy-esc1.md`, `seed-007_ntlm-relay-coercer.md`, `seed-013_kerberoasting-spn.md`

## Routing Context

**Upstream**: MASTER R24  
**Downstream**: Report to `docs-generator`; requires EDR research `edr-bypass-re`  
**MUST NOT**: No authorization DCSync / Golden tickets against production

## Task Completion Self-Check

- [ ] Did enumeration/graphing precede exploitation?
- [ ] Are reproducible commands documented and sanitized?
- [ ] Are scope prohibitions respected?
- [ ] Is the checklist completed?
