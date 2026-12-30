---
author: Adam Waldie
name: wifi-wireless
description: Use for authorized wireless security assessment including Wi-Fi capture, WPA handshake analysis, rogue AP detection research, and lab-only deauth testing.
---
# Wi-Fi / Wireless Security

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `precedent-pentest`; **Wireless attacks carry high legal risk**, requiring explicit written authorization and defined physical scope.
2. `NOW`: Clearly define target SSID/BSSID/location in the scope; prohibit scanning neighbor networks.
3. `NEXT`: Verify adapter monitor mode capabilities.
4. `ACT`: Reconnaissance → Capture → Analysis (prioritize laboratory environments).

## Applicable Scenarios

- Authorized Wi-Fi security assessment
- WPA/WPA2 handshake capture and offline analysis
- Rogue AP / Evil Twin hotspot detection research
- Enterprise wireless isolation and portal security

## Workflow

```text
□ iwconfig / airmon-ng enter monitor mode (legal environment only)
□ airodump-ng lock target BSSID channel
□ Handshake or PMKID capture (target only)
□ hashcat/aircrack offline password policy evaluation
□ Report: Encryption type, isolation status, portal bypass attempts, recommendations
```

## Toolchain

| Tool | Purpose |
|------|---------|
| aircrack-ng suite | Capture / Evaluation |
| hcxdumptool / hcxtools | PMKID extraction |
| hashcat | Password evaluation |
| Wireshark | Management frame analysis |

## References

- `references/wireless-lab-rules.md`
- `../pentest-tools/` `../attack-chain/` (related chapters)

## Routing Context

**Upstream**: MASTER R29  
**MUST NOT**: Unauthorized deauth attacks or operations on non-target customer networks.

## Task Completion Self-Check

- [ ] Is the target BSSID strictly locked?
- [ ] Are hardening recommendations provided in the report?
- [ ] Checklist completed?
