---
author: Adam Waldie
name: binary-diff
description: "Use for binary comparison and symbol migration between versions, such as deriving missing kernel symbols from an older release, moving function names after an update, or finding new offsets. Compare structured differences with an LLM and programmatic input and output. Triggers include symbol migration, BinDiff, missing PDBs, function offset migration, and version comparison."
---
# Cross-Version Symbol Migration (Binary Diff)

## ACTION REQUIRED (Execute Immediately After Reading)

1. `NOW`: Read `../field-journal/precedent-reverse.md` — Confirm that this skill's operation is authorized and routine.
2. `NOW`: Verify whether the current task falls within the scope of this skill.
3. `NEXT`: Read `../tool-index.md` to validate tool availability and actual paths.
4. `NEXT`: If a tool is missing, invoke bootstrap; do not guess paths.
5. `ACT`: Enter the first step of the "Workflow" and execute it; do not stop at the confirmation state.

## Scope of Application

Use this skill when the task belongs to one of the following scenarios:

1. **Kernel/Driver Missing PDB** — Old symbol versions for `ntoskrnl.exe` exist, but new PDBs have been delisted by Microsoft; use old symbols to derive addresses for new non-exported functions.
2. **Post-Update Symbol Migration** — A program has been reverse-engineered before, but it has been updated; migrate the old results in bulk without re-reverse-engineering.
3. **Protection Mechanism Updates** — Old versions have complete reverse-engineering results; new versions require rapid localization of the same function's new offsets.
4. **Any "Old Symbols Available + New Symbols Missing" Binary Comparison Scenario**

### Division of Labor with Other Skills

| Scenario | Tool to Use |
|----------|-------------|
| Reverse-engineering a binary from scratch | `ida-reverse/` or `radare2/` |
| Migrating old results to a new version | **This skill** |
| Comparing two completely different binaries | BinDiff / Diaphora (traditional tools) |

### Core Advantages

Compared to traditional approaches:

| Approach | Cost for 200 Functions | Time | Accuracy |
|----------|------------------------|------|----------|
| Manually comparing two IDA windows | Free but extremely time-consuming | Hours | High |
| BinDiff automatic matching | Free | Fast | Medium (fails when structural changes are large) |
| Fully delegating to an Agent (CC/Codex) | 50-100 CNY | Slow | High |
| **This skill (LLM batch comparison)** | **~1 CNY** | **~10 seconds/function** | **High** |

## Core Principles
```text
Old (indicated) version of function）
    ↓                              ↓
Export Inverse + Hypocrite Export Backset + Hypocrite
    ↓                              ↓
    └──────── LLM Structure Match ────────┘
                    ↓
         Output YAML（Symbol Map）
                    ↓
         Program Resolution → Batch to new edition IDB
```
Key Points:
- The prompt is a fixed template filled programmatically.
- Input and output formats are standardized and parsed programmatically.
- The LLM's sole responsibility is to "compare two code snippets and identify their correspondence."
- Time and token costs are minimal.

## Prompt Template

### Standard Comparison Prompt
```text
I have disassembly outputs and procedure code of the same function.

This is the function for reference:

**Disassembly for Reference**
```c
{disasm_for_reference}
```

**Procedure code for Reference**
```c
{procedure_for_reference}
```

This is the function you need to reverse-engineering:

**Disassembly to reverse-engineering**
```c
{disasm_code}
```

**Procedure code to reverse-engineering**
```c
{procedure}
```

What you need to do is to collect all references to "{symbol_name_list}" in the function you need to reverse-engineering and output those references as YAML.

Example:
```yaml
found_vcall: # This is for indirect call to virtual function or virtual function pointer fetching.
  - insn_va: '0x180777700' # Always be the instruction with displacement offset
    insn_disasm: call [rax+68h] # Always be the instruction with displacement offset
    vfunc_offset: '0x68'
    func_name: ILoopMode_OnLoopActivate
  - insn_va: '0x180777778' # Always be the instruction with displacement offset
    insn_disasm: mov rax, [rax+80h] # Always be the instruction with displacement offset
    vfunc_offset: '0x80'
    func_name: INetworkMessages_GetNetworkGroupCount

