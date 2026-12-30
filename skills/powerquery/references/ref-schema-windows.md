# Schema — Windows Event Logs

Data source scope: `dataSource.name = 'Windows Event Logs'`

Two ingest pipelines exist. Always identify which pipeline is in use before
writing a query — field paths are completely different.

---

## Cribl Pipeline

Cribl unpacks Windows event fields to flat top-level fields before ingestion.
Event ID is at `EventID`. The raw event body is in `Message`.

### Source scoping

```
dataSource.name = 'Windows Event Logs'
EventID = 4624
```

### Confirmed top-level fields

```
EventID                 EventType               EventReceivedTime
EventTime               Category                Channel
severity                Keywords                Opcode

SubjectUserName         SubjectDomainName       SubjectUserSid
SubjectLogonId          TargetUserName          TargetDomainName
TargetUserSid           TargetLogonId           TargetSid

IpAddress               IpPort                  Workstation
WorkstationName         serverIP

LogonType               LogonGuid               LogonProcessName
AuthenticationPackageName                       LmPackageName
KeyLength               PreAuthType             TicketOptions

ObjectName              ObjectClass             ObjectType
ObjectDN                ObjectGUID              ObjectServer
AccessList              AccessMask
AttributeLDAPDisplayName                        AttributeValue

ProcessID               ProcessName             NewProcessName
CommandLine             ServiceName

DSName                  DSType                  NamingContext
DestinationDRA          OperationType

Hostname                host                    account.name
```

### Raw event body

`Message` — unstructured text. Use `Message contains` for cheap pre-filtering,
then `extract_matches` or `parse` for value extraction.

---

## NativeS1 Pipeline

Fields nest under `winEventLog.data.event.eventData.*`. Event ID is at
`winEventLog.id`. The raw XML is at `winEventLog.xml`.

### Source scoping

```
dataSource.name = 'Windows Event Logs'
winEventLog.id = 4624
```

### Confirmed field mapping — Cribl → NativeS1

| Cribl | NativeS1 |
|-------|----------|
| `EventID` | `winEventLog.id` |
| `SubjectUserName` | `winEventLog.data.event.eventData.subjectUserName` |
| `SubjectDomainName` | `winEventLog.data.event.eventData.subjectDomainName` |
| `SubjectUserSid` | `winEventLog.data.event.eventData.subjectUserSid` |
| `SubjectLogonId` | `winEventLog.data.event.eventData.subjectLogonId` |
| `TargetUserName` | `winEventLog.data.event.eventData.targetUserName` |
| `TargetDomainName` | `winEventLog.data.event.eventData.targetDomainName` |
| `TargetUserSid` | `winEventLog.data.event.eventData.targetUserSid` |
| `TargetLogonId` | `winEventLog.data.event.eventData.targetLogonId` |
| `ObjectName` | `winEventLog.data.event.eventData.objectName` |
| `ObjectDN` | `winEventLog.data.event.eventData.objectDN` |
| `ProcessName` | `winEventLog.data.event.eventData.processName` |
| `ProcessID` | `winEventLog.data.event.eventData.processId` |
| `AccessMask` | `winEventLog.data.event.eventData.accessMask` |
| `LogonType` | `winEventLog.data.event.eventData.logonType` (string: `'3'`) |
| `IpAddress` | `winEventLog.data.event.eventData.ipAddress` |
| `IpPort` | `winEventLog.data.event.eventData.ipPort` |
| `WorkstationName` | `winEventLog.data.event.eventData.workstationName` |
| `AuthenticationPackageName` | `winEventLog.data.event.eventData.authenticationPackageName` |
| `AttributeLDAPDisplayName` | `winEventLog.data.event.eventData.attributeLDAPDisplayName` |
| `AttributeValue` | `winEventLog.data.event.eventData.attributeValue` |
| `OperationType` | `winEventLog.data.event.eventData.operationType` |
| `ServiceName` | `winEventLog.data.event.eventData.serviceName` |
| `Channel` | `winEventLog.channel` |
| `Message` | `winEventLog.xml` |

### NativeS1-specific value differences

- `logonType` is a **string**: filter as `= '3'`, not `= 3`
- `operationType`: `%%14674` = Value Added, `%%14675` = Value Deleted
- `ticketEncryptionType`: hex strings — `'0x17'` (RC4), `'0x12'` (AES256),
  `'0xffffffff'` (failure)
