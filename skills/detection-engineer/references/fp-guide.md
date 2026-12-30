# False Positive Guide

Reference for Stage 4 (FP Documentation). Covers documentation standards and a
catalogue of common FP sources by technique category to inform FP profiles.

---

## FP Profile Template

```
FP Profile:      DET-YYYY-NNN — [Rule Name]
Rule Severity:   [as deployed]
FP Likelihood:   Low / Medium / High
Tuning Priority: [Which exclusions to implement first]

Known FP Sources:
  [FP-001]
  Source:                 [Process, service, tool, or user class generating the FP]
  Scenario:               [Specific activity that matches the rule trigger]
  Distinguishing signals: [Fields or combinations that differentiate this from a TP]
  Recommended exclusion:  [Exact field condition, watchlist reference, or lookup]
  Exclusion risk:         [What a TP might hide behind this exclusion]

  [FP-002]
  ...

Residual noise estimate: [After applying recommended exclusions, expected FP rate]
Review trigger:          [Conditions that should prompt re-evaluation of this profile]
```

---

## Common FP Sources by Technique Category

### PowerShell Execution (T1059.001)

| FP Source                     | Scenario                                          | Distinguishing Signal                        |
|-------------------------------|---------------------------------------------------|----------------------------------------------|
| SCCM / Intune management      | Encoded PS for device management tasks            | Parent: CcmExec.exe, NativeHostProcess.exe   |
| Monitoring agents             | SolarWinds, Datadog, Dynatrace PS runners         | Known process paths under Program Files      |
| Security tooling              | EDR, AV, vulnerability scanners using PS          | Signed binary, known vendor path             |
| Developer tooling             | VS Code, PowerShell ISE, build pipelines          | Interactive user session, known dev hosts    |
| Group Policy / logon scripts  | Encoded PS in startup/logon scripts               | Parent: gpscript.exe, userinit.exe           |
| Azure Arc / hybrid management | Azure management plane executing PS remotely      | Parent: AzureArcSetup.exe or himds.exe       |

### Scheduled Task Creation (T1053.005)

| FP Source                     | Scenario                                          | Distinguishing Signal                        |
|-------------------------------|---------------------------------------------------|----------------------------------------------|
| Software installers           | Legitimate software creating maintenance tasks    | Task path under \Microsoft\ or vendor folder |
| AV / EDR products             | Scheduled scans or update tasks                   | Signed binary, known install path            |
| Windows Update                | Update orchestration tasks                        | Task author: SYSTEM, path: \Microsoft\Windows\ |
| Admin automation              | IT-created scheduled tasks for maintenance        | Task author in admin accounts watchlist      |
| Backup software               | Scheduled backup jobs                             | Known backup agent process                   |

### Service Installation (T1543.003)

| FP Source                     | Scenario                                          | Distinguishing Signal                        |
|-------------------------------|---------------------------------------------------|----------------------------------------------|
| Software deployment           | MSI installers creating service entries           | Installer parent (msiexec.exe), signed binary |
| IT tooling                    | RMM agents, monitoring tools                      | Known service name prefix, signed path       |
| Windows updates               | Component services installed during patching      | System account, timestamp aligns with patching window |

### LSASS Access (T1003.001)

| FP Source                     | Scenario                                          | Distinguishing Signal                        |
|-------------------------------|---------------------------------------------------|----------------------------------------------|
| EDR / AV products             | Routine process access for memory scanning        | Signed binary, vendor path, known access mask |
| Windows Defender              | Real-time protection accessing LSASS              | Path: C:\ProgramData\Microsoft\Windows Defender\ |
| Crash dump tools              | WER (Windows Error Reporting) memory dumps        | Parent: WerFault.exe, WerMgr.exe             |
| Sysmon itself                 | Sysmon monitors LSASS on some configs             | Source: Sysmon service process               |
| Password manager / SSO agents | Credential integration accessing LSASS            | Known signed vendor binary, specific access mask |

Exclusion risk for LSASS: high. Any exclusion by process name is bypassable by renaming.
Prefer exclusions by signed certificate subject + path combination where platform supports it.

### Kerberoasting (T1558.003 — Event 4769 RC4)

