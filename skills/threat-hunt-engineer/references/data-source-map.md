# Data Source to SIEM Platform Mapping

This reference maps generic log source categories to the specific tables, indexes, or
data models used across each supported SIEM platform. Use during Phase 2 (TTP and Data
Source Mapping) to identify what is available and flag gaps.

---

## Process Execution

| Source Description          | Sentinel (KQL)               | Defender XDR (KQL)         | Splunk                        | SentinelOne (PowerQuery)          | CrowdStrike (LogScale)        | Exabeam                  | Elastic                        | QRadar (AQL)               |
|-----------------------------|------------------------------|----------------------------|-------------------------------|-----------------------------------|-------------------------------|--------------------------|--------------------------------|----------------------------|
| Process creation (4688)     | SecurityEvent (EventID 4688) | DeviceProcessEvents        | WinEventLog:Security          | ProcessCreationEvents             | ProcessRollup2                | process-creation         | winlog.event_id:4688           | Windows Security Events    |
| Sysmon process (EID 1)      | Sysmon / SecurityEvent       | DeviceProcessEvents        | WinEventLog:Microsoft-Sysmon  | ProcessCreationEvents             | ProcessRollup2                | sysmon                   | winlog.event_id:1              | Sysmon log source          |
| PowerShell script block     | SecurityEvent (4104)         | DeviceEvents               | WinEventLog:PowerShell        | PowerShellEvents                  | ScriptControlV2               | powershell               | winlog.event_id:4104           | Windows PowerShell logs    |
| Command line (Sysmon)       | Sysmon (EID 1)               | DeviceProcessEvents        | WinEventLog:Microsoft-Sysmon  | ProcessCreationEvents             | ProcessRollup2                | sysmon                   | winlog.event_id:1              | Sysmon log source          |
| WMI activity                | SecurityEvent / WindowsEvent | DeviceEvents               | WinEventLog:WMI-Activity      | WmiActivityEvents                 | WmiActivityEvent              | wmi                      | winlog.event_id:5857/5861      | WMI log source             |

---

## Network

| Source Description          | Sentinel (KQL)               | Defender XDR (KQL)         | Splunk                        | SentinelOne (PowerQuery)          | CrowdStrike (LogScale)        | Exabeam                  | Elastic                        | QRadar (AQL)               |
|-----------------------------|------------------------------|----------------------------|-------------------------------|-----------------------------------|-------------------------------|--------------------------|--------------------------------|----------------------------|
| DNS queries                 | DnsEvents / CommonSecurityLog| DeviceNetworkEvents        | stream:dns                    | DnsRequests                       | DnsRequest                    | dns                      | dns.*                          | DNS log source             |
| Network connections         | CommonSecurityLog / AzureNetworkAnalytics | DeviceNetworkEvents | stream:tcp / firewall   | NetworkConnections                | NetworkConnectIP4             | network-connection       | network.*                      | Network flows              |
| HTTP/proxy traffic          | CommonSecurityLog / W3CIISLog| DeviceNetworkEvents        | stream:http / proxy           | HttpRequests                      | HttpRequest                   | web-proxy                | http.*                         | Web proxy log source       |
| Firewall logs               | CommonSecurityLog / AzureFirewall | DeviceNetworkEvents   | palo:traffic / cisco:asa      | NetworkConnections                | NetworkConnectIP4             | firewall                 | firewall.*                     | Firewall log source        |
| SMB/lateral movement        | SecurityEvent (5140/5145)    | DeviceNetworkEvents        | WinEventLog:Security          | NetworkConnections                | NetworkConnectIP4             | file-access              | winlog.event_id:5140           | Windows Security           |

---

## Identity and Authentication

| Source Description          | Sentinel (KQL)               | Defender XDR (KQL)              | Splunk                        | SentinelOne (PowerQuery)          | CrowdStrike (LogScale)        | Exabeam                  | Elastic                        | QRadar (AQL)               |
|-----------------------------|------------------------------|---------------------------------|-------------------------------|-----------------------------------|-------------------------------|--------------------------|--------------------------------|----------------------------|
| Windows logon events        | SecurityEvent (4624/4625/4648) | DeviceLogonEvents             | WinEventLog:Security          | LoginEvents                       | UserLogon                     | authentication           | winlog.event_id:4624           | Windows Security           |
| Kerberos TGT/TGS            | SecurityEvent (4768/4769/4771) | IdentityLogonEvents           | WinEventLog:Security          | LoginEvents                       | UserLogon (KerberosTicketGranted) | authentication       | winlog.event_id:4768           | Windows Security           |
| NTLM authentication         | SecurityEvent (4776)         | IdentityLogonEvents             | WinEventLog:Security          | LoginEvents                       | UserLogon                     | authentication           | winlog.event_id:4776           | Windows Security           |
| Azure AD / Entra sign-ins   | SigninLogs / AADSignInEventsBeta | AADSignInEventsBeta          | azure:monitor:aad             | N/A (cloud identity)              | N/A                           | azure-ad                 | azure.signinlogs.*             | Azure AD log source        |
| Privilege escalation (4672) | SecurityEvent (4672)         | DeviceLogonEvents               | WinEventLog:Security          | LoginEvents                       | UserLogon                     | authentication           | winlog.event_id:4672           | Windows Security           |
| Account creation/changes    | SecurityEvent (4720/4738)    | IdentityDirectoryEvents         | WinEventLog:Security          | UserAttributeChangeEvents         | UserActivityAuditV2           | account-management       | winlog.event_id:4720           | Windows Security           |

