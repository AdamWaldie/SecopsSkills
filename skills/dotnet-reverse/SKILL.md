---
author: Adam Waldie
name: dotnet-reverse
description: "Use for reverse engineering .NET assemblies and C# binaries, including NativeAOT, Sharp* tools, obfuscated programs, loaders, infostealers, and packed malware. Prefer dnSpyEx and de4dot, with dnSpy MCP for direct agent interaction. Use reverse-engineering or ida-reverse for purely native binaries."
compatibility: Requires a filesystem-based code agent or CLI with shell access, Windows host preferred (dnSpyEx Yes. Windows GUI)；Linux/macOS Available ILSpy/de4dot CLI + mono/dotnet runtime。
allowed-tools: Bash Read Write Edit Glob Grep Task WebFetch WebSearch
metadata:
  user-invocable: "false"
---
# .NET / C# Reverse Engineering Guidelines

## ACTION REQUIRED (Execute Immediately After Reading)

1. `NOW`: Verify the target is .NET managed using DIE, `file`, or CLR headers; otherwise SWITCH to `ida-reverse/` or `reverse-engineering/`.
2. `NOW`: If obfuscation is suspected → first run `de4dot` to deobfuscate, producing `*-clean.exe`, while preserving the original sample.
3. `NEXT`: Use dnSpyEx (or dnSpy MCP / `ilspycmd`) for static analysis: C# browsing + **IL View** to inspect critical logic.
4. `ACT`: For plaintext/C2 extraction, use dynamic debugging; for logic modification, prioritize **IL patching** over C# recompilation.
5. End the phase by presenting the user with 3–6 next-step menu options (including report export).

## Scope of Application

Prioritize using this skill when tasks fall into the following scenarios:

- Identify and reverse engineer .NET / C# compiled artifacts (managed PE / .exe / .dll)
- Analyze Red Team Sharp* toolchains (Rubeus, SharpHound, SharpShell, etc.)
- Deobfuscate shells from ConfuserEx, SmartAssembly, Babel, Eazfuscator, or .NET Reactor
- Reverse engineer .NET loaders, info-stealers, and RAT decryption/C2 logic
- Patch C# programs (modify conditions, constants, keygen)
- Analyze the Mono/Unity managed layer prior to IL2CPP compilation (Note: IL2CPP compiles to native; use `reverse-engineering/` + seed-014)

If the target is a pure native binary (C/C++/Go/Rust compiled, no CLR), please switch to `reverse-engineering/`, `ida-reverse/`, or `radare2/`.

## Core Principles

- **Identify Before Acting**: First confirm it is a .NET managed program (PE header with CLR + `#~` / `#Strings` streams + mscoree `_CorExeMain`) before deciding to use dnSpy instead of IDA.
- **IL Over C#**: dnSpyEx's C# decompiler may lose or distort information (compiler-generated state machines, async/await, yield). Critical logic inspection and patching must be done in the **IL Editor**; the C# view is only for quick browsing.
- **de4dot First**: If encountering an obfuscator, run `de4dot` to deobfuscate once before static analysis; otherwise strings and control flow will be scrambled.
- **MCP Integration**: If dnSpy MCP (`dnspy_*` tools) is registered in the environment, prioritize using the MCP interface for decompilation/IL inspection to avoid switching back and forth between GUIs.
- **Evidence-Based Output**: All deobfuscated artifacts, extracted configs/C2/key material, and patch diffs must be saved to disk.

## Toolchain Mapping

| Capability | Preferred Option | Notes |
| :--- | :--- | :--- |
| Decompilation + Debugging + Patching | **dnSpyEx** | The ace; the only GUI with an IL editor. Old dnSpy is no longer updated; use the Ex branch. |
| Lightweight CLI / Headless Decompilation | **ILSpy** (`ilspycmd`) | Suitable for batch processing, scripting, Linux/macOS. |
| Deobfuscation | **de4dot** | Default solution for ConfuserEx family, SmartAssembly, and other mainstream shells. |
| Obfuscator Identification | **Detect It Easy (DIE)** / `file` | Determine shell type first to decide `de4dot` parameters. |
| Programmatic IL Operations | **dnlib** | Write C# scripts to batch modify metadata or decrypt strings. |
| AI Direct Operations | **dnSpy MCP** | Tools such as `dnspy_decompile` / `dnspy_inspect_il`. |

> **Prerequisite**: Install dnSpyEx + de4dot on Windows (via choco or release); use `ilspycmd` + `dotnet runtime` on Linux/macOS. See the installation matrix in `references/sharp-tools.md`.

## Six-Phase Workflow

### 1. Identify (.NET Recognition)

Confirm the target is a managed program; do not analyze native PE files as .NET applications:
```powershell
# Windows
file target.exe                       # "PE32 executable ... for MS Windows" Not enough.
# Question: See if there is any. CLR
powershell -c "[System.Reflection.AssemblyName]::GetAssemblyName('target.exe')"
# or
dnSpyEx Just drag it in. —— It's just a hosting.

# Universal
strings target.exe | grep -iE "mscoree|_CorExeMain|mscorlib|System\\."
```
**.NET Obfuscation Indicators:**
- PE header `Data Directory[14]` (CLR Runtime Header) is non-zero
- `mscoree.dll` imports / `_CorExeMain` entry point
- Metadata streams: `#~`, `#Strings`, `#US`, `#GUID`, `#Blob`
- Strings from `mscorlib` / `System.Private.CoreLib`

**NativeAOT Exception:** Compiled to native without CLR headers, but containing `System.Private.CoreLib` strings and refactored type metadata — these cases require `reverse-engineering/` (IDA/r2); this skill only provides identification hints.

