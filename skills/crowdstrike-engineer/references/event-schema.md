# CrowdStrike Event Schema Reference

FDR (Falcon Data Replicator) event simpleName catalogue and standard field set.
Cross-reference against `/detect-schema` output to confirm what is available in a
given environment. Field availability varies by sensor version and platform.

---

## Core Fields (present across most event types)

| Field                    | Type    | Description                                        |
|--------------------------|---------|----------------------------------------------------|
| `#event_simpleName`      | tag     | Event type identifier — primary filter field       |
| `timestamp`              | integer | Unix epoch milliseconds                            |
| `ComputerName`           | string  | Hostname of the sensor                             |
| `UserName`               | string  | Username associated with the event                 |
| `UserPrincipalName`      | string  | UPN (email-format) username where available        |
| `aid`                    | string  | Agent ID — unique sensor identifier                |
| `cid`                    | string  | Customer ID                                        |
| `event_platform`         | string  | Win / Mac / Lin                                    |
| `ContextProcessId`       | string  | PID of the process that generated the event        |
| `ContextBaseFileName`    | string  | Executable name of the context process             |
| `ContextImageFileName`   | string  | Full path of the context process                   |

---

## Process Events

### ProcessRollup2 — Process Creation

Primary process execution event. Most useful for hunting.

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `FileName`               | Executable name (e.g. powershell.exe)              |
| `FilePath`               | Full path to executable                            |
| `CommandLine`            | Full command line including arguments              |
| `MD5HashData`            | MD5 hash of the executable                         |
| `SHA256HashData`         | SHA-256 hash                                       |
| `UserName`               | Executing user                                     |
| `ParentProcessId`        | Parent PID                                         |
| `ParentBaseFileName`     | Parent executable name                             |
| `ParentImageFileName`    | Parent full path                                   |
| `ProcessId_decimal`      | PID (decimal format)                               |
| `IntegrityLevel`         | Process integrity (Low/Medium/High/System)         |
| `TokenType`              | Token type (primary/impersonation)                 |
| `SessionId`              | Logon session ID                                   |

### SyntheticProcessRollup2

Reconstructed process event for processes running before sensor install. Same fields
as ProcessRollup2 but may have reduced field fidelity.

### ProcessRollup2V2

Enhanced process event on newer sensor versions. Adds:

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `AuthenticationId`       | Logon authentication ID                            |
| `EffectiveTransmissionClass` | Network transmission class                     |

---

## Network Events

### NetworkConnectIP4 / NetworkConnectIP6

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `RemoteIP`               | Remote IP address                                  |
| `RemotePort`             | Remote port                                        |
| `LocalIP`                | Local IP address                                   |
| `LocalPort`              | Local port                                         |
| `Protocol`               | Protocol number (6=TCP, 17=UDP)                    |
| `FileName`               | Process initiating the connection                  |
| `FilePath`               | Full path of initiating process                    |
| `ConnectionDirection`    | 0=outbound, 1=inbound                              |

### DnsRequest

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `DomainName`             | Queried domain name                                |
| `RequestType`            | DNS query type (A, AAAA, MX, TXT, etc.)            |
| `FileName`               | Process making the DNS request                     |
| `IP`                     | Resolved IP (if available)                         |

### NetworkListenIP4 / NetworkListenIP6

Process opening a listening socket. Fields similar to NetworkConnect.

---

## File Events

### NewExecutableWritten

High-fidelity event — new PE/executable written to disk.

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `TargetFileName`         | Path of the written file                           |
| `MD5HashData`            | Hash of new file                                   |
| `SHA256HashData`         | SHA-256 hash                                       |
| `FileName`               | Process writing the file                           |

### MotwWritten

Mark of the Web written — indicates file downloaded from internet.

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `TargetFileName`         | File that received MOTW                            |
| `FileName`               | Process that wrote MOTW                            |

### FileWritten / FileDeleted

General file write/delete events. Lower fidelity than NewExecutableWritten.

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `TargetFileName`         | Affected file path                                 |
| `FileName`               | Process responsible                                |

---

## Registry Events

### RegGenericValueUpdate / RegKeyCreationNew

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `RegObjectName`          | Registry key path                                  |
| `RegValueName`           | Registry value name                                |
| `RegStringValue`         | String value data                                  |
| `RegNumericValue`        | Numeric value data                                 |
| `FileName`               | Process performing the registry operation          |

---

## Authentication and Identity Events

### UserLogon / UserLogoff

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `UserName`               | Authenticating user                                |
| `LogonType_decimal`      | Logon type (2=interactive, 3=network, 10=remote)   |
| `LogonDomain`            | Domain of authenticating user                      |
| `AuthenticationPackage`  | Auth package (Kerberos, NTLM, etc.)                |
| `RemoteIP`               | Source IP for network logons                       |
| `SessionId`              | Logon session ID                                   |
| `SubjectUserName`        | Account performing the logon                       |

### UserAccountCreated / UserAccountDeleted / UserAccountModified

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `UserName`               | Target account                                     |
| `SubjectUserName`        | Account that made the change                       |
| `GroupName`              | Group affected (for group changes)                 |

---

## Injection and Memory Events

### ProcessInjection

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `SourceProcessId`        | Injecting process PID                              |
| `SourceFileName`         | Injecting process name                             |
| `TargetProcessId`        | Target process PID                                 |
| `TargetFileName`         | Target process name                                |
| `InjectionType`          | Injection technique identifier                     |

---

## Script and Interpreter Events

### ScriptControlV2

PowerShell and script execution events.

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `ScriptContent`          | Script content (may be truncated)                  |
| `CommandHistory`         | Recent command history                             |
| `FileName`               | Interpreter process                                |
| `Flags`                  | Execution flags                                    |

---

## Detection and Alert Events

### ExternalApiEvent

CrowdStrike detection events surfaced to the API / NG-SIEM.

| Field                    | Description                                        |
|--------------------------|----------------------------------------------------|
| `DetectName`             | Detection rule name                                |
| `Severity`               | Severity (1=informational to 5=critical)           |
| `Tactic`                 | MITRE tactic                                       |
| `Technique`              | MITRE technique                                    |
| `FileName`               | Process involved in detection                      |
| `CommandLine`            | Command line of detected process                   |
| `SensorId`               | Sensor that generated the detection                |

---

## Platform Coverage Notes

| Event Type               | Windows | macOS | Linux |
|--------------------------|---------|-------|-------|
| ProcessRollup2           | Yes     | Yes   | Yes   |
| NetworkConnectIP4        | Yes     | Yes   | Yes   |
| DnsRequest               | Yes     | Yes   | Limited |
| NewExecutableWritten     | Yes     | Yes   | Yes   |
| RegGenericValueUpdate    | Yes     | No    | No    |
| UserLogon                | Yes     | Yes   | Yes   |
| ProcessInjection         | Yes     | Limited | No  |
| ScriptControlV2          | Yes     | No    | No    |
| MotwWritten              | Yes     | No    | No    |

Always confirm platform coverage during session init if hunts target non-Windows hosts.

---

## Common Field Name Pitfalls

| Pitfall                                 | Correct Usage                                 |
|-----------------------------------------|-----------------------------------------------|
| Using `ProcessName` (Splunk convention) | Use `FileName` in CrowdStrike                 |
| Using `ParentProcessName`               | Use `ParentBaseFileName`                      |
| Using `CommandLine` without event scoping | Always pair with `#event_simpleName` filter  |
| Assuming `UserName` is always populated | Some system events have no user context       |
| Integer fields without `_decimal` suffix | Many ID fields have `_decimal` variants      |
