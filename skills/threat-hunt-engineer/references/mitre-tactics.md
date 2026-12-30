# MITRE ATT&CK Quick Reference

Tactic and common technique reference for hypothesis construction. Not exhaustive — use
as a fast lookup during Phase 1 and 2. For full technique details and procedure examples,
fetch the live MITRE ATT&CK page when web search is available.

ATT&CK Enterprise Matrix URL base: https://attack.mitre.org/techniques/

---

## Tactics (Enterprise)

| ID     | Tactic                  | Description                                                   |
|--------|-------------------------|---------------------------------------------------------------|
| TA0001 | Initial Access          | Gaining a foothold — phishing, exploit public-facing app, supply chain |
| TA0002 | Execution               | Running adversary-controlled code                             |
| TA0003 | Persistence             | Maintaining access across reboots / credential changes        |
| TA0004 | Privilege Escalation    | Gaining higher-level permissions                              |
| TA0005 | Defense Evasion         | Avoiding detection / analysis                                 |
| TA0006 | Credential Access       | Stealing credentials                                          |
| TA0007 | Discovery               | Enumerating the environment                                   |
| TA0008 | Lateral Movement        | Moving through the environment                                |
| TA0009 | Collection              | Gathering data of interest                                    |
| TA0010 | Exfiltration            | Stealing data out of the environment                          |
| TA0011 | Command and Control     | Communicating with compromised systems                        |
| TA0040 | Impact                  | Disruption — ransomware, wipe, DoS                            |
| TA0042 | Resource Development    | Building capability — infra, accounts, tooling                |
| TA0043 | Reconnaissance          | Gathering target information pre-compromise                   |

---

## High-Value Techniques by Tactic

### Initial Access (TA0001)
| ID          | Technique                              | Common Data Sources                    |
|-------------|----------------------------------------|----------------------------------------|
| T1566       | Phishing                               | Email logs, proxy, endpoint            |
| T1566.001   | Spearphishing Attachment               | Email logs, file events, process       |
| T1566.002   | Spearphishing Link                     | Email logs, proxy/DNS, process         |
| T1190       | Exploit Public-Facing Application      | Web/app logs, IDS/IPS, process         |
| T1195       | Supply Chain Compromise                | File events, process, network          |
| T1078       | Valid Accounts                         | Auth logs, VPN, cloud sign-in          |

### Execution (TA0002)
| ID          | Technique                              | Common Data Sources                    |
|-------------|----------------------------------------|----------------------------------------|
| T1059       | Command and Scripting Interpreter      | Process, script block logs             |
| T1059.001   | PowerShell                             | PowerShell logs (4104), process (4688) |
| T1059.003   | Windows Command Shell                  | Process (4688/Sysmon EID 1)            |
| T1059.005   | Visual Basic                           | Script block logs, process             |
| T1059.007   | JavaScript                             | Script block logs, process             |
| T1047       | Windows Management Instrumentation     | WMI logs, process                      |
| T1053       | Scheduled Task/Job                     | Task scheduler logs (4698), process    |
| T1053.005   | Scheduled Task                         | Event 4698/4702, Sysmon EID 1          |
| T1569.002   | Service Execution                      | Event 7045/4697, process               |
| T1204       | User Execution                         | Process, file events                   |

### Persistence (TA0003)
| ID          | Technique                              | Common Data Sources                    |
|-------------|----------------------------------------|----------------------------------------|
| T1547.001   | Registry Run Keys / Startup Folder     | Registry (Sysmon EID 13), file events  |
| T1053.005   | Scheduled Task                         | Event 4698, task scheduler             |
| T1543.003   | Windows Service                        | Event 4697/7045, registry              |
| T1136       | Create Account                         | Event 4720, directory logs             |
| T1505.003   | Web Shell                              | Web/IIS logs, file events, process     |
| T1078       | Valid Accounts                         | Auth logs                              |

### Privilege Escalation (TA0004)
| ID          | Technique                              | Common Data Sources                    |
|-------------|----------------------------------------|----------------------------------------|
| T1055       | Process Injection                      | Process (Sysmon EID 8), memory         |
| T1078       | Valid Accounts                         | Auth logs (4672, 4624)                 |
| T1134       | Access Token Manipulation              | Process, event 4624/4672               |
| T1548.002   | Bypass UAC                             | Process, registry                      |
| T1611       | Escape to Host (containers)            | Container/host process                 |

### Defense Evasion (TA0005)
| ID          | Technique                              | Common Data Sources                    |
|-------------|----------------------------------------|----------------------------------------|
| T1027       | Obfuscated Files or Information        | Script block (4104), file events       |
| T1027.010   | Command Obfuscation                    | PowerShell logs, process               |
| T1036       | Masquerading                           | Process (name/path), file events       |
| T1070       | Indicator Removal                      | Event log (1102/104), file events      |
| T1070.001   | Clear Windows Event Logs               | Event 1102, security log               |
| T1112       | Modify Registry                        | Registry (Sysmon EID 13)               |
| T1140       | Deobfuscate/Decode Files               | Process, file events                   |
| T1218       | System Binary Proxy Execution          | Process (LOLBin parent/child)          |
| T1562.001   | Disable/Modify Security Tools          | Process, registry, service events      |

