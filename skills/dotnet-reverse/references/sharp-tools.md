# Red Team Sharp* Tool Analysis & Installation Matrix & dnSpy MCP

## Red Team Sharp* Tool Analysis

Red team tools are heavily written in C# (the Sharp* series), making reverse engineering a common scenario: understanding detection logic, modifying signatures, and extracting embedded configurations.

### Common Sharp* Tools Quick Reference

| Tool | Functionality | Reverse Engineering Focus Points |
|------|---------------|----------------------------------|
| **Rubeus** | Kerberos attacks (AS-REP roast / Kerberoast / S4U / pass-the-ticket) | Rubeus has a fixed engineering structure; look for `Interop.*` P/Invoke sections to see native calls. |
| **SharpHound** | BloodHound data collector | LDAP query logic, collected attribute sets. |
| **SharpShell / SharpWS** | Remote execution, lateral movement | WMI / WinRM calls, command obfuscation. |
| **Seatbelt** | Information gathering | List of collection items, decision logic. |
| **SharpRoast** | Kerberoasting | Ticket request/response parsing. |
| **Inveigh / SharpSploit** | Man-in-the-middle / general exploitation framework | Reflection loading, API call chains. |

### General Analysis Workflow

```text
1. Open with dnSpyEx (usually unobfuscated; some teams add ConfuserEx).
2. Examine Program.Main or the entry command dispatcher (Rubeus uses a switch(command) structure).
3. Locate the implementation class/method for the target command.
4. Inspect P/Invoke sections (Interop.* namespaces) — native API calls are located here.
5. Extract embedded resources (some tools embed configs/templates).
6. If modifying signatures (EDR evasion): change command strings, API calls, or string constants.
```

### Rubeus Structure Example

Rubeus uses command dispatching with one class per sub-command. To find Kerberoasting logic:

```text
Entry: Rubeus.CommandLineParser → parses args
Dispatch: switch(command) → "kerberoast" → executes Ask.TGS(...)
P/Invoke: Rubeus.Interop.Lsa* / Native.cs → native Kerberos API
Key: LsaCallAuthenticationPackage (KERB_RETRIEVE_TKT_REQUEST)
```

To modify signatures (evasion): rename the command string `"kerberoast"` to a custom name, change the `Rubeus` banner string, or alter the P/Invoke call order.

### Embedded Configuration Extraction

Many loaders/tools embed C2 addresses, keys, and certificates encrypted within resources or fields:

```powershell
# In dnSpyEx, view Resources (resource tree)
# Or via command line:
powershell -c "[System.Reflection.Assembly]::LoadFile('target.exe').GetManifestResourceNames()"
# After finding the resource, right-click in dnSpyEx → Extract / Save
```

Configurations decrypted at runtime → dynamically break on the return point of the decryption method to dump plaintext (see `common-workflow.md`).

---

## Tool Installation Matrix

### Windows (Preferred, dnSpyEx is GUI-based)

```powershell
# Method A: Chocolatey
choco install dnspy ilspy de4dot detect-it-easy

# Method B: Manual download of releases (Recommended for version control)
# dnSpyEx:    https://github.com/dnSpyEx/dnSpy/releases
# de4dot:     https://github.com/de4dot/de4dot/releases
# ILSpy:      https://github.com/icsharpcode/ILSpy/releases
# DIE:        https://github.com/horsicq/Detect-It-Easy/releases
# dnlib:      dotnet add package dnlib  (NuGet)
```

### Linux / macOS (No dnSpyEx GUI, use CLI)

```bash
# ILSpy CLI decompilation
dotnet tool install -g ilspycmd
ilspycmd target.exe -p -o outdir/         # Decompile to directory

# de4dot cross-platform (requires mono or dotnet)
# Download de4dot product .dll from release, run with dotnet
dotnet de4dot.dll target.exe -o target-clean.exe

# dnlib (scripted, requires dotnet SDK)
dotnet new console -o dnclean && cd dnclean
dotnet add package dnlib

# DIE CLI (diec)
# Linux: Install from https://github.com/horsicq/Detect-It-Easy
diec target.exe
```

