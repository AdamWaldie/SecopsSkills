# CrowdStrike Custom IOA Rules

Custom Indicator of Attack (IOA) rules run inside the Falcon sensor and trigger
prevention or detection actions based on behavioural patterns in real time. They
operate independently of NG-SIEM and LogScale — no query language is involved.

IOA rules are configured in the Falcon console under:
Configuration > Custom IOA Rule Groups

---

## IOA vs NG-SIEM

| Aspect              | Custom IOA Rules                        | NG-SIEM Correlation Rules              |
|---------------------|------------------------------------------|----------------------------------------|
| Execution location  | Inside the sensor (endpoint)             | Cloud-side, post-event                 |
| Latency             | Real-time, pre-execution possible        | Retrospective, minutes delay           |
| Action capability   | Prevent (block) or Detect                | Alert / workflow only                  |
| Data requirement    | No SIEM data needed                      | Requires event ingestion               |
| Scope               | Per sensor policy group                  | Across all ingested events             |
| Use case            | Behaviour-based prevention               | Correlation, aggregation, hunting      |

Use IOA rules when you need real-time prevention or detection at the endpoint, not just
visibility. Always start in Monitor (detect-only) mode before enabling Prevention.

---

## Rule Types

| Rule Type            | Triggers On                                              | Platform        |
|----------------------|----------------------------------------------------------|-----------------|
| Process Creation     | New process spawned                                      | Win / Mac / Lin |
| Network Connection   | Outbound or inbound connection                           | Win / Mac / Lin |
| File Write           | File created or modified                                 | Win / Mac / Lin |
| Registry Operations  | Registry key/value changes                               | Windows only    |
| Service Creation     | Windows service installed                                | Windows only    |
| Scheduled Task       | Scheduled task created or modified                       | Windows only    |
| Windows Event Log    | Specific Windows Event IDs matched                       | Windows only    |

---

## Process Creation Rule — Field Reference

The most commonly used rule type. Fields available:

| Field                      | Description                                         | Regex Supported |
|----------------------------|-----------------------------------------------------|-----------------|
| Image Filename             | Full path to the new process executable             | Yes             |
| Command Line               | Full command line including arguments               | Yes             |
| Parent Image Filename      | Full path to the parent process executable          | Yes             |
| Parent Command Line        | Parent process command line                         | Yes             |
| Grandparent Image Filename | Full path to the grandparent process                | Yes             |
| User                       | User account running the process                    | Yes             |
| SHA256 Hash                | Hash of the executable (exact match)                | No              |

### Example — Encoded PowerShell IOA Rule

```
Rule Name:     Encoded PowerShell Execution (Custom IOA)
Rule Type:     Process Creation
Severity:      High
Action:        Detect (Monitor)  →  Prevent after tuning validation
Description:   Detects PowerShell executed with encoded command arguments.
               MITRE: T1059.001 / T1027.010

Conditions:    ALL of the following must match:

  Image Filename:         .*\\powershell\.exe$
                          (regex — matches any path ending in powershell.exe)

  Command Line:           (?i)(-enc\s|-encodedcommand\s|frombase64string)
                          (regex, case-insensitive — common encoding flags)

Exclusions (add after tuning):
  Parent Image Filename:  .*\\CcmExec\.exe$    // SCCM management
  Parent Image Filename:  .*\\NativeHostProcess\.exe$   // Intune
```

### Example — Suspicious Office Macro Child Process

```
Rule Name:     Office Application Spawning Shell Process
Rule Type:     Process Creation
Severity:      Critical
Action:        Detect (Monitor)

Conditions:    ALL of the following:

  Parent Image Filename:  .*\\(winword|excel|outlook|powerpnt)\.exe$

  Image Filename:         .*\\(powershell|cmd|wscript|cscript|mshta|rundll32|regsvr32)\.exe$

Exclusions:
  Command Line:           .*\\Program Files\\.*    // legitimate paths under Program Files
```

---

## Network Connection Rule — Field Reference

| Field                | Description                                  | Regex Supported |
|----------------------|----------------------------------------------|-----------------|
| Remote IP            | Remote IP address                            | Yes             |
| Remote Port          | Remote port number                           | Yes             |
| Image Filename       | Process initiating the connection            | Yes             |
| Local Port           | Local port number                            | Yes             |

