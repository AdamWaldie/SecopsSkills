---
author: Adam Waldie
name: digital-forensics
description: Use for authorized digital forensics including memory dumps, disk timelines, PCAP investigation, artifact triage, and IR evidence preservation.
---
# Digital Forensics & IR Artifacts

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `../field-journal/precedent-pentest.md` or the organization's IR authorization guidelines.
2. `NOW`: Confirm this is **forensic/tracing** rather than offensive scanning.
3. `NOW`: Establish a case; prioritize read-only copies of evidence (write-protect original media).
4. `NEXT`: Consult tool-index; tools like Volatility often require manual execution.
5. `ACT`: Preserve hashes → build timeline → capture key artifacts.

## Applicable Scenarios

- Memory dump analysis (Volatility 2/3)
- Disk/E01/dropped file timelines
- PCAP tracing and protocol reconstruction (can be combined with `protocol-reverse/`)
- Host artifacts: Prefetch, Shimcache, Event Log, Browser History
- Incident Response IOC extraction (combine with `malware-analysis/` / `threat-hunting/`)

## Workflow

### 1. Preservation

```text
□ Calculate SHA256; record timezone and collection commands
□ Work on a copy; keep original media read-only
□ Write chain of custody notes to the timeline
```

### 2. Memory

```bash
vol -f mem.dmp windows.info
vol -f mem.dmp windows.pslist
vol -f mem.dmp windows.netscan
vol -f mem.dmp windows.cmdline
```

### 3. Host Artifacts

```text
□ Event Logs: Security / PowerShell / Sysmon
□ Persistence: Run keys, Services, Scheduled Tasks, WMI
□ Execution traces: Amcache, Prefetch, BAM
```

### 4. Network

```text
□ tshark for session and DNS statistics
□ Export suspicious flows → protocol-reverse or malware C2 analysis
```

## Toolchain

| Tool | Purpose |
|------|---------|
| Volatility 3 | Memory |
| Timeline Explorer / Plaso | Super timeline |
| tshark | PCAP |
| Eric Zimmerman's toolset | Windows artifacts |
| Autopsy / FTK Imager | Disk |

## References

- `references/forensics-triage.md`
- `../malware-analysis/` `../threat-hunting/` `../protocol-reverse/`

## Routing Context

**Upstream**: MASTER R25  
**Downstream**: Malicious sample deep dive → malware-analysis; Rules → threat-hunting

## Task Completion Self-Check

- [ ] Are hashes preserved and copy strategy documented?
- [ ] Is the timeline verifiable?
- [ ] Are IOCs declassified/graded appropriately?
- [ ] Checklist completed?
