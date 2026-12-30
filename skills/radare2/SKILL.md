---
author: Adam Waldie
name: radare2
description: |
  Use this skill whenever the user wants to analyze binaries with radare2/r2 from the command line, including reverse engineering, disassembly, function analysis, strings/import inspection, patching, binary diffing, hex inspection, or r2 scripting. Also use it when the user mentions PE/ELF/Mach-O/DEX/WASM files together with CLI analysis, `rabin2`, `rasm2`, `radiff2`, `r2pipe`, or asks for radare2 command help on Windows/Linux/macOS.
---
# radare2

Binary analysis skills for the `radare2` CLI. Focuses on completing reconnaissance, analysis, navigation, export, and lightweight modification directly via the command line without relying on a GUI.

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `../field-journal/precedent-reverse.md` — Confirm that operations for this skill are authorized and routine.
2. `NOW`: Verify if the current task falls within the scope of this skill.
3. `NEXT`: Read `../tool-index.md` to validate tool availability and actual paths.
4. `NEXT`: If a tool is missing, invoke bootstrap; do not guess paths.
5. `ACT`: Enter the first step of the "workflow" and execute it; do not stop at the confirmation state.

## Scope of Application

Prioritize using this skill when the user has these intents:

- Analyzing files such as `exe`, `dll`, `so`, `elf`, `apk`, `dex`, `wasm` using `r2` / `radare2`.
- Asking how to use `rabin2`, `rasm2`, `radiff2`, `rahash2`, or `rax2`.
- Requiring command-line disassembly, viewing functions, strings, imports/exports, cross-references, or applying patches.
- Needing to write `radare2` batch commands, `-c` automation commands, or `r2pipe` scripts.

If the user explicitly requests GUI reverse engineering, Hex-Rays style pseudo-code, or an IDA workflow, prioritize `ida-reverse`. If it is web-based JS reverse engineering, prioritize `reverse-engineering`.

## Environment Verification First

Do not assume `r2` is available first. Check:
```powershell
r2 -v
rabin2 -v
```
If not installed, check common installation locations or prompt for installation.

Common Windows executables:

- `radare2.exe`
- `rabin2.exe`
- `rasm2.exe`
- `radiff2.exe`
- `rahash2.exe`
- `rax2.exe`
- `r2pm.exe`

## Built-in Resources

This skill includes two built-in resources; prioritize reusing them rather than constructing a new set of duplicate commands each time.

### `scripts/recon.ps1`

A standard reconnaissance script suitable for the initial overview analysis. It will output:

- Basic information
- Sections
- Imports
- Exports
- Strings
- Optional `r2 -A` automated analysis summary

Invocation method:
```powershell
powershell -File "<skill-root>\radare2\scripts\recon.ps1" -TargetPath "C:\path\to\sample.exe"
```
If you need to include automatic analysis with `r2`:
```powershell
powershell -File "<skill-root>\radare2\scripts\recon.ps1" -TargetPath "C:\path\to\sample.exe" -RunAnalysis
```
### `references/cheatsheet.md`

When you need more command details, common scenario templates, or want to quickly recall syntax, read this cheat sheet instead of guessing from memory.

## Known Issues

### Occasional `.sdb` Missing Alerts on Windows

Certain PE files may trigger alerts similar to the one below during `rabin2` reconnaissance:
```text
ERROR: Cannot find ...\share\format\dll\*.sdb
```
If the subject output still returns normally, it generally does not affect the core reconnaissance conclusion; proceed with further analysis without hesitation. Do not immediately deem the analysis failed solely due to such ancillary alerts.

## Fundamental Principles

### 1. Reconnaissance Before Deep Dive

Do not perform full automated analysis immediately. First, use lightweight commands to confirm file type, architecture, entry point, strings, and import tables before deciding whether to proceed with `aaa`, `aaaa`, or targeted analysis.

### 2. Prioritize Minimal Sufficient Commands

`radare2` offers numerous commands; users typically only need the shortest path:

- View file information: `rabin2 -I`
- View strings: `rabin2 -z`
- View imports/exports: `rabin2 -i` / `rabin2 -E`
- Interactive analysis: Run `r2 <file>` first, then execute local commands

### 3. Exercise Caution Before Modifying

