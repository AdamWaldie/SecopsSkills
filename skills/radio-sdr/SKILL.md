---
author: Adam Waldie
name: radio-sdr
description: Use for authorized RF/SDR security research including signal identification, replay feasibility study in shielded labs, and wireless protocol analysis outside classic Wi-Fi.
---
# RF / SDR Security Research

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: **Spectrum and transmission are strictly regulated by law**; only authorized bands, shielded rooms, or experimental targets are permitted.
2. `NOW`: Clearly define the scope regarding equipment, frequency bands, and whether transmission is allowed (default: receive-only).
3. `ACT`: Receive-only identification → Demodulation analysis → Laboratory reproduction evaluation.

## Applicable Scenarios

- Wireless remote controls/sensors and other non-Wi-Fi RF (authorized)
- ADS-B/remote control protocol research (legal reception only)
- Distinction from `wifi-wireless`: This skill focuses on **general-purpose SDR RF**; Wi-Fi attacks/exploits should follow R29.

## Workflow

```text
□ Regulatory and licensing confirmation
□ Receive-only: Identify center frequency and modulation
□ GNU Radio / URH analysis
□ Replay only in shielded room with written permission
□ Conclusion focus: Potential for unauthorized control / Hardening recommendations
```

## Toolchain

| Tool | Purpose |
|------|---------|
| RTL-SDR / HackRF (Compliant) | Receive/transmit hardware |
| URH / GNU Radio | Analysis |
| Inspectrum | Signal visualization |

## References

- `references/sdr-lab-rules.md`
- `../wifi-wireless/` `../ot-ics/` `../hardware-security/`

## Routing Context

**Upstream**: MASTER R38  
**MUST NOT**: Interfere with public communications or transmit without authorization.

## Task Completion Self-Check

- [ ] Is receive-only the default, and are regulatory boundaries documented?
- [ ] Checklist completed?