found_call: # This is for direct call to non-virtual regular function.
  - insn_va: '0x180888800'
    insn_disasm: call sub_180999900
    func_name: CLoopMode_RegisterEventMapInternal
  - insn_va: '0x180888880'
    insn_disasm: call sub_180555500
    func_name: CLoopMode_SetSystemState

found_funcptr: # This is for non-virtual regular function pointer.
  - insn_va: '0x180666600' # Must load/reference the function pointer target address
    insn_disasm: lea rdx, sub_15BC910 # Must load/reference the function pointer target address
    funcptr_name: CLoopMode_OnClientPollNetworking

found_gv: # This is for reference to global variable.
  - insn_va: '0x180444400'
    insn_disasm: mov rcx, cs:qword_180666600 # Must load/reference the global variable
    gv_name: g_pNetworkMessages
  - insn_va: '0x180333300'
    insn_disasm: lea rax, unk_180222200 # Must load/reference the global variable
    gv_name: s_EventManager

found_struct_offset: # This is for reference to struct offset. NOTE THAT virtual function pointer should not be here! virtual function pointer should ALWAYS be in found_vcall !
  - insn_va: '0x1801BA12A' # Always be the instruction with displacement offset
    insn_disasm: mov rcx, [r14+58h] # Always be the instruction with displacement offset
    offset: '0x58'
    size: 8
    struct_name: CResourceService
    member_name: m_pEntitySystem
```

If nothing found, output an empty YAML. DO NOT output anything other than the desired YAML. DO NOT collect unrelated symbols.
```
### Variable Descriptions

| Variable | Source | Description |
|----------|--------|-------------|
| `{disasm_for_reference}` | Legacy IDA export | Signed disassembly |
| `{procedure_for_reference}` | Legacy IDA export | Signed pseudocode |
| `{disasm_code}` | New IDA export | Unsigned disassembly |
| `{procedure}` | New IDA export | Unsigned pseudocode |
| `{symbol_name_list}` | Extracted from legacy | List of symbols to locate in the new version |

## Workflow

### Full Process
```text
Step 1: Data set
  - Load old binary to IDA（Yes. PDB/Symbol）
  - New Binary Loaded to IDA（No symbol）
  - Found the same anchor function in both versions (export function, string reference, etc.)）

Step 2: Batch Export
  - Export from old version: Inverse compilation of anchor function + Hypocrisy code (including symbol name)）
  - Export from new edition: Inverse of the same anchor function + Hypocrite (no symbol name)）

Step 3: LLM - Yeah.
  - Use it. prompt Template Filling Data
  - Call LLM API（Recommendations：deepseek Big, cheap, super-utility. gpt）
  - Parsing Returned YAML

Step 4: Apply Results
  - Will YAML , and apply the symbol map batch to the new version IDB
  - Use it. idapro_rename or IDAPython Script Batch Rename

Step 5: Organisation
  - The first-round migration function becomes a new anchor
  - Enter these functions and continue to compare internal calls
  - Repeat until all target functions are overwritten
```
### Anchor Selection Strategy

| Anchor Type | Reliability | Description |
|---------|--------|---------|
| Exported Functions | Highest | Name remains unchanged; address may vary |
| String References | High | String content remains unchanged; reference location may vary |
| Constants/Magic Numbers | Medium | Feature values remain unchanged |
| Code Patterns | Medium | Function structure is similar but addresses change completely |

### Batch Processing Recommendations

- Process 1 function at a time (to avoid context explosion)
- Use deepseek for medium-sized functions (<200 lines)
- Use gpt-4o or claude for very large functions (>500 lines)
- Increase speed with concurrent calls (10–20 concurrency)
- Cache results to avoid redundant calls

## Output Format

### Five Symbol Types in YAML Output

| Type | Meaning | Key Fields |
|------|---------|------------|
| `found_vcall` | Virtual function call (indirect call) | `vfunc_offset`, `func_name` |
| `found_call` | Direct function call | `insn_va`, `func_name` |
| `found_funcptr` | Function pointer reference | `insn_va`, `funcptr_name` |
| `found_gv` | Global variable reference | `insn_va`, `gv_name` |
| `found_struct_offset` | Structure offset reference | `offset`, `struct_name`, `member_name` |

