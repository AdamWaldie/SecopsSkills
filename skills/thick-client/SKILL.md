---
author: Adam Waldie
name: thick-client
description: Use for authorized security testing of desktop thick clients including local storage, update channels, IPC, traffic, and client-side trust boundaries.
---
# Thick Client Security Testing

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `../field-journal/precedent-pentest.md`
2. `NOW`: Confirm the target is a **thick client** (Win/macOS/Linux GUI or service companion), not pure Web
3. `NOW`: case-init; define scope for installer source and test account write access
4. `NEXT`: Tools (Burp upstream proxy, process monitoring, reverse engineering tools)
5. `ACT`: Trust boundary diagram → Local surface → Network surface → Updates/Supply chain

## Applicable Scenarios

- C/S architecture clients, Electron/Qt/.NET WinForms/WPF
- Local configuration/persistence storage, IPC, named pipes
- Client-side mandatory validation bypass research (authorization)
- Automatic update channels and code signature verification

## Workflow

### 1. Establish Boundaries

```text
□ Process tree, child processes, drivers/services
□ Listening ports and outbound domains
□ Local sensitive paths: %APPDATA%, Keychain, Registry
```

### 2. Local Attack Surface

```text
□ Plaintext configurations, hardcoded keys, debug switches
□ DLL hijacking/search order (Windows)
□ Database files (SQLite) permissions and encryption
□ IPC: Who can connect? Is there authentication?
```

### 3. Network Surface

```text
□ System proxy / application custom TLS
□ Certificate pinning → combine with mobile/js methodologies or Frida
□ API privilege escalation: hidden management interfaces in the client
```

### 4. Reverse Engineering Verification

```text
□ .NET → dotnet-reverse; Native → ida/ghidra; Electron → asar + js-reverse
```

## Toolchain

| Tool | Purpose |
|------|---------|
| Process Monitor / API Monitor | Behavior |
| Burp / mitmproxy | Traffic |
| dnSpy / IDA / Ghidra | Reverse Engineering |
| Sysinternals | Windows surface |
| asar / nexe detection | Electron |

## References

- `references/thick-client-checklist.md`
- `../dotnet-reverse/` `../ida-reverse/` `../js-reverse/` `../api-security/`

## Routing Context

**Upstream**: MASTER R32  
**Downstream**: Pure protocol `protocol-reverse`; Supply chain updates `supply-chain-security`

## Task Completion Self-Check

- [ ] Has the trust boundary been mapped?
- [ ] Are both local and network surfaces covered?
- [ ] Checklist completed?
