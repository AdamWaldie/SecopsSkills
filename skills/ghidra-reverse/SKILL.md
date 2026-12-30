---
author: Adam Waldie
name: ghidra-reverse
description: Use for free/open reverse engineering with Ghidra (headless or GUI), including decompile, cross-refs, and optional Ghidra MCP workflows when IDA is unavailable.
---
# Ghidra Reverse Engineering

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `../field-journal/precedent-reverse.md`
2. `NOW`: Confirm requirement for **Ghidra** (No IDA / Prefer open source / Batch headless)
3. `NEXT`: Read `../tool-index.md` to locate ghidra / ghidra-mcp paths
4. `NEXT`: If tools are missing → bootstrap `ghidra-mcp` (if manifest supports it) or follow manual steps to install Ghidra
5. `ACT`: Import sample → Auto-analyze → Export key function decompilation

## Applicable Scenarios

- Primary reverse engineering entry point when IDA licenses are unavailable
- Batch headless analysis / decompilation in CI environments
- Automation of Ghidra scripts (Java/Python Jython/PyGhidra)
- Integration with `binary-diff` / `patch-diff-exploit` via ghidriff

## Division of Labor with IDA

| Requirement | Priority |
|---|---|
| Deep dive with existing IDA MCP | `ida-reverse/` |
| Open source / Batch / Educational use | **This skill** |
| CLI-only quick reconnaissance | `radare2/` |

## Workflow

### 1. Project and Automated Analysis

```text
□ Create Project → Import file → Analyze (Default Analyzer)
□ Record language/compiler identification results and base address
□ Mark entry points, export tables, and string xrefs
```

### 2. Key Functions

```text
□ Cross-reference from strings / imported APIs
□ Restore algorithm in Decompilation window
□ Rename functions/variables; write Plate comments
□ If dynamic analysis is needed, hand off to Frida/GDB (see reverse-engineering dynamic chapter)
```

### 3. Headless (Batch Processing)

```bash
# Example: analyzeHeadless path varies by installation; MUST retrieve from tool-index
analyzeHeadless /path/to/project Proj -import sample.bin -postScript ExportDecomp.py
```

### 4. MCP (If Configured)

```text
□ Confirm ghidra MCP port (commonly 8765, subject to tool-index)
□ Use MCP tools to fetch decompilation / xrefs; do not guess the port
```

## Toolchain

| Tool | Purpose | Bootstrap |
|---|---|---|
| Ghidra | Primary decompiler | Manual release / Package manager |
| ghidra-mcp | AI bridge | Bootstrap capability name `ghidra-mcp` |
| ghidriff | Patch diffing | See `patch-diff-exploit` |

## References

- `references/ghidra-cheatsheet.md`
- `../ida-reverse/` `../radare2/` `../binary-diff/`

## Routing Context

**Upstream**: MASTER R22  
**Downstream**: Dynamic verification → Frida/GDB; Exploitation → `pwn-chain`  
**Peer**: `ida-reverse` (Commercial deep dive)

## Task Completion Self-Check

- [ ] Is the process based on real Ghidra/tool-index paths?
- [ ] Are function addresses and renames annotated?
- [ ] Are steps reproducible?
- [ ] Is there a Checklist / journal?
