---
author: Adam Waldie
name: ot-ics
description: Use for authorized OT/ICS security assessment covering Purdue model zoning, PLC/SCADA exposure, industrial protocol discovery, and safe passive-first evaluation.
---
# OT / ICS Security

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `../field-journal/precedent-pentest.md` — **Misoperations in industrial control environments can cause physical harm.**
2. `NOW`: Written authorization must explicitly specify: Site, Subnet, and whether active scanning/writing registers is permitted.
3. `NOW`: Initiate case-init; default to **passive-first**; prohibit PLC write operations before `ready_for_act`.
4. `NEXT`: Access tool-index; most industrial control tools require manual connection to an isolated test network.
5. `ACT`: Asset and zone identification → Exposure assessment → Read-only verification.

## Applicable Scenarios

- Industrial Control / SCADA / DCS security assessments (Authorization)
- Purdue model segmentation and cross-zone channels
- Protocol exposure: Modbus, DNP3, S7, EtherNet/IP, etc.
- Engineer stations, HMIs, Historians, Jump hosts
- IT/OT convergence boundaries (Firewall rules, Data Diodes)

## Safety Ironclad Rules (MUST)

```text
MUST NOT perform the following unless explicitly authorized:
- Write coils or registers on PLCs
- Perform high-rate scanning of production OT networks
- Interrupt paths related to Safety Instrumented Systems (SIS)
Priority: Read-only identification, traffic mirroring, offline firmware/configuration analysis.
```

## Workflow

### Phase 1 — Segmentation and Assets

```text
□ Draft Purdue L0–L5 diagram: Field devices → Control → Supervision → Site DMZ → Enterprise
□ Asset inventory: PLCs/RTUs/HMIs/Engineer stations/Historians/Jump hosts
□ Protocol and port baselines (Authorized subnets only)
```

### Phase 2 — Passive and Read-Only

```text
□ SPAN/Mirrored PCAP → protocol-reverse / Industrial Control parsers in Wireshark
□ Offline audit of configuration and engineering files (TIA/RSLogix exports, etc.)
□ Record default passwords and plaintext protocols (e.g., unauthenticated Modbus) as Findings; do not write to disk or modify values.
```

### Phase 3 — Restricted Active (Authorized Only)

```text
□ Low-speed identification during maintenance windows
□ Prioritize read-only function codes
□ Capture Evidence at every step; stop immediately and report upon detecting anomalies.
```

### Phase 4 — Firmware/Patch Surface

```text
□ Map controller firmware versions to CVEs (Do not blindly flash firmware)
□ Conduct offline image analysis using joint firmware-pentest tools.
```

## Toolchain

| Tool | Purpose | Note |
|------|---------|------|
| Wireshark industrial dissectors | Passive parsing | Mirror traffic |
| Nmap NSE (Restricted) | Identification | Rate and time window constraints |
| Claroty/Nozomi, etc. | Asset discovery | Commercial or on-site |
| PLC vendor engineering software | Configuration audit | Offline preferred |
| binwalk / Ghidra | Firmware analysis | Offline only |

## References

- `references/ot-safe-assessment.md`
- `../firmware-pentest/`, `../protocol-reverse/`, `../network` via pentest-tools

## Routing Context

**Upstream**: MASTER R28  
**Downstream**: Firmware deep dive `firmware-pentest`; Protocol analysis `protocol-reverse`; IT lateral movement `windows-ad`/`attack-chain`  
**Peer**: Do not use standard web scanners with default parameters to probe OT systems.

## Task Completion Self-Check

- [ ] Is the assessment default passive/read-only and authorization boundaries documented?
- [ ] Are write operations to control loops avoided unless explicitly authorized?
- [ ] Do Findings include descriptions of physical/process impact?
- [ ] Is a Checklist/Journal maintained?
