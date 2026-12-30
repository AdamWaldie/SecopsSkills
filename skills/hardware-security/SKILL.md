---
author: Adam Waldie
name: hardware-security
description: Use for authorized hardware and embedded interface security research including UART/JTAG discovery, debug pad triage, secure boot overview, and offline firmware extraction support.
---
# Hardware / Embedded Interface Security

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Confirm **physical access authorization** and device ownership.
2. `NOW`: ESD/Power safety; default to read-only probing.
3. `NEXT`: Joint firmware-pentest for image analysis.
4. `ACT`: Identify casing and debug interfaces → consoles → extract.

## Applicable Scenarios

- Discovery of UART / JTAG / SWD debug ports.
- Boot logs, root shell access, boot interruption.
- Coordination with disassembly to extract Flash.
- Feasibility assessment for secure boot/encrypted Flash (non-destructive preferred).

## Workflow

```text
□ Disassemble authorized device; photograph and label test points.
□ Use multimeter to locate GND/VCC/TX/RX; verify logic levels 1.8V/3.3V/5V.
□ Read-only UART logs via USB-TTL; record baud rate.
□ JTAG: Enumerate IDCODE; assess if locked.
□ Extract image → handoff to firmware-pentest / ghidra.
```

## Toolchain

| Tool | Purpose |
|------|---------|
| USB-TTL / logic analyzer | UART |
| J-Link / CMSIS-DAP | Debugging |
| bus pirate / flipper (lab) | Multi-protocol |
| binwalk / flashrom | Extraction |

## References

- `references/debug-interface-triage.md`
- `../firmware-pentest/` `../ot-ics/`

## Routing Context

**Upstream**: MASTER R34  
**MUST NOT**: Unauthorized disassembly or damage to others' devices.

## Task Completion Self-Check

- [ ] Are interface voltages and pin diagrams documented?
- [ ] Is the image hash preserved?
- [ ] Checklist completed?