If the user intends to patch a binary:

- Default to read-only mode: `r2 <file>`
- Only use write mode (`r2 -w <file>`) or session flag `oo+` when modification is explicitly required
- Inform the user of risks before modifying to avoid accidental overwriting of the original file

## Common Workflows

## Workflow 1: Quick Reconnaissance

Suitable for when you first receive a binary file.

### Hard Gates (MUST — Failure prohibits entry into Workflow 2 and subsequent steps)

For binaries containing import tables (PE/ELF/Mach-O), **MUST** complete import table verification and establish Evidence before proceeding to function-level analysis or dynamic steps:

1. Execute `rabin2 -i <sample>` (or the imports section from `recon.ps1` output); for DLL/SYS, additionally **MUST** execute `rabin2 -E` and record `E-exports`.
2. Write the complete/categorized import table results into Evidence (suggested ID: `E-imports` or `E-triage-imports`), including at least:
   - Reproduction command (`repro_command`)
   - Summary of key import categories: Network / File / Encryption / Process Injection / Registry / Other Suspicious APIs
   - If the import table is empty, parsing fails, or tools error: **MUST** record the failure phenomenon and raw output as Evidence; **do not silently skip**
   - If the import table is "too clean" (only basic DLLs): **MUST** note suspicion of dynamic loading; **SHOULD** transition to dynamic API capture
3. For .NET or similar binaries lacking traditional IAT: **MUST** use equivalent anchors (dnSpy/IL/Metadata summary) and write them into the same Evidence semantic slot; **prohibit** skipping this step
4. Sample with shell protection requiring IAT repair: Use ImportREC (or equivalent) for x86, Scylla (or equivalent) for x64. If repair fails, **MUST** record `E-iat-repair-fail` and transition to dynamic API breakpoints; **prohibit** endlessly struggling on static IAT (see `reverse-engineering/references/re-agent-workflow.md` §1.2)
5. When the user explicitly requests "redo import table check / recheck imports / redo IAT": **MUST** re-execute the specifically named step itself (if blocked, first pass the feasibility gate: state prerequisites + request confirmation; if forced, mark `quality=unreadable`); **prohibit** substituting unrelated steps to falsely claim completion

Before recording import table (or legal equivalent anchor / IAT bypass failure) Evidence: **MUST NOT** claim "basic reconnaissance complete"; **MUST NOT** enter deep-dive conclusions of Workflow 2+.
```powershell
powershell -File "<skill-root>\radare2\scripts\recon.ps1" -TargetPath "sample.exe"
```
If you only need to run a minimal manual command, use:
```powershell
rabin2 -I sample.exe
rabin2 -z sample.exe
rabin2 -i sample.exe
rabin2 -E sample.exe
```
Focus Areas:

- File formats, bit depth, architecture, platform
- Entry point addresses
- Suspicious strings: URLs, paths, error messages, registry keys, command-line arguments
- Imported functions: network, file operations, encryption, process injection, registry access (**MUST be logged to Evidence; see the hard gate above**)

## Workflow 2: Interactive Analysis Function
```powershell
r2 sample.exe
```
Upon entry:
```text
aaa          # General Autoanalysis
afl          # List Functions
iz           # List Strings
iS           # Section
is           # Column symbol
s entry0     # Jump to the entrance.
pdf          # Invert Current Functions
VV           # Enter visual mode (if the terminal fits)）
q            # Quit
```
Notes:

- Prioritize `aaa` by default; do not start with the heavier `aaaa`.
- If the sample is large or analysis is slow, analyze only near the entry point first, then manually expand.

## Workflow 3: Locate main / key logic
```text
afl~main
afl~sym.
iz~http
iz~error
axt <addr>
```
Approach:

- Start with `main`, entry points, and string references.
- Use `axt` to find who references a specific string or address.
- Once the reference point is identified, use `s <addr>` and `pdf`.

## Workflow 4: Hexadecimal and Memory Inspection
```text
px 64        # Current Address Start 64 Byte hexadecimal
pd 20        # Invert 20 Command
psz          # Read the current address string
pxa          # A more friendly hexadecimal view
```
## Workflow 5: Binary Patch