- `ticketOptions`: hex strings — e.g. `'0x40810010'`
- `objectDN`: contains **actual DN string** (not a GUID as in Cribl)
- `authenticationPackageName`: value for NTLM is
  `MICROSOFT_AUTHENTICATION_PACKAGE_V1_0` (same in both pipelines)

---

## Per-Event Field Behaviour

### 4662 — Directory Object Access

| Field | Cribl | NativeS1 |
|-------|-------|----------|
| SubjectUserName | Top-level ✓ | `subjectUserName` ✓ |
| ObjectName | Top-level ✓ | `objectName` ✓ |
| AccessList | `%%NNNN` codes only — not GUIDs | Unconfirmed |
| IpAddress | **Null** | Unconfirmed |
| Replication GUIDs | `Message contains "1131f6aa"` | `winEventLog.xml contains '1131f6aa'` |

- 4662 only fires on Domain Controllers.
- LogonId → 4624 join is **non-functional** for replication events.
- Computer accounts end in `$` — exclude with `!(field matches ".*\\$$")`.

**Replication GUIDs:** `1131f6aa` (Get-Changes), `1131f6ae` (Get-Changes-All),
`89e95b76` (Get-Changes-In-Filtered-Set).

### 4624 — Logon Events

| Field | Cribl | NativeS1 |
|-------|-------|----------|
| LogonType | Top-level ✓ | `logonType` ✓ (string `'3'`) |
| TargetUserName | Top-level ✓ | `targetUserName` ✓ |
| IpAddress | `%%1833` placeholder — parse from Message | `ipAddress` — may be null |
| WorkstationName | `%%1833` placeholder — parse from Message | `workstationName` ✓ |

- Use `TargetLogonId` (not `SubjectLogonId`) as join key.
- Cribl source IP: `extract_matches("Source Network Address:\\s+([^\\r\\n]+)")`
- Cribl workstation: `extract_matches("Workstation Name:\\s+([^\\r\\n]+)")`

### 4697 — Service Installation

| Field | Cribl | NativeS1 |
|-------|-------|----------|
| All key fields | Top-level ✓ | Direct ✓ |

No Message parsing required. Fields: `subjectUserName`, `subjectDomainName`,
`serviceName`, `serviceFileName`, `serviceType`, `serviceStartType`,
`serviceAccount`.

### 4768 — Kerberos TGT Request

| Field | Cribl | NativeS1 |
|-------|-------|----------|
| All fields | **Null top-level** — parse from Message | Unconfirmed — use XML fallback |

Tab delimiters throughout. Cribl parse patterns:
```
| parse "Account Name:\t$TargetUserName$\r" from Message
| parse "Client Address:\t$SourceIP$\r" from Message
Message contains "Pre-Authentication Type:\t0"
```

### 4769 — Kerberos TGS Request

| Field | Cribl | NativeS1 |
|-------|-------|----------|
| All fields | **Null top-level** — parse from Message | Direct NativeS1 fields confirmed |

Cribl uses tab-delimited `extract_matches`. NativeS1 uses direct fields:
`serviceName`, `ticketEncryptionType`, `ticketOptions`, `ipAddress`.

### 5136 — Directory Object Modification

| Field | Cribl | NativeS1 |
|-------|-------|----------|
| ObjectDN | Raw GUID — useless | Actual DN string ✓ |
| AttributeLDAPDisplayName | **Null** — parse | Direct field ✓ |
| OperationType | **Null** — use `Message contains "Value Added"` | `%%14674` / `%%14675` |

Cribl delimiter rules:
- Object block (DN, Class): **tab** delimiter
- Attribute block (Account Name, LDAP Display Name): **variable spaces** — use `\\s+`

```
// Cribl patterns for 5136
| parse "DN:\t$ObjectDN$\r" from Message
| let LDAPDisplayName = Message.extract_matches("LDAP Display Name:\\s+([^\\r\\n]+)")
| let SubjectUser = Message.extract_matches("Account Name:\\s+([^\\r\\n]+)")
```

---

## General AD Detection Patterns

- Computer accounts end in `$` — use consistently to distinguish machine vs user.
- `SubjectUserName = "-"` indicates unauthenticated/tool-based request.
- Absence of events over short windows is expected for high-severity detections.
- Always validate category placement: `EventID = <id> | group ct = count() by Category`
- 4662 only fires on DCs — no additional scope filter needed.