| FP Source                     | Scenario                                          | Distinguishing Signal                        |
|-------------------------------|---------------------------------------------------|----------------------------------------------|
| Legacy applications           | Old apps using RC4 by configuration               | Consistent service name, consistent requesting user, historical pattern |
| Non-domain-joined systems     | Fallback to RC4 in mixed environments             | Source IP pattern, consistent account        |
| Load balancers / appliances   | Hardware/software requesting Kerberos tickets     | Known source IP, service account             |
| Monitoring tools              | Tools checking service health via Kerberos        | Scheduled pattern, known tool account        |

### LOLBin Execution (T1218 variants)

| FP Source                     | Scenario                                          | Distinguishing Signal                        |
|-------------------------------|---------------------------------------------------|----------------------------------------------|
| certutil                      | IT using certutil for cert operations             | Known args: -decode for certs, not payloads  |
| bitsadmin                     | WSUS / SCCM downloads                            | Destination: Microsoft CDN, SCCM URLs        |
| regsvr32                      | Legitimate COM/DLL registration                   | System32 path, signed DLL, admin context     |
| mshta                         | HTA-based admin tooling                           | Known path, admin user                       |
| rundll32                      | System and installer use                          | System32 target, specific known export       |

### Network / C2 Patterns

| FP Source                     | Scenario                                          | Distinguishing Signal                        |
|-------------------------------|---------------------------------------------------|----------------------------------------------|
| Monitoring agents             | Beaconing-like regular check-ins                  | Known destination IP/domain, consistent interval |
| Cloud backup clients          | Regular large outbound to cloud storage           | Known CDN endpoints, backup process name     |
| Software update checks        | Regular outbound from software agents             | Known vendor domains, small consistent payload |
| Remote access tooling         | Legitimate RMM tools (AnyDesk, TeamViewer)        | Signed binary, known domain suffix           |
| Browser telemetry             | Edge, Chrome sending telemetry                    | Browser process, known Microsoft/Google endpoints |

### Lateral Movement — Pass the Hash / Ticket (T1550)

| FP Source                     | Scenario                                          | Distinguishing Signal                        |
|-------------------------------|---------------------------------------------------|----------------------------------------------|
| Service accounts              | Services authenticating via NTLM type 3           | Consistent source/destination, service account name pattern |
| Admin remote access           | Admins using PSExec, RDP, net use legitimately    | Admin accounts watchlist, known source hosts |
| Monitoring / backup           | Agentless monitoring accessing shares             | Known monitoring account, consistent targets |

---

## Tuning Priority Framework

When FP rate is high and multiple exclusions are possible, apply in this order:

1. **Signed binary + known path** — Lowest exclusion risk. A specific signed binary at
   a known path is hard to spoof without privilege. Apply first.
2. **Process + parent combination** — More specific than process name alone. Covers
   tooling that legitimately spawns the flagged process.
3. **Account class exclusion** — Exclude known service accounts or admin accounts via
   watchlist. Maintain the watchlist actively.
4. **Command line pattern exclusion** — Exclude specific known-benign argument patterns.
   Narrowly scoped — exclude the specific pattern, not a broad wildcard.
5. **Source host exclusion** — Exclude known admin or management hosts. Risk: attack
   from a compromised admin host bypasses the exclusion.
6. **Threshold increase** — Last resort for high-volume FP from distributed tooling.
   Document the rationale and set a review date.

Never apply exclusions by process name alone. Always combine with at least one additional
context field (path, parent, account, or signature status).

---

## FP Rate Targets by Severity

| Severity      | Acceptable FP Rate (steady state)         |
|---------------|-------------------------------------------|
| Critical      | < 1% — near-zero; if higher, tune before deploying |
| High          | < 5% — investigate every alert; FP must be low     |
| Medium        | < 20% — triaged by analyst; FP acceptable          |
| Low           | No hard target — used for correlation context      |
| Informational | Not actionable; FP concept does not apply          |

These are targets for steady state after initial tuning. At deployment, a new rule at
High severity may have higher initial FP rate — schedule a 30-day tuning review and
document expected starting noise level in the FP profile.
