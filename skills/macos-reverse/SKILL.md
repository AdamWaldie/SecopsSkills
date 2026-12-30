---
author: Adam Waldie
name: macos-reverse
description: Use for authorized macOS and Mach-O reverse engineering including codesign, Objective-C/Swift recovery, endpoint security surfaces, and Apple platform malware analysis.
---
# macOS / Mach-O Reverse Engineering

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `../field-journal/precedent-reverse.md`
2. `NOW`: Confirm target is macOS/Mach-O/App bundle (iOS IPA → `mobile-reverse/`)
3. `NEXT`: tool-index; jtool2/lldb, etc.
4. `ACT`: Signature and loading info → Static → Dynamic (lldb/Frida)

## Applicable Scenarios

- Mach-O executables / dylib / framework
- .app bundles, LaunchAgent/Daemon
- Objective-C / Swift symbols and runtime
- Notarization/signing, Hardened Runtime, TCC-related behavior analysis
- macOS malware static/dynamic analysis (joint with `malware-analysis`)

## Workflow

### 1. Package and Signature

```bash
file target
codesign -dv --verbose=4 target
spctl -a -vv target 2>&1
otool -L target
```

### 2. Static Analysis

```text
□ class-dump / swift-demangle / Hopper / Ghidra / IDA
□ Strings and XPC service names, TCC sensitive APIs
□ LC_LOAD_dylib dependencies and rpath
```

### 3. Dynamic Analysis

```text
□ lldb / Frida
□ fs_usage / log stream observation
□ Network: Joint with `protocol-reverse` or proxy
```

## Toolchain

| Tool | Purpose |
|------|---------|
| otool / nm / codesign | System built-in |
| Hopper / Ghidra / IDA | Decompilation |
| class-dump / dsdump | ObjC |
| Frida / lldb | Dynamic |
| jtool2 | Mach-O |

## References

- `references/macho-triage.md`
- `../mobile-reverse/` (iOS) `../ghidra-reverse/` `../malware-analysis/`

## Routing Context

**Upstream**: MASTER R31  
**Downstream**: iOS → mobile-reverse; General samples → malware-analysis

## Task Completion Self-Check

- [ ] Is signature/Hardened Runtime status recorded?
- [ ] Are there address-level/symbol-level conclusions?
- [ ] Checklist completed?
