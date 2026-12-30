---
author: Adam Waldie
name: go-rust-reverse
description: Use for reverse engineering stripped Go and Rust binaries including runtime recognition, pclntab/moduel data recovery, panic strings, and idiomatic decompilation recovery.
---
# Go / Rust Binary Reverse Engineering

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `../field-journal/precedent-reverse.md`
2. `NOW`: Confirm the sample is a Go/Rust compiled product (`file`/string/runtime features)
3. `NEXT`: Check availability of GoReSym / related plugins
4. `ACT`: Runtime identification → Symbol/Metadata recovery → Business logic extraction

## Applicable Scenarios

- Stripped-symbol Go malware/tools
- Rust binaries driven by panic strings for analysis
- Language-specific methods complementary to general IDA/Ghidra usage

## Workflow

### Go

```text
□ Identify go.buildid, runtime symbol remnants, pclntab
□ Recover function names via GoReSym / redress / IDA Go plugin
□ Note the morphology of interface, slice, and string structures during decompilation
□ Network/crypt library paths: crypto/* net/http
```

### Rust

```text
□ Panic strings, rust_begin_unwind, crate path implications
□ Code bloat caused by generic instantiation; locate string xrefs first
□ Async/tokio state machines require cross-reference analysis
```

### Dynamic

```text
□ Frida remains usable; note Go stack and scheduling nuances
□ Prioritize logging and configuration strings for breakpoints
```

## Toolchain

| Tool | Purpose |
|------|---------|
| GoReSym | Go metadata |
| IDA/Ghidra + Go/Rust plugins | Decompilation |
| radare2 | Quick string extraction |
| strings / rabin2 | Triage |

## References

- `references/go-rust-notes.md`
- `../reverse-engineering/go-reverse.md`, `../ida-reverse/`, `../ghidra-reverse/`
- seed: `field-journal/seed-002_go-malware-stripped.md`

## Routing Context

**Upstream**: MASTER R33  
**Downstream**: Malware analysis flow `malware-analysis`; General RE `reverse-engineering`

## Task Completion Self-Check

- [ ] Have critical function names or equivalent mappings been recovered?
- [ ] Has language runtime evidence been annotated?
- [ ] Checklist complete?
