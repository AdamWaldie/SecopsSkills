# Detection Design Patterns

Reference for Stage 1 (Design) and early Stage 2 (Authoring). Covers signal types,
logic patterns, and common design pitfalls to avoid before writing rule logic.

---

## Signal Types

Choose the right signal type for the behaviour being detected. Mixing types without
intent produces noisy, fragile rules.

| Signal Type        | Description                                                   | Strength  |
|--------------------|---------------------------------------------------------------|-----------|
| Exact match        | Specific value — process name, registry key, event ID        | High precision, brittle |
| Pattern / regex    | String pattern in command line, URI, field value             | Flexible, tuning-heavy |
| Ratio / rarity     | Event appears rarely across fleet or time window             | Strong for novel behaviour |
| Sequence           | Ordered chain of events within a time window                 | High fidelity, log-intensive |
| Threshold          | Count or volume exceeds baseline within a window             | Good for spray/enumeration |
| Aggregation        | Grouping reveals anomaly (many destinations, users, hosts)   | Strong for lateral movement |
| Baseline deviation | Deviation from established normal (requires baselining)      | High fidelity, complex |
| Presence / absence | Expected event absent (e.g. no logoff after logon)           | Useful for evasion detection |

Most robust detections combine at least two signal types. A single exact match is
almost always too brittle for production.

---

## Logic Patterns

### Parent-Child Process Abuse

Detect unexpected process lineage. Core pattern:

```
parent IN [known-abused parents]
AND child IN [suspicious binaries]
AND (child_path NOT IN [legitimate paths] OR command_line MATCHES suspicious_pattern)
```

Common abused parents: winword.exe, excel.exe, outlook.exe, powerpnt.exe, mshta.exe,
wscript.exe, cscript.exe, regsvr32.exe, rundll32.exe, svchost.exe (unusual child),
explorer.exe (unusual child in some contexts).

### LOLBin Execution

Living-off-the-land binaries used in unusual ways. Pattern:

```
process_name IN [lolbin_list]
AND (command_line MATCHES suspicious_args OR parent NOT IN [expected_parents])
AND NOT (command_line MATCHES known_benign_pattern)
```

Key LOLBins: certutil, bitsadmin, mshta, regsvr32, rundll32, wmic, cmstp, msiexec,
odbcconf, ieexec, mavinject, appsync, desktopimgdownldr, esentutl, expand, extrac32,
findstr, hh, makecab, msdeploy, msdt, pcalua, replace, rpcping, runscripthelper,
scriptrunner, syncappvpublishingserver, ttdinject, tttracer, wab, xwizard.

### Credential Access — LSASS

```
target_process CONTAINS "lsass.exe"
AND source_process NOT IN [known_legitimate_av_edr_processes]
AND access_rights IN [0x1010, 0x1410, 0x1fffff, 0x143a]  // suspicious access masks
```

Sysmon EID 10 is the primary source. Access mask 0x1fffff (full access) and 0x1410
(read VM + query info) are strong signals.

### Kerberoasting

```
EventID = 4769
AND ticket_encryption_type = 0x17  // RC4 — weak, targeted by roasting tools
AND ticket_options = 0x40810000
AND service_name NOT IN ["krbtgt", "host/*", "cifs/*"]  // exclude common noise
AND requesting_user NOT IN [service_accounts_whitelist]
```

Volume matters: a single 4769 with RC4 may be legitimate legacy. Multiple in a short
window from a single user against diverse service accounts is high fidelity.

### Encoded / Obfuscated Execution

```
command_line MATCHES (-enc|-encodedcommand|-e [A-Za-z0-9+/]{20,})
OR command_line MATCHES (frombase64string|[convert]::frombase64)
OR command_line MATCHES (iex|invoke-expression|invoke-command)
```

Layer with rarity: how often does this host/user run encoded PowerShell?

### Unusual Outbound Network — Rarity

```
destination_ip NOT IN [known_ip_ranges]
AND destination_port NOT IN [80, 443, 53, 8080, 8443]  // adjust per environment
AND process_name IN [unusual_network_initiators]
AND dc(destination_ip) BY source_host > threshold
```

### Scheduled Task Creation

```
EventID = 4698  // task created
AND task_content MATCHES (powershell|cmd|wscript|cscript|mshta|regsvr32)
AND task_author NOT IN [known_admin_accounts]
AND task_path NOT MATCHES (\Microsoft\Windows\)  // non-OS task paths
```

### Service Installation (T1543.003)

```
EventID IN [4697, 7045]
AND service_file_name MATCHES (\\Temp\\|\\AppData\\|\\Users\\Public\\|%TEMP%)
OR service_file_name MATCHES (powershell|cmd\.exe|rundll32|regsvr32)
```

---

## Sequencing (Multi-Event Detections)

Use sequences when a single event is ambiguous but an ordered chain is high fidelity.

Design rules:
- Keep sequences short (2–3 events) — longer chains are harder to tune and log-gap-prone
- Bound with `maxspan` (time window) sized to the realistic attack execution pace
- Group by a stable entity (hostname, user, process GUID where available)
- The first event should be common enough to anchor; the last should be the high-fidelity signal

Example sequence (Office → PowerShell → Network):
```
[1] process where parent IN [office_apps]
[2] process where name = "powershell.exe" AND parent matches event[1]
[3] network where initiating_process matches event[2] AND destination NOT internal
maxspan = 5m, group_by = host
```

---

## Common Design Pitfalls

| Pitfall                        | Problem                                          | Fix                                               |
|--------------------------------|--------------------------------------------------|---------------------------------------------------|
| Hard-coded IOCs as primary logic | Rule dies when IOC ages out                   | Use IOCs as enrichment only; base logic on behaviour |
| Single exact string match      | Trivial for attacker to bypass; high FP rate     | Combine with context (parent, path, time, rarity) |
| No time bounding               | Aggregations run forever; performance degrades   | Always set explicit time windows                  |
| Overly broad parent exclusion  | Legitimate exclusions mask real detections       | Exclude specific paths, not process names         |
| Assuming field presence        | Query fails silently if field is null/missing    | Use null-safe operators; test against empty values |
| Missing suppression logic      | Known admin/tool activity floods alerts          | Model legitimate use before writing exclusions    |
| Threshold set without baseline | Arbitrary thresholds — too high or too low       | State rationale; note it needs environment tuning |
| Detecting by tool name only    | Rename evasion trivially defeats it              | Combine with hash, path, parent, or behaviour     |
| Sequence too long              | Log gaps break the chain; false negatives        | Keep to 2–3 steps; prefer shorter high-fidelity sequences |

---

## Severity Calibration

| Severity      | Criteria                                                              |
|---------------|-----------------------------------------------------------------------|
| Critical      | Near-certain TP; direct impact (credential theft, ransomware, C2)    |
| High          | Strong signal; likely malicious with limited benign explanation       |
| Medium        | Suspicious; requires analyst triage; meaningful FP potential          |
| Low           | Anomalous but frequently benign; useful for correlation, not triage   |
| Informational | Telemetry enrichment; not actionable alone                            |

Set severity based on the rule's expected TP rate at deployment time, not theoretical
worst-case. A rule with high FP potential should start at Medium regardless of technique
severity, and be promoted after tuning validates signal quality.