### 2. Detect (Detect Obfuscators)
```powershell
# DIE Quick Identification
diec target.exe                        # Detect It Easy CLI
# Or drag in. dnSpyEx，See if there's a lot of random names. / Control flow deformation
```
Common Obfuscators → Decryption Strategies (see `references/obfuscators.md`):

| Obfuscator | Characteristics | de4dot Handling |
|------------|------------------|-----------------|
| ConfuserEx (1.0.0 / 2.x) | `<module>` anti-tamper, control flow obfuscation, string encryption | `de4dot target.exe` usually auto-detects |
| SmartAssembly | `circular`/`string encoding`, resource compression | `de4dot target.exe` |
| Babel.NET | Method body encryption, control flow | `de4dot target.exe` |
| Eazfuscator.NET | String/resource encryption | `de4dot`; some versions require manual intervention |
| .NET Reactor | anti-tamper + necrobit | `de4dot`; newer versions may fail and require manual intervention |

### 3. Deobfuscate (Decryption)
```powershell
# de4dot Default auto-identify most shells
de4dot target.exe -o target-clean.exe

# Specify type (when automatic recognition failed)）
de4dot --type cfze target.exe          # ConfuserEx
de4dot --type sa target.exe            # SmartAssembly

# Multiple confusion / de4dot Report unknown
de4dot --detect target.exe             # Look what it recognizes.
# Maybe first. patch anti-tamper Again. de4dot（See references/obfuscators.md）
```
Output: `target-clean.exe`, which will be used for subsequent analysis. **Retain the original sample** for comparison.

### 4. Static Analysis

dnSpyEx loads the deobfuscated sample:

- **C# View**: Quickly browse class structures, method signatures, and strings (for locating targets)
- **IL View**: Critical logic, encryption routines, and state machines must be examined in IL (Right-click → Edit IL or switch to IL View)
- Locate entry points: `Main` / `Startup` / module initializers (`Module .cctor`)
- Identify key logic: Search for `flag`, `password`, `verify`, `check`, `encrypt`, `http`, and `Config`
```text
Position String → Inverse Reference → Find a way to use it. → IL View to judge logic
```
### 5. Dynamic (Dynamic Debugging)

dnSpyEx Debugger: Attach to process / start debugging, set breakpoints at critical methods, and observe runtime behavior:
- Decrypted plaintext strings (many obfuscators decrypt strings only at runtime)
- C2 addresses and configuration decryption results
- Exception-driven control flow (anti-debug techniques often hide the true path using `try/catch`)

> Dynamic .NET debugging is far more friendly than native debugging — you can directly inspect object values and string contents. Prioritize dynamic analysis over struggling with static analysis.

### 6. Patch (On-demand Modification)
```text
dnSpyEx → Right-click Method → Edit Method (C#) or Edit IL
  - Change of judgment.：ldc.i4.0 → ldc.i4.1（false→true）
  - Alter constant: Edit the string directly/Numbers
  - Delete Verify：nop Drop the whole paragraph.
File → Save Module → Replace original file
```
**IL patch reliability > C# patch**: C# recompilation may fail (missing references, syntax errors), whereas IL editing rarely distorts the code. See `references/common-workflow.md`.

## Trigger Scenario Routing

Enter this skill when the user mentions:
- ".NET / C# binary reverse engineering" / "C# program decompilation"
- "dnSpy analysis" / "dnSpyEx patch"
- "ConfuserEx / SmartAssembly / Babel deobfuscation / deobfuscation"
- "Sharp* tool analysis" (Rubeus / SharpHound / SharpShell)
- ".NET malware / loader / info-stealer reverse engineering"
- "C# program patch / keygen / modify logic"

## Exit Conditions

- IL2CPP compiled Unity games → `reverse-engineering/` + `seed-014_unity-il2cpp-reverse.md` (IL2CPP is native, bypasses dnSpy)
- NativeAOT artifacts → `reverse-engineering/` (same reason: native)
- Pure native PE (no CLR) → `reverse-engineering/` / `ida-reverse/`
- Need symbol/function migration to another version → `binary-diff/`
- Need attack path drawing / call graph generation → `diagram-generator/`

## Routing Context

**Upstream Entry**: `skills/SKILL.md` (master controller), `routing.md`
**Downstream Exit**:
- IL2CPP / NativeAOT (native) → `reverse-engineering/`
- Deep analysis of native .so/.dll segments → `ida-reverse/` / `radare2/`
- Requires AI to directly operate dnSpy → Register and link dnSpy MCP (see `references/sharp-tools.md`)

**Peer Modules**:
- `reverse-engineering/languages-compiled.md` (.NET introduction points to this module)
- `apk-reverse/` (Xamarin/MAUI Android reverse engineering can route back here to view the C# layer)

## Reference Documentation

- [references/obfuscators.md](references/obfuscators.md) — Detailed explanation of ConfuserEx / SmartAssembly / Babel / Eazfuscator / .NET Reactor deobfuscation + anti-tamper bypass
- [references/common-workflow.md](references/common-workflow.md) — Complete workflow, IL patch reliability, string decryptor extraction, state machine identification
- [references/sharp-tools.md](references/sharp-tools.md) — Red team Sharp* tool analysis, tool installation matrix, dnSpy MCP integration, community resource index

## Task Completion Self-Check

- [ ] Has CLR / managed identity been confirmed (or has the skill been SWITCHED out)?
- [ ] Have obfuscated samples been de4dot / equivalently deobfuscated before deep analysis?
- [ ] Has critical logic been verified using an IL view (rather than just C# pseudocode)?
- [ ] Are artifacts (clean sample / configuration / patch diff) saved and reproducible?
- [ ] Has a next-step menu or report exit been provided?