### Credential Access (TA0006)
| ID          | Technique                              | Common Data Sources                    |
|-------------|----------------------------------------|----------------------------------------|
| T1003       | OS Credential Dumping                  | Process, LSASS access events           |
| T1003.001   | LSASS Memory                           | Sysmon EID 10 (process access), alerts |
| T1558       | Steal or Forge Kerberos Tickets        | Event 4768/4769/4771, KDC logs         |
| T1558.003   | Kerberoasting                          | Event 4769 (RC4, unusual service)      |
| T1558.004   | AS-REP Roasting                        | Event 4768 (no pre-auth)               |
| T1110       | Brute Force                            | Auth logs (4625 spikes)                |
| T1555       | Credentials from Password Stores       | Process, file events                   |

### Discovery (TA0007)
| ID          | Technique                              | Common Data Sources                    |
|-------------|----------------------------------------|----------------------------------------|
| T1069       | Permission Groups Discovery            | Process, LDAP logs                     |
| T1082       | System Information Discovery           | Process (systeminfo, wmic)             |
| T1083       | File and Directory Discovery           | Process (dir, ls, find)                |
| T1087       | Account Discovery                      | Process (net user, whoami)             |
| T1135       | Network Share Discovery                | Process (net share, net view)          |
| T1018       | Remote System Discovery                | Process (nslookup, ping sweep, nmap)   |
| T1046       | Network Service Scanning               | Process, network flow                  |
| T1482       | Domain Trust Discovery                 | Process (nltest, Get-ADTrust)          |

### Lateral Movement (TA0008)
| ID          | Technique                              | Common Data Sources                    |
|-------------|----------------------------------------|----------------------------------------|
| T1021.001   | Remote Desktop Protocol                | Event 4624 (type 10), network          |
| T1021.002   | SMB/Windows Admin Shares               | Event 5140/5145, network               |
| T1021.006   | Windows Remote Management              | Process (winrm), event 91/169          |
| T1550.002   | Pass the Hash                          | Event 4624 (type 3, NtLmSsp)           |
| T1550.003   | Pass the Ticket                        | Event 4768/4769, Kerberos              |
| T1080       | Taint Shared Content                   | File events, network share             |

### Collection (TA0009)
| ID          | Technique                              | Common Data Sources                    |
|-------------|----------------------------------------|----------------------------------------|
| T1005       | Data from Local System                 | File events, process                   |
| T1039       | Data from Network Shared Drive         | File events, network                   |
| T1074       | Data Staged                            | File events (staging dir patterns)     |
| T1560       | Archive Collected Data                 | Process (7z, rar, zip), file events    |
| T1113       | Screen Capture                         | Process, file events                   |
| T1114       | Email Collection                       | O365/Exchange logs, process            |

### Exfiltration (TA0010)
| ID          | Technique                              | Common Data Sources                    |
|-------------|----------------------------------------|----------------------------------------|
| T1048       | Exfiltration Over Alternative Protocol | Network (DNS, ICMP, SMTP anomaly)      |
| T1041       | Exfiltration Over C2 Channel           | Network (beaconing, large outbound)    |
| T1567       | Exfiltration to Cloud Storage          | Proxy (OneDrive, Dropbox, Mega)        |
| T1020       | Automated Exfiltration                 | Network (volume spikes), file events   |

### Command and Control (TA0011)
| ID          | Technique                              | Common Data Sources                    |
|-------------|----------------------------------------|----------------------------------------|
| T1071       | Application Layer Protocol             | Proxy, DNS, network flow               |
| T1071.001   | Web Protocols (HTTP/S)                 | Proxy, network                         |
| T1071.004   | DNS                                    | DNS logs                               |
| T1090       | Proxy                                  | Network flow, proxy                    |
| T1095       | Non-Application Layer Protocol         | Network (raw socket, ICMP)             |
| T1105       | Ingress Tool Transfer                  | Network, file events, process          |
| T1132       | Data Encoding                          | Network (base64 in URI/payload)        |
| T1573       | Encrypted Channel                      | Network (TLS to unusual dest)          |
| T1219       | Remote Access Software                 | Process (AnyDesk, TeamViewer), network |

---

## Notes

For current procedure examples, data source guidance, and detection recommendations,
fetch the live MITRE ATT&CK page:
`https://attack.mitre.org/techniques/<ID>/`

The ATT&CK Navigator is useful for visualising technique coverage:
`https://mitre-attack.github.io/attack-navigator/`