---

## File System

| Source Description          | Sentinel (KQL)               | Defender XDR (KQL)         | Splunk                        | SentinelOne (PowerQuery)          | CrowdStrike (LogScale)        | Exabeam                  | Elastic                        | QRadar (AQL)               |
|-----------------------------|------------------------------|----------------------------|-------------------------------|-----------------------------------|-------------------------------|--------------------------|--------------------------------|----------------------------|
| File creation/modification  | WindowsEvent / Sysmon (EID 11) | DeviceFileEvents         | WinEventLog:Microsoft-Sysmon  | FileCreationEvents                | MotwWritten / DetectionSummaryEvent | file-creation      | winlog.event_id:11             | Sysmon log source          |
| File deletion               | Sysmon (EID 23)              | DeviceFileEvents           | WinEventLog:Microsoft-Sysmon  | FileModificationEvents            | MotwWritten                   | file-deletion            | winlog.event_id:23             | Sysmon log source          |
| PE/executable drops         | Sysmon (EID 11) + DeviceFileEvents | DeviceFileEvents      | WinEventLog:Microsoft-Sysmon  | FileCreationEvents                | DetectionSummaryEvent         | file-creation            | file.*                         | Sysmon log source          |

---

## Registry

| Source Description          | Sentinel (KQL)               | Defender XDR (KQL)         | Splunk                        | SentinelOne (PowerQuery)          | CrowdStrike (LogScale)        | Exabeam                  | Elastic                        | QRadar (AQL)               |
|-----------------------------|------------------------------|----------------------------|-------------------------------|-----------------------------------|-------------------------------|--------------------------|--------------------------------|----------------------------|
| Registry key creation       | Sysmon (EID 12/13/14)        | DeviceRegistryEvents       | WinEventLog:Microsoft-Sysmon  | RegistryKeyEvents                 | RegistryOperationV2           | registry                 | winlog.event_id:12             | Sysmon log source          |
| Registry value set          | Sysmon (EID 13)              | DeviceRegistryEvents       | WinEventLog:Microsoft-Sysmon  | RegistryValueEvents               | RegistryOperationV2           | registry                 | winlog.event_id:13             | Sysmon log source          |
| Run key / autorun           | Sysmon (EID 13) filtered     | DeviceRegistryEvents       | WinEventLog:Microsoft-Sysmon  | RegistryValueEvents               | RegistryOperationV2           | registry                 | winlog.event_id:13             | Sysmon log source          |

---

## Endpoint Detection (EDR-native)

| Source Description          | Sentinel (KQL)               | Defender XDR (KQL)         | Splunk                        | SentinelOne (PowerQuery)          | CrowdStrike (LogScale)        | Exabeam                  | Elastic                        | QRadar (AQL)               |
|-----------------------------|------------------------------|----------------------------|-------------------------------|-----------------------------------|-------------------------------|--------------------------|--------------------------------|----------------------------|
| Alert / detection event     | SecurityAlert / SecurityIncident | AlertInfo / AlertEvidence | endpoint:alerts / edr       | ThreatIntelligenceIndicator       | ExternalApiEvent (detections) | alert                    | kibana.alert.*                 | QRadar offense/event       |
| Lateral tool transfer       | Sysmon EID 11 + network      | DeviceFileEvents           | stream + sysmon               | FileCreationEvents + NetworkConn  | NetworkConnectIP4 + MotwWritten | combined               | combined                       | Combined log source        |
| Memory injection indicators | DeviceEvents (Sysmon EID 8)  | DeviceEvents               | WinEventLog:Microsoft-Sysmon  | ThreatIntelligenceIndicator       | ProcessInjection              | process-injection        | winlog.event_id:8              | Sysmon log source          |

---

## Cloud / SaaS

| Source Description          | Sentinel (KQL)               | Defender XDR (KQL)              | Splunk                        | SentinelOne (PowerQuery)          | CrowdStrike (LogScale)        | Exabeam                  | Elastic                        | QRadar (AQL)               |
|-----------------------------|------------------------------|---------------------------------|-------------------------------|-----------------------------------|-------------------------------|--------------------------|--------------------------------|----------------------------|
| Azure Activity / ARM        | AzureActivity                | CloudAppEvents                  | azure:monitor:activity        | N/A                               | N/A                           | cloud-activity           | azure.activitylogs.*           | Azure Activity log source  |
| M365 / Exchange audit       | OfficeActivity               | CloudAppEvents                  | o365:management:activity      | N/A                               | N/A                           | o365                     | o365.*                         | O365 log source            |
| AWS CloudTrail              | AWSCloudTrail (via connector)| N/A                             | aws:cloudtrail                | N/A                               | N/A                           | aws-cloudtrail           | aws.cloudtrail.*               | AWS log source             |
| GCP audit logs              | GCPAuditLogs (via connector) | N/A                             | google:gcp:audit              | N/A                               | N/A                           | gcp                      | gcp.audit.*                    | GCP log source             |

---

## Notes

- "N/A" indicates the platform does not natively ingest that source; third-party connectors
  or forwarding may still make it available.
- Table names are defaults. Client environments may use custom table names, aliases, or
  renamed indexes — always confirm with the analyst if session context includes workspace
  details.
- For Splunk, sourcetype values are approximate best-practice — vary by deployment.
- For Exabeam, model and activity type names reflect the standard data lake schema.