### .NET Runtime Prerequisites

```bash
# Linux
sudo apt install dotnet-runtime-8.0        # Or 6.0/7.0 depending on target
# macOS
brew install --cask dotnet-sdk
```

> dnSpyEx (with IL Editor + Debugger) is available only in the Windows GUI version. For .NET reverse engineering on Linux/macOS, you must use `ilspycmd` for decompilation combined with `dnlib` scripts for patching; there is no equivalent interactive debugging GUI. Prioritize using Windows when patching is required.

---

## dnSpy MCP Integration

The community has several dnSpy MCP projects that expose dnSpy's decompilation and IL inspection capabilities as MCP tools, allowing AI to invoke them directly—fully consistent with the reverse-skill MCP philosophy.

### Mainstream dnSpy MCP Projects

| Project | Features | Compatibility |
|---------|-----------|---------------|
| **soufianetahiri/dnspy-mcp** | Core MCP Server exposing decompile, IL inspection, and other tools | Claude Code / Cursor |
| **AgentSmithers/DnSpy-MCPserver-Extension** | Runs as a dnSpyEx extension with deep GUI integration | Loaded within dnSpyEx |
| **malwarecakefactory/dnspy-mcp-extension** | 33 tools covering the full triage → deobfuscation pipeline | Full automation support |

### Registering to Claude MCP Configuration

After installing the dnSpyEx extension per the corresponding project's README, register it in `~/.claude/mcp.json` (specific command/args should follow each project's README):

```json
{
  "mcpServers": {
    "dnspy": {
      "command": "dotnet",
      "args": ["path/to/dnspy-mcp.dll"]
    }
  }
}
```

Once registered, the AI integration path for this skill is: when a user says "Analyze this .NET" → route to `dotnet-reverse/` → prioritize invoking `dnspy_decompile` / `dnspy_inspect_il` tool surfaces → fallback to GUI if needed.

> dnSpy MCP is not an internal bootstrap capability of reverse-skill; users must manually install the extension and register it per project README. Future consideration for inclusion in `bootstrap-manifest.json`.

---

## Community Resource Index

### Highly Recommended

- **Washi Blog** — .NET Reverse Engineering Expert: https://blog.washi.dev/posts/misconceptions-about-dotnet/
  - Core Insight: **Do not over-rely on dnSpy's C# decompiler; master the IL Editor** (consistent with this project's IL-first principle)
- **dnSpyEx** — Active maintenance branch of dnSpy: https://github.com/dnSpyEx/dnSpy
- **de4dot** — .NET Deobfuscation: https://github.com/de4dot/de4dot
- **dnlib** — Metadata Programming: https://github.com/dnlib/dnlib

### Practical Tutorials

- Medium "De-obfuscating and reversing a .NET/C# spyware" — dnSpy + de4dot practical info-stealer deobfuscation
- YouTube "dnSpy Patch .NET EXEs & DLLs" — Step-by-step patching and keygen generation
- LookPatched Forum .NET Reverse Engineering Section — Search ".net reverse engineering", "dnSpy", "ConfuserEx" for numerous practical posts, Nuitka reverse engineering, and anti-analysis discussions
- Guided Hacking "Top 5 .NET Reverse Engineering Tools" — dnSpy remains ranked first
- StackExchange / Reverse Engineering — Advanced topics like `DynamicMethod` debugging

### .NET Resources Already in This Repository (Linked)

- `reverse-engineering/tools.md` `.NET Analysis` section — dnSpy/ILSpy tool quick reference + Codegate 2013 two-stage XOR+AES-CBC mode
- `reverse-engineering/field-notes.md` `.NET` section — Tool quick notes
- `reverse-engineering/awesome-re-resources.md` — de4dot included
- `field-journal/seed-014_unity-il2cpp-reverse.md` — Unity IL2CPP (native side, complementary to .NET managed layer)

Deep .NET reverse engineering content is unified under this module; `reverse-engineering/` retains only quick-reference indexes.
