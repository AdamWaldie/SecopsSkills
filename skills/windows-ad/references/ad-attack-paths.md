# AD Attack Path Cheat Sheet

| Path | Prerequisites | Tool Clues |
|------|---------------|------------|
| Kerberoast | SPN accounts | GetUserSPNs / Rubeus |
| AS-REP Roast | No pre-auth required | GetNPUsers |
| ESC1 | Registrable templates + forgeable SANs | Certipy |
| ESC8 | HTTP enrollment + relay | ntlmrelayx |
| ACL → DA | GenericAll on user/group | BloodHound |
| NTLM Relay | Signing not enforced | Responder + relay |

Always: Authorize → Enumerate → Path Score → Minimal Validation → Cleanup.