Use only when the user explicitly requests file modification:
```powershell
r2 -w sample.exe
```
Upon entry, for example:
```text
s 0x401000
wa nop
wa jmp 0x401050
wq
```
Common write operations:

- `wa <asm>`: Write assembly
- `wx <hex>`: Write raw bytes
- `wq`: Write and exit

It is recommended to back up the original file before making changes. If the user does not mention backing up, remind them at least once.

## Workflow 6: Non-interactive automation

Suitable for one-time result output:
```powershell
r2 -A -q -c "afl;iz;ii;q" sample.exe
```
Common parameters:

- `-A`: Automatically analyze on startup
- `-q`: Quiet mode
- `-c`: Execute command string

If there are many commands, prioritize organizing them into a readable order; avoid inserting excessively long strings that are difficult to maintain.

It is generally recommended to first use the built-in reconnaissance scripts as a foundation, then decide whether to supplement with custom commands.

## Common sub-tools

### `rabin2`

Suitable for extracting static information:
```powershell
rabin2 -I sample.exe   # Basic information
rabin2 -S sample.exe   # Section
rabin2 -s sample.exe   # Symbol
rabin2 -i sample.exe   # Import
rabin2 -E sample.exe   # Export
rabin2 -z sample.exe   # String
rabin2 -zz sample.exe  # More detailed string
```
### `rasm2`

Suitable for quick assembly/disassembly:
```powershell
rasm2 -d "9090"
rasm2 -a x86 -b 64 "xor eax, eax"
```
### `radiff2`

Suitable for comparing two binaries:
```powershell
radiff2 old.exe new.exe
radiff2 -C old.exe new.exe
```
### `rahash2`

Suitable for computing hashes:
```powershell
rahash2 -a md5 sample.exe
rahash2 -a sha256 sample.exe
```
### `rax2`

Suitable for base conversion and encoding/decoding:
```powershell
rax2 0x401000
rax2 4198400
rax2 -s hello
```
## Recommended Analysis Order

When encountering an unknown sample, follow this sequence:

1. `rabin2 -I` to check format, architecture, and entry point
2. `rabin2 -z` to examine strings
3. `rabin2 -i` to inspect imported functions — **MUST + Evidence (hard gate, see Workflow 1)**
4. If interactive analysis is required, proceed to `r2` (only after Step 3's Evidence has been saved)
5. First run `aaa`, then `afl` / `iz` / `pdf`
6. Locate key functions gradually through string references, import calls, and entry flow

The benefit of this order is low noise and rapid establishment of direction. Step 3 is not an optional optimization; it is a hard gate before deep diving.

## Windows Considerations

- If paths contain spaces, commands must be correctly quoted
- If `r2` cannot be found in the current terminal, the `PATH` may have just been updated; try opening a new terminal
- Some samples require administrator permissions to read, but do not proactively elevate privileges unless the user explicitly requests it
- Before performing dynamic debugging on suspicious samples, confirm user intent to avoid accidental operations

## Output Style

When the user does not just want commands but actual file analysis:

- First provide a summary of reconnaissance results
- Then list key evidence: strings, imports, functions, addresses
- Finally offer next steps or suggestions for deeper analysis

Do not simply list commands without explaining why they are being used.

## Typical Request Examples

### Example 1: Analyze an exe

User: `Help me see what this exe does, just use radare2`

Handling process:

1. Use `rabin2 -I/-z/-i`
2. Determine if entering `r2` is necessary
3. Deep dive into entry points and key string references using `aaa`, `afl`, `pdf`

### Example 2: Find where a string is called

User: `In which function is this error string triggered?`

Handling process:

1. Use `iz~keyword` to find the string address
2. Use `axt <addr>` to find references
3. Jump to the reference point with `s <addr>` then run `pdf`

### Example 3: Change a jump

User: `Change this jne to je`

Handling process:

1. First confirm the target address
2. Explicitly inform that write mode will be entered
3. Use `wa je <target>` or directly `wx`
4. Re-assemble and verify after modification

## Practices to Avoid

- Do not treat `radare2` as a tool with only the `aaa` command
- Do not enter write mode on user files without explaining risks
- Do not draw conclusions before performing basic reconnaissance
- **Prohibit skipping import table checks** (`rabin2 -i` / recon imports): No step may proceed without writing Evidence; if the user requests redoing the import table, prohibit changing it to other steps
- **Probit IAT repair failure from static dead-end**: Record `E-iat-repair-fail` and switch to dynamic analysis; prohibit using ImportREC exclusively on 64-bit samples
- Do not mislead web JS reverse engineering into this skill; that falls under `reverse-engineering`

## References

- Command cheat sheet: `references/cheatsheet.md`
- Standard reconnaissance script: `scripts/recon.ps1`

## radare2-skills Ecosystem

The `radare2-skills` project (`radareorg/radare2-skills`) provides a more complete ecosystem of tools and workflows:

- **r2xsql**: SQL queries for binary import tables / strings / functions
- **r2mcp / r2http**: MCP tools and HTTP stateful command channels
- **radius2**: Symbolic execution, symbolic dynamic analysis
- **r2pm**: Plugin management and extensions
- **decompiler plugins**: Radare2 plugin mechanism

**Usage Strategy**:
- When the user mentions `r2xsql`, `r2mcp`, `r2http`, `radius2`, `r2pm`, `rabin2`, `rasm2`, `radiff2`, `rahash2`, or `rax2`, prioritize routing to this skill (`radare2/SKILL.md`)
- These tools are ecosystem accelerators but **cannot bypass**: authorization gates, `tool-index` validation, Evidence import, and write mode confirmation
- Provide minimal reproducible command examples:
  - `r2xsql -s <file> -q "SELECT ..."`
  - `curl.exe -sS --data-binary 'aaa' http://127.0.0.1:9393/cmd`
  - `radius2 -p <binary> ...`
  - `r2pm -ci <plugin>`

This skill maintains its original hard gates and evidence chain integrity, prohibiting any skip of authorization or Evidence steps.

---

## Routing Context

**Upstream Entry**: `skills/SKILL.md` (Master control), `routing.md`
**Upstream Alternative**: `ida-reverse/` (Upgrade to IDA when decompilation/pseudocode is needed)
**Downstream Exit**:
- Requires dynamic analysis → `reverse-engineering/tools-dynamic.md` (Frida/GDB)
- Requires deep decompilation → `ida-reverse/`
- PAT discovery of interesting strings requiring cross-reference → `ida-reverse/` (IDA's xref is more powerful)

**Peer-associated Modules**: `ida-reverse/` (Complementary: r2 reconnaissance is fast, IDA decompilation is deep)

## On-Demand Bootstrap

This skill's entry script has been integrated into the unified bootstrap system. If radare2 is missing, it will not error directly but will attempt automatic installation instead.

### Automation Capability Boundaries

| Tool | Auto-installable | Installation Method | Notes |
|------|-----------------|--------------------|-------|
| r2 | ✓ | GitHub Release ZIP (w64) | Automatically downloads and extracts to `%USERPROFILE%\Tools\radare2\` |
| rabin2 | ✓ | Same (included in radare2 package) | — |
| rasm2 | ✓ | Same | — |
| radiff2 | ✓ | Same | — |
| rahash2 | ✓ | Same | — |
| rax2 | ✓ | Same | — |

### Bootstrap Triggers

- `scripts/recon.ps1`: Automatically calls `bootstrap-reverse.ps1` when `rabin2` or `r2` is missing

### On Bootstrap Failure

If automatic installation fails (network issues, GitHub API rate limits, etc.), the script will throw a clear error with a manual installation link.

Manual Installation: Download `radare2-*-w64.zip` from https://github.com/radareorg/radare2/releases, extract to `%USERPROFILE%\Tools\radare2\`, and ensure the `bin\` directory is in PATH.

## Task Completion Self-Check (MUST pass before claiming completion)

- [ ] Did I execute every step in the workflow (rather than just reading)?
- [ ] Was the import table check executed and Evidence written (E-imports / E-triage-imports or .NET equivalent)? Do DLL/SYS files contain E-exports?
- [ ] Was IAT repair failure recorded as `E-iat-repair-fail` and switched to dynamic analysis? If redoing is requested, does it return to the same step?
- [ ] Did I use real tool paths based on `tool-index`?
- [ ] Did I produce reproducible evidence (commands/scripts/screenshots/reports)?
- [ ] Did I complete and rewrite the Checklist items required by RULES?
