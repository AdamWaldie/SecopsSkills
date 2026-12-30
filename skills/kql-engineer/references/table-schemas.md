# Table Schemas Reference

Cross-platform table inventory for Microsoft Sentinel (Log Analytics) and Microsoft Defender XDR (Advanced Hunting). Use this file to identify correct tables, field-level detail, and cross-platform equivalents.

---

## Table of Contents

1. [Identity & Authentication](#identity--authentication)
2. [Endpoint](#endpoint)
3. [Network](#network)
4. [Email](#email)
5. [Cloud & Application](#cloud--application)
6. [Infrastructure & Azure](#infrastructure--azure)
7. [Threat Intelligence](#threat-intelligence)
8. [Behavioural Analytics](#behavioural-analytics)
9. [Office 365 / M365](#office-365--m365)
10. [Cross-Platform Equivalents Quick Reference](#cross-platform-equivalents-quick-reference)

---

## Identity & Authentication

### Sentinel
| Table | Key Fields | Notes |
|---|---|---|
| `SigninLogs` | `UserPrincipalName`, `UserId`, `IPAddress`, `AppDisplayName`, `ResultType`, `ConditionalAccessStatus`, `RiskLevelDuringSignIn`, `AuthenticationRequirement`, `DeviceDetail`, `LocationDetails` | Interactive sign-ins only |
| `AADNonInteractiveUserSignInLogs` | Same core fields as SigninLogs | Non-interactive (service, background) |
| `AADServicePrincipalSignInLogs` | `ServicePrincipalId`, `ServicePrincipalName`, `IPAddress`, `ResourceDisplayName` | SPN/app auth |
| `AADManagedIdentitySignInLogs` | `ManagedIdentityType`, `ServicePrincipalId`, `ResourceDisplayName` | Managed identity auth |
| `AuditLogs` | `OperationName`, `InitiatedBy`, `TargetResources`, `Result`, `Category`, `ActivityDateTime` | Entra ID directory operations |
| `AADProvisioningLogs` | `SourceIdentity`, `TargetIdentity`, `ProvisioningAction`, `ResultType` | Identity provisioning |
| `BehaviorAnalytics` | `UserName`, `UserId`, `ActivityType`, `ActivityInsights`, `InvestigationPriority` | UEBA — Sentinel UEBA must be enabled |

### Defender XDR
| Table | Key Fields | Notes |
|---|---|---|
| `IdentityLogonEvents` | `AccountUpn`, `AccountSid`, `IPAddress`, `LogonType`, `Protocol`, `ActionType`, `FailureReason` | AD + AAD logons |
| `IdentityQueryEvents` | `AccountUpn`, `AccountSid`, `QueryType`, `QueryTarget`, `Protocol` | LDAP/Kerberos enumeration |
| `IdentityDirectoryEvents` | `AccountUpn`, `AccountSid`, `ActionType`, `TargetAccountUpn`, `AdditionalFields` | AD object changes |
| `AADSignInEventsBeta` | `AccountUpn`, `AccountObjectId`, `IPAddress`, `ApplicationId`, `ErrorCode`, `ConditionalAccessPolicies` | AAD sign-ins in XDR |
| `AADSpnSignInEventsBeta` | `ApplicationId`, `ServicePrincipalName`, `IPAddress`, `ResourceId` | SPN sign-ins in XDR |

---

## Endpoint

### Sentinel
| Table | Key Fields | Notes |
|---|---|---|
| `SecurityEvent` | `EventID`, `Account`, `Computer`, `SubjectUserName`, `TargetUserName`, `LogonType`, `ProcessName`, `CommandLine`, `ParentProcessName` | Windows Security Event Log via MMA/AMA |
| `WindowsEvent` | `EventID`, `Computer`, `TimeCreated`, `EventData` | Raw Windows event via AMA (XML parsed) |
| `Syslog` | `HostName`, `Facility`, `SeverityLevel`, `SyslogMessage`, `ProcessName` | Linux syslog |
| `CommonSecurityLog` | `DeviceVendor`, `DeviceProduct`, `Activity`, `SourceIP`, `DestinationIP`, `SourceUserName`, `DeviceAction` | CEF-format events |

### Defender XDR
| Table | Key Fields | Notes |
|---|---|---|
| `DeviceProcessEvents` | `DeviceName`, `DeviceId`, `AccountName`, `AccountSid`, `FileName`, `FolderPath`, `ProcessCommandLine`, `InitiatingProcessFileName`, `InitiatingProcessCommandLine`, `SHA256`, `MD5` | Process creation |
| `DeviceNetworkEvents` | `DeviceName`, `DeviceId`, `RemoteIP`, `RemotePort`, `RemoteUrl`, `LocalIP`, `LocalPort`, `Protocol`, `ActionType`, `InitiatingProcessFileName` | Network connections |
| `DeviceFileEvents` | `DeviceName`, `DeviceId`, `FileName`, `FolderPath`, `SHA256`, `MD5`, `ActionType`, `InitiatingProcessFileName`, `InitiatingProcessCommandLine` | File create/modify/delete |
| `DeviceRegistryEvents` | `DeviceName`, `DeviceId`, `RegistryKey`, `RegistryValueName`, `RegistryValueData`, `ActionType`, `InitiatingProcessFileName` | Registry operations |
| `DeviceLogonEvents` | `DeviceName`, `DeviceId`, `AccountName`, `AccountSid`, `LogonType`, `RemoteIP`, `ActionType`, `IsLocalAdmin` | Logon events on device |
| `DeviceEvents` | `DeviceName`, `DeviceId`, `ActionType`, `FileName`, `ProcessCommandLine`, `AdditionalFields` | Miscellaneous device telemetry |
| `DeviceImageLoadEvents` | `DeviceName`, `DeviceId`, `FileName`, `FolderPath`, `SHA256`, `InitiatingProcessFileName` | DLL/image load |
| `DeviceInfo` | `DeviceName`, `DeviceId`, `OSPlatform`, `OSVersion`, `PublicIP`, `OnboardingStatus`, `JoinType` | Device inventory |

---

## Network

### Sentinel
| Table | Key Fields | Notes |
|---|---|---|
| `CommonSecurityLog` | `SourceIP`, `DestinationIP`, `SourcePort`, `DestinationPort`, `Protocol`, `DeviceAction`, `DeviceVendor` | Firewall/proxy/IDS via CEF |
| `AzureNetworkAnalytics_CL` | `FlowDirection_s`, `SrcIP_s`, `DestIP_s`, `DestPort_d`, `L7Protocol_s`, `FlowStatus_s` | NSG Flow Logs (if enabled) |
| `DnsEvents` | `Name`, `IPAddresses`, `QueryType`, `ClientIP`, `Computer` | DNS via legacy connector |
| `DnsAuditEvents` | `QueryName`, `QueryType`, `ClientIP`, `ResponseCode` | DNS via AMA |
| `W3CIISLog` | `csUriStem`, `csUserAgent`, `cIP`, `scStatus`, `csMethod` | IIS web logs |

### Defender XDR
| Table | Key Fields | Notes |
|---|---|---|
| `DeviceNetworkEvents` | See Endpoint section | Includes DNS, HTTP, raw TCP/UDP |
| `DeviceNetworkInfo` | `DeviceName`, `DeviceId`, `NetworkAdapterName`, `MacAddress`, `IPAddresses`, `DefaultGateways` | Network adapter inventory |

---

## Email

### Sentinel
| Table | Key Fields | Notes |
|---|---|---|
| `OfficeActivity` | `Operation`, `UserId`, `ClientIP`, `OfficeWorkload`, `SourceFileExtension` | O365 unified audit log — includes mail operations |

### Defender XDR
| Table | Key Fields | Notes |
|---|---|---|
| `EmailEvents` | `SenderFromAddress`, `SenderMailFromAddress`, `RecipientEmailAddress`, `Subject`, `DeliveryAction`, `ThreatTypes`, `DetectionMethods`, `AuthenticationDetails` | Mail flow |
| `EmailAttachmentInfo` | `FileName`, `FileType`, `SHA256`, `ThreatTypes`, `SenderFromAddress`, `NetworkMessageId` | Attachment metadata |
| `EmailUrlInfo` | `Url`, `UrlDomain`, `ThreatTypes`, `NetworkMessageId` | URLs in email |
| `EmailPostDeliveryEvents` | `ActionType`, `ActionResult`, `ActionTrigger`, `NetworkMessageId`, `RecipientEmailAddress` | Post-delivery actions (ZAP, manual remediation) |

---

## Cloud & Application

### Sentinel
| Table | Key Fields | Notes |
|---|---|---|
| `McasShadowItReporting` | `StreamName`, `EnrichedUserName`, `AppName`, `TotalBytes`, `IsSanctionedApp` | MCAS Shadow IT |
| `McasActivity` | `UserName`, `IPAddress`, `ActivityType`, `AppName`, `RawEventData` | MCAS activity log |

### Defender XDR
| Table | Key Fields | Notes |
|---|---|---|
| `CloudAppEvents` | `AccountId`, `AccountDisplayName`, `IPAddress`, `Application`, `ActionType`, `ActivityObjects`, `AdditionalFields` | M365 Defender for Cloud Apps |
| `AppFileEvents` | `AccountId`, `FileName`, `FolderPath`, `Application`, `ActionType` | File events in cloud apps |

---

## Infrastructure & Azure

### Sentinel
| Table | Key Fields | Notes |
|---|---|---|
| `AzureActivity` | `Caller`, `CallerIpAddress`, `OperationName`, `ResourceGroup`, `ResourceId`, `Level`, `ActivityStatus`, `Properties` | Azure control plane (ARM) |
| `AzureDiagnostics` | Varies by resource type — always filter on `ResourceType` or `Category` first | Multi-resource diagnostics |
| `AzureMetrics` | `MetricName`, `ResourceId`, `Average`, `Total` | Azure resource metrics |
| `StorageBlobLogs` | `Uri`, `CallerIpAddress`, `AuthenticationType`, `StatusCode`, `OperationName`, `AccountName` | Storage account blob ops |
| `KeyVaultData` | `ResourceId`, `OperationName`, `ResultType`, `CallerIPAddress`, `Id` | Key Vault access (via diagnostics) |

---

## Threat Intelligence

### Sentinel
| Table | Key Fields | Notes |
|---|---|---|
| `ThreatIntelligenceIndicator` | `IndicatorId`, `Type`, `NetworkIP`, `DomainName`, `Url`, `FileHashValue`, `ThreatType`, `Confidence`, `ExpirationDateTime`, `Active` | TI indicators ingested into Sentinel |

---

## Behavioural Analytics

### Sentinel
| Table | Key Fields | Notes |
|---|---|---|
| `BehaviorAnalytics` | `UserName`, `UserId`, `ActivityType`, `SourceDevice`, `SourceIPAddress`, `ActivityInsights`, `InvestigationPriority`, `ActionType` | Requires Sentinel UEBA enabled |
| `IdentityInfo` | `AccountUPN`, `AccountSID`, `AccountObjectId`, `JobTitle`, `Department`, `Manager`, `AssignedRoles`, `GroupMembership` | Enrichment table — identity attributes from AAD |

---

## Office 365 / M365

### Sentinel
| Table | Key Fields | Notes |
|---|---|---|
| `OfficeActivity` | `Operation`, `UserId`, `ClientIP`, `OfficeWorkload`, `OfficeObjectId`, `UserAgent`, `ExternalAccess`, `DestinationFileExtension` | Covers Exchange, SharePoint, Teams, OneDrive |

---

## Cross-Platform Equivalents Quick Reference

| Data Domain | Sentinel Table | Defender XDR Table | Notes |
|---|---|---|---|
| Interactive sign-in | `SigninLogs` | `AADSignInEventsBeta` | Field names differ |
| SPN sign-in | `AADServicePrincipalSignInLogs` | `AADSpnSignInEventsBeta` | Field names differ |
| Directory changes | `AuditLogs` | `IdentityDirectoryEvents` | Sentinel broader scope |
| LDAP/Kerberos recon | No direct equivalent | `IdentityQueryEvents` | Defender-only |
| Windows process | `SecurityEvent` (EID 4688) | `DeviceProcessEvents` | CommandLine requires audit policy on Sentinel |
| Windows logon | `SecurityEvent` (EID 4624/4625) | `DeviceLogonEvents` | |
| DNS | `DnsEvents` / `DnsAuditEvents` | `DeviceNetworkEvents` (ActionType=="DnsQueryResponse") | |
| Network flow | `CommonSecurityLog` / `AzureNetworkAnalytics_CL` | `DeviceNetworkEvents` | |
| File operations | No unified table | `DeviceFileEvents` | |
| Registry | No unified table | `DeviceRegistryEvents` | |
| Email | `OfficeActivity` (partial) | `EmailEvents` + related tables | Defender far richer for email |
| Cloud app activity | `McasActivity` | `CloudAppEvents` | |
| Azure control plane | `AzureActivity` | No equivalent | Sentinel-only |
| User behaviour | `BehaviorAnalytics` | No direct equivalent | Sentinel UEBA only |