### Example — Common C2 Port Connection from Unusual Process

```
Rule Name:     Unusual Process Connecting to Common C2 Port
Rule Type:     Network Connection
Severity:      High
Action:        Detect

Conditions:    ALL of the following:

  Remote Port:      ^(4444|4445|1337|8888|9001|9002)$

  Image Filename:   .*\\(powershell|wscript|cscript|mshta|rundll32|regsvr32|certutil)\.exe$
```

---

## Registry Operations Rule — Field Reference

| Field                | Description                                  | Regex Supported |
|----------------------|----------------------------------------------|-----------------|
| Registry Key         | Registry key path                            | Yes             |
| Registry Value Name  | Value name being set                         | Yes             |
| Registry Value       | Value data being written                     | Yes             |
| Image Filename       | Process performing the operation             | Yes             |

### Example — Run Key Persistence

```
Rule Name:     Suspicious Run Key Modification
Rule Type:     Registry Operations
Severity:      High
Action:        Detect

Conditions:    ALL of the following:

  Registry Key:   .*\\(CurrentVersion\\Run|CurrentVersion\\RunOnce|Winlogon|
                    Environment\\UserInitMprLogonScript).*
                  (regex — common persistence key paths)

  Image Filename: .*\\(powershell|wscript|cscript|cmd|mshta|regsvr32|rundll32)\.exe$
```

---

## Rule Group Management

IOA rules are organised into Rule Groups, which are then assigned to Prevention Policies.

```
Rule Group Structure:
  Group Name:   Example Organization — Custom Threat Hunting IOAs
  Platform:     Windows (separate groups needed per platform)
  Description:  Custom IOA rules for behaviour-based detection

  Assigned to Prevention Policies:
    - Default Prevention Policy — Detect mode
    - High Risk Servers — Prevent mode (after validation)
```

Best practice:
- Maintain separate groups for Windows, macOS, Linux
- Use a staging group for new rules (Monitor only, not assigned to Prevent policies)
- Promote to Prevent policy groups only after validation period

---

## Regex Guidance for IOA Rules

IOA rules use RE2 regex syntax (not PCRE). Key differences from PCRE:

| Feature              | RE2 Support | Notes                                       |
|----------------------|-------------|---------------------------------------------|
| Lookahead            | No          | Not supported in RE2                        |
| Lookbehind           | No          | Not supported in RE2                        |
| Backreferences       | No          | No `\1` style references                    |
| Named groups         | Yes         | `(?P<name>pattern)`                         |
| Non-capturing groups | Yes         | `(?:pattern)`                               |
| Case-insensitive     | Yes         | `(?i)` flag or inline `(?i:pattern)`        |
| Anchors              | Yes         | `^` and `$` work as expected                |
| Alternation          | Yes         | `(a|b|c)`                                   |
| Character classes    | Yes         | `[a-zA-Z0-9]`, `\w`, `\d`, `\s`            |

Common patterns:

```
Path ending in executable:    .*\\filename\.exe$
Case-insensitive match:       (?i)pattern
Path containing directory:    .*\\Temp\\.*
Multiple alternatives:        (option1|option2|option3)
Encoded flag detection:       (?i)(-enc\s|-encodedcommand\s)
```

---

## Deployment Process

1. Create rule in staging Rule Group (Monitor action only)
2. Assign staging group to a test Prevention Policy applied to a subset of hosts
3. Monitor for FP rate over 7–14 days
4. Document FP sources and apply exclusions
5. Once FP rate acceptable, create production Rule Group with Prevent action
6. Assign production group to appropriate Prevention Policies
7. Document rule with metadata comment, source hunt/detection ID, review date

---

## Deployment Checklist

- [ ] Rule created in staging group first (Monitor mode)
- [ ] All regex patterns validated against sample command lines
- [ ] All regex uses RE2 syntax (no lookaheads, no backreferences)
- [ ] Action set to Monitor (not Prevent) for initial deployment
- [ ] Platform scope confirmed (Win/Mac/Linux group separation)
- [ ] MITRE technique documented
- [ ] FP sources identified and exclusions drafted
- [ ] Validation period defined before Prevent promotion
- [ ] Rule group assigned to correct Prevention Policy
- [ ] Source hunt or detection ID referenced

<!-- Modified for this edition to replace a private identifier with an example. -->
