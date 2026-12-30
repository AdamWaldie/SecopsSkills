# Table Associations Reference

Join key graph for KQL correlation queries across Sentinel and Defender XDR. Use this file when building multi-table detection chains, pivot queries, or hunting logic that spans more than one data source.

---

## Table of Contents

1. [Core Join Keys](#core-join-keys)
2. [Association Graph by Domain](#association-graph-by-domain)
3. [High-Value Correlation Chains](#high-value-correlation-chains)
4. [Cross-Platform Join Considerations](#cross-platform-join-considerations)

---

## Core Join Keys

These are the primary fields used to correlate tables. A join is only reliable when both sides have consistent formatting — normalise case with `tolower()` or use `=~` where needed, and always consider that fields like `AccountUpn` may have inconsistent domain suffixes across tables.

| Join Key | Sentinel Tables | Defender XDR Tables | Notes |
|---|---|---|---|
| `UserPrincipalName` / `AccountUpn` | `SigninLogs`, `AuditLogs`, `BehaviorAnalytics`, `IdentityInfo` | `IdentityLogonEvents`, `IdentityQueryEvents`, `IdentityDirectoryEvents`, `AADSignInEventsBeta` | Normalise with `tolower()` before joining — inconsistent casing is common |
| `UserId` / `AccountObjectId` | `SigninLogs`, `AuditLogs`, `BehaviorAnalytics`, `IdentityInfo` | `AADSignInEventsBeta`, `IdentityLogonEvents` | Object GUIDs — reliable, case-insensitive |
| `IPAddress` | `SigninLogs`, `AuditLogs`, `CommonSecurityLog`, `DnsEvents` | `IdentityLogonEvents`, `DeviceNetworkEvents`, `AADSignInEventsBeta`, `CloudAppEvents` | Pivot key for geolocation and lateral movement chains |
| `DeviceName` / `Computer` | `SecurityEvent`, `WindowsEvent`, `Syslog` | `DeviceProcessEvents`, `DeviceNetworkEvents`, `DeviceFileEvents`, `DeviceLogonEvents`, `DeviceInfo` | Normalise with `tolower()` — FQDN vs hostname inconsistency is common |
| `DeviceId` | N/A | All `Device*` tables, `IdentityLogonEvents` | Stable device identifier — prefer over `DeviceName` for Defender joins |
| `SHA256` / `MD5` | N/A | `DeviceProcessEvents`, `DeviceFileEvents`, `DeviceImageLoadEvents` | Hash joins for file/process correlation |
| `NetworkMessageId` | N/A | `EmailEvents`, `EmailAttachmentInfo`, `EmailUrlInfo`, `EmailPostDeliveryEvents` | Primary email correlation key |
| `AccountSid` / `AccountSID` | `SecurityEvent`, `IdentityInfo` | `DeviceLogonEvents`, `IdentityLogonEvents`, `IdentityQueryEvents` | Reliable across Windows event sources |
| `CorrelationId` | `SigninLogs`, `AuditLogs`, `AADNonInteractiveUserSignInLogs` | N/A | Sentinel-side — links sign-in to downstream AAD operations |
| `ResourceId` | `AzureActivity`, `AzureDiagnostics`, `StorageBlobLogs`, `KeyVaultData` | N/A | Azure resource pivot |
| `CallerIpAddress` / `ClientIP` | `AzureActivity`, `AuditLogs`, `OfficeActivity`, `DnsEvents` | N/A | Control plane + directory pivot |

---

## Association Graph by Domain

### Identity Chain

```
SigninLogs ──(UserId)──► AuditLogs
     │
     ├──(IPAddress)──► CommonSecurityLog / DnsEvents
     │
     ├──(UserPrincipalName)──► BehaviorAnalytics
     │
     └──(UserId)──► IdentityInfo [enrichment — JobTitle, Department, GroupMembership]
```

**Defender XDR equivalent:**
```
AADSignInEventsBeta ──(AccountObjectId)──► IdentityDirectoryEvents
        │
        ├──(IPAddress)──► DeviceNetworkEvents
        │
        └──(AccountUpn)──► IdentityLogonEvents ──(DeviceId)──► DeviceInfo
```

---

### Endpoint Chain (Defender XDR)

```
DeviceProcessEvents ──(DeviceId)──► DeviceNetworkEvents
        │                                    │
        ├──(SHA256)──► DeviceFileEvents       └──(RemoteIP)──► [TI / external enrichment]
        │
        ├──(DeviceId)──► DeviceLogonEvents
        │
        ├──(DeviceId)──► DeviceRegistryEvents
        │
        └──(DeviceId)──► DeviceInfo [enrichment]
```

---

### Endpoint Chain (Sentinel)

```
SecurityEvent (4688) ──(Computer)──► SecurityEvent (4624/4625) [logon context]
        │
        ├──(Computer)──► CommonSecurityLog [network pivot]
        │
        └──(SubjectUserName)──► SigninLogs [identity pivot]
```

---

### Email → Endpoint Chain (Defender XDR)

```
EmailEvents ──(NetworkMessageId)──► EmailAttachmentInfo ──(SHA256)──► DeviceFileEvents
      │                                                                        │
      └──(NetworkMessageId)──► EmailUrlInfo                      ──(DeviceId)──► DeviceProcessEvents
```

---

### Cloud Activity Chain

```
AzureActivity ──(Caller/CallerIpAddress)──► SigninLogs
      │
      └──(ResourceId)──► AzureDiagnostics / StorageBlobLogs / KeyVaultData

CloudAppEvents ──(AccountId)──► AADSignInEventsBeta
      │
      └──(IPAddress)──► IdentityLogonEvents
```

---

### Threat Intelligence Correlation (Sentinel)

```
ThreatIntelligenceIndicator ──(NetworkIP)──► SigninLogs.IPAddress
        │                   ──(NetworkIP)──► CommonSecurityLog.SourceIP
        │                   ──(DomainName)──► DnsEvents.Name
        │                   ──(FileHashValue)──► [requires custom join to DeviceFileEvents via Sentinel→XDR connector]
        └──(Url)──► OfficeActivity / W3CIISLog
```

---

## High-Value Correlation Chains

These are commonly used multi-hop detection patterns. Reference these when the use case involves lateral movement, persistence, or multi-stage attack chains.

### Impossible Travel / MFA Abuse
```
SigninLogs [filter: suspicious ResultType or RiskLevel]
  → join IdentityInfo on UserId [get department/role]
  → join AuditLogs on UserId + time window [post-auth activity]
```

### Process → Network → External (Defender)
```
DeviceProcessEvents [filter: suspicious process]
  → join DeviceNetworkEvents on DeviceId + time window [outbound connection]
  → optional: join DeviceFileEvents on DeviceId [file drops]
```

### Credential Dump → Lateral Movement
```
DeviceProcessEvents [filter: lsass access, mimikatz indicators]
  → join DeviceLogonEvents on DeviceId + time window [subsequent logons from same device]
  → join IdentityLogonEvents on AccountUpn [remote logons from compromised account]
```

### Phishing → Execution Chain
```
EmailEvents [filter: ThreatTypes has_any("Phish","Malware")]
  → join EmailAttachmentInfo on NetworkMessageId [attachment hash]
  → join DeviceFileEvents on SHA256 [file landed on endpoint]
  → join DeviceProcessEvents on DeviceId + time window [execution]
```

### Azure Privilege Escalation
```
AzureActivity [filter: role assignment operations]
  → join SigninLogs on Caller + time window [auth context]
  → join AuditLogs on InitiatedBy [directory changes]
```

---

## Cross-Platform Join Considerations

Joining Sentinel and Defender XDR tables in the same query is possible but requires care.

- **Defender XDR Advanced Hunting** does not natively query Sentinel/Log Analytics tables. Cross-platform correlation must be done in Sentinel using the [Sentinel → Defender XDR connector](https://learn.microsoft.com/en-us/azure/sentinel/connect-microsoft-365-defender) which surfaces a subset of XDR tables (`DeviceEvents`, `DeviceProcessEvents`, etc.) as Log Analytics tables under the `MicrosoftThreatProtection` solution.
- When XDR tables are surfaced in Sentinel, they appear with the same names but field names may vary slightly — always validate against the actual schema in the target workspace.
- For MSSP environments with per-client workspaces, cross-workspace queries use `workspace("workspaceName").TableName` syntax and may require explicit permissions.
- Time window alignment: always ensure both sides of a cross-platform join share a consistent `TimeGenerated` filter. XDR tables surfaced in Sentinel use `TimeGenerated`; native XDR uses `Timestamp`.