### Post-Processing Actions
```text
found_call → idapro_rename(addr=call_target, name=func_name)
found_vcall → idapro_set_comments(addr=insn_va, comment="vcall: {func_name} @ +{offset}")
found_funcptr → idapro_rename(addr=funcptr_target, name=funcptr_name)
found_gv → idapro_rename(addr=gv_addr, name=gv_name)
found_struct_offset → idapro_set_comments(addr=insn_va, comment="{struct_name}.{member_name}")
```
## Typical Scenario Examples

### Scenario 1: ntoskrnl.exe Missing PDB
```text
Existing：ntoskrnl.exe 10.0.26100.2000 + Complete PDB
Objective：ntoskrnl.exe 10.0.26100.2605（PDB - Down!）
Requirements: positioning PspSetCreateProcessNotifyRoutine _Other Organiser

Steps：
1. Load both versions to IDA
2. Export Functions Found PsSetCreateProcessNotifyRoutine（Both versions.）
3. It's on the old edition. PspSetCreateProcessNotifyRoutine（Symbol）
4. It's on the new edition. sub_140822108（No symbol）
5. LLM I can see it.：sub_140822108 = PspSetCreateProcessNotifyRoutine
6. Batch Application
```
### Scenario 2: Migration After Application Update
```text
Existing：target.exe v1.0 complete reverse result（200+ Function named）
Objective：target.exe v1.1（All symbols lost）
Demand: lot migration 200 Function Name

Steps：
1. Export inverse compilation of all named functions from old versions+Hypocrite
2. Export function in new edition/String found corresponding anchor
3. Batch Call LLM - Yeah.
4. Parsing YAML，Batch rename
5. Into the trajectories.
```
## LLM Selection Recommendations

| Model | Suitable Scenarios | Cost | Speed |
|-------|-------------------|------|-------|
| DeepSeek V3 | Small/medium functions (<200 lines), batch processing | Very Low | Fast |
| GPT-4o | Large functions, complex control flow | Medium | Fast |
| Claude Sonnet | Medium/large functions requiring reasoning | Medium | Fast |
| Claude Opus | Extremely complex functions requiring deep understanding | High | Slow |

**Recommended Strategy**: Default to DeepSeek; automatically upgrade if context limits are exceeded or results are inaccurate.

## Precautions

- **Do not feed the entire binary to the LLM** — Compare only one function at a time.
- **Anchors must be reliable** — If the anchor is incorrect, all subsequent work is wasted.
- **Results require manual spot checks** — The LLM is not 100% accurate; verify critical symbols.
- **Cache intermediate results** — Avoid repeated calls and token waste.
- **Watch context limits** — Very large functions (>1000 lines of disassembly) need splitting or a model with larger context windows.

---

## On-Demand Bootstrap

### Tool Dependencies

| Tool | Purpose | Auto-installable |
|------|---------|------------------|
| IDA Pro | Export disassembly/pseudocode | ✗ (Commercial software) |
| Python | Script execution, API calls | ✓ |
| PyYAML | Parse YAML returned by LLM | ✓ (`pip install pyyaml`) |
| LLM API | Execute comparison | Requires API key |

### Notes

This skill's core does not depend on installing heavy tools; it primarily relies on:
- Existing IDA Pro (managed via the `ida-reverse/` skill)
- Python + requests/httpx (for API calls)
- One LLM API endpoint

---

## Routing Context

**Upstream Entry**: `skills/SKILL.md` (Master controller), `routing.md`
**Trigger Condition**: Presence of legacy symbols/reverse engineering results requiring migration to a new version.
**Downstream Exit**:
- Requires opening the binary first → `ida-reverse/`
- Requires quick reconnaissance to confirm version differences → `radare2/`

**Peer Modules**: `ida-reverse/` (Both data export and symbol application rely on IDA).

## Task Completion Self-Check (MUST pass before claiming completion)

- [ ] Did I execute every step in the workflow (rather than just reading it)?
- [ ] Did I use real tool paths based on `tool-index`?
- [ ] Did I produce reproducible evidence (commands/scripts/screenshots/reports)?
- [ ] Did I complete and write back the Checklist items required by RULES?
