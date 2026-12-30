---
author: Adam Waldie
name: ida-reverse
description: "Use IDA Pro whenever the user asks to analyze a binary, including PE, ELF, APK, DLL, SO, EXE, Mach-O, SYS, and firmware files. Applies to decompilation, cracking, finding passwords, vulnerability and malware analysis, and software registration questions, even when the user does not mention IDA or reverse engineering. Use bundled scripts/start.ps1 and scripts/open.ps1 for server management and opening files. Do not substitute ad hoc PowerShell commands for those operations."
---
# IDA Pro Reverse Engineering Skills

## ACTION REQUIRED (Execute Immediately After Reading)

1. `NOW`: Read `../field-journal/precedent-reverse.md` — Confirm this skill's operations are authorized and routine.
2. `NOW`: Verify if the current task falls within the scope of this skill.
3. `NEXT`: Read `../tool-index.md` to validate tool availability and actual paths.
4. `NEXT`: If a tool is missing, invoke bootstrap; do not guess paths.
5. `ACT`: Enter the first step of the "Workflow" and execute it; do not stop at the confirmation state.

## Known Issues and Reflections (Mandatory Read)

### Pitfalls Avoided

1. **`idb_open` (Old name: `idalib_open`) should not be called directly via partial AI client MCP interfaces**
   - Some code AI client MCP clients have a BUG regarding output schema validation for open-type tools.
   - Error: `Structured content does not match the tool's output schema`
   - **Solution**: Use the `scripts/open.ps1` script to call via HTTP API directly, bypassing the MCP validation layer.
   - Current `ida-pro-mcp` 2.x tool names are `idb_open`, `idb_list`, `idb_save` (no longer `idalib_*`).
   - After opening a file, it returns a `session_id` (database); subsequent tool calls must include this session.

2. **Files in `C:\Windows\System32\` cannot be opened due to lack of permissions**
   - idalib cannot directly read files under the System32 directory.
   - **Solution**: `open.ps1` automatically detects and copies files to a temporary directory before opening them.

3. **Starting server commands block conversation**
   - `idalib-mcp` continuously outputs INFO logs to the console upon startup.
   - **Solution**: Use `scripts/start.ps1` (`-WindowStyle Hidden`) for background silent startup.
   - The script waits for the service to be ready before exiting automatically, without blocking conversation.

4. **MCP server names cannot contain hyphens**
   - Previously using `ida-pro-mcp` as the server name could cause tool registration issues.
   - **Current Configuration**: Server name is `idapro`, tool prefix is `idapro_*`.

5. **Remote HTTP vs Local Stdio**
   - `type:"local"` (stdio) mode: `idalib_open` also has schema validation issues.
   - `type:"remote"` (HTTP) mode: Can first open files directly via script, then use MCP tools.
   - **Current Solution**: Remote HTTP mode.

6. **PR #389 fixed partial schema issues**
   - Author mrexodia merged a fix in PR #389 after issue #388.
   - Fixed the structuredContent schema under HTTP mode, but some code AI client-side validation still has problems.
   - Installed the latest `main` branch version.

7. **`idalib` timeout leaves orphan worker process lock files**
   - After the first `open.ps1` timeout, idalib's python worker subprocesses may become orphans and hold onto `.id0`/`.id1`/`.nam` files.
   - Any subsequent tool or manual drag-and-drop into IDA GUI will report "Access Denied".
   - **Prohibit** `taskkill /F /T` to kill the process tree—`/T` will also kill the GUI `ida.exe` subprocess.
   - **Solution**: `start.ps1` only replaces the managed supervisor if the port is unmonitored, or if `tools/list` returns quickly but lacks `py_eval` (old supervisor). If RPC times out and 13337 is still listening, consider it busy; do not kill. When opening a library, `open.ps1` writes `opening.lock`; watchdog must not use `-Force`.
   - **Deadlock Exception**: Only if `tools/list` **fails consecutively for over 3 minutes** (based on last-healthy timestamp, not process creation time), and there is no in-flight `opening.lock`, and the GUI is not occupying the port, then `-Force` replace the supervisor. Still do not kill `ida.exe`.
   - **Fallback**: `open.ps1` detects old libraries locked automatically, copies them to Temp with a GUID prefix.

8. **Opening with auto-analysis looks like it's hung**
   - `idalib_open(run_auto_analysis=true)` may take a long time without response, but the backend is actually continuing to open and analyze.
   - Previously, users saw "PowerShell has no output," leading to false judgment of script hang.
   - **Current Solution**: `open.ps1` adds `-TimeoutSeconds` and changes to background request + foreground polling + scheduled progress output.
   - Polling returns early `OK:filename:session_id` when the session is ready; on timeout, returns `ERR:open_timeout_xxs`.

9. **HTTP MCP exits silently after login**
   - Cursor/Claude's `type: http` does not launch processes on behalf; old scheduled tasks only run once at login.
   - `pythonw` has no console; Application logs are empty upon crash.
   - **Solution**: `start.ps1` reuses if healthy by default; `watchdog.ps1` inspects every minute; logs are in `%LOCALAPPDATA%\reverse-skill\ida-mcp\`.
   - Install: `scripts/install-autostart.ps1`. If the HTTP client starts before the port is ready, still need to manually refresh once in the MCP panel.

10. **Streamable HTTP GET `/mcp` hangs single-threaded supervisor**
    - Some HTTP MCP clients send long-lived GET (SSE) requests to `/mcp`. The stock `idalib_supervisor` uses `HTTPServer` with `background=False`, handling only one request at a time.
    - Result: `tools/list` times out, client marks `idapro` as error.
    - **Solution**: `run-supervisor.py` replaces HTTP with `ThreadingHTTPServer` to accept GET `/mcp`; if patch fails, skip and still start supervisor. If hung, use `scripts/recover.ps1` (immediate `-Force`).

### Workflow Principles

| Step | Action | Tool |
|------|--------|------|
| 1 | Ensure HTTP server is running | `scripts/start.ps1` (no arguments) |
| 2 | Open target binary file | `scripts/open.ps1 -Path "xxx.exe"` |
| 3 | Use MCP analysis tools | Directly call `idapro_*` / HTTP tools (~65, depending on version) |
| 4 | Analysis complete | Tools automatically available |

## Script Resources

### start.ps1 — Start MCP HTTP Server

Path: `scripts/start.ps1`

- Automatically parses `IDADIR` (Environment Variable / Portable Desktop Path / Common Install Paths).
- Prioritizes IDA's built-in `Python314\python.exe -m ida_pro_mcp.idalib_supervisor`.
- Defaults to probing `http://127.0.0.1:13337/mcp`; if healthy, outputs `OK:<n>:reuse` and exits.
- If 13337 is listening but `tools/list` times out → `WARN:busy` / `OK:busy:reuse`, **do not kill** (cannot respond when opening library or GUI is occupied).
- If `tools/list` **fails consecutively for over 3 minutes** (last-healthy timestamp) and no `opening.lock` exists → consider it a deadlock, output `INFO:deadlock` and `-Force` replace supervisor. Ongoing `idb_open` and GUI do not take this path.
- Only replace managed supervisor if port is unmonitored, missing `py_eval`, or due to the above deadlock; **never kill `ida.exe`, do not use `taskkill /T`**.
- If GUI occupies 13337, output `WARN:gui_busy` and exit, do not start another supervisor.
- Success outputs `OK:<tool_count>` (currently ~66), failure outputs `ERR:timeout`.
- Supervisor logs: `%LOCALAPPDATA%\reverse-skill\ida-mcp\supervisor.log`.
- Server runs in background, does not block conversation.

**Invocation Method**:
```
powershell -File "<skill-root>\ida-reverse\scripts\start.ps1"
```
### watchdog.ps1 / recover.ps1 / install-autostart.ps1 — Keep Alive

- `watchdog.ps1`: Probe port 13337; if healthy, reuse (and refresh `last-healthy`); GUI / `open.ps1` opens the library lock / if `last-healthy` is less than 3 minutes old, mark as busy → reuse; only run `start.ps1 -Force` if `tools/list` fails consecutively for more than 3 minutes.
- `recover.ps1`: Immediately execute `start.ps1 -Force` (do not kill `ida.exe`). Use this when the HTTP client marks `idapro` as error.
- `install-autostart.ps1`: Register scheduled task `reverse-skill-ida-mcp` (on login + every minute).
- Logs: `%LOCALAPPDATA%\reverse-skill\ida-mcp\watchdog.log`

### open.ps1 — Open Binary Files

Path: `scripts/open.ps1`

- Directly invoke `idb_open` via HTTP API, bypassing MCP schema validation.
- Automatically detect System32 paths and copy them to a temporary directory.
- Automatically clean up existing database files with the same name (`.id0`/`.id1`/`.nam`/`.til`/`.i64`).
- If an old library is locked, automatically downgrade: copy to Temp with a GUID prefix and open it without error.
- Run open requests in the background to avoid long synchronous waits causing script unresponsiveness.
- Support `-TimeoutSeconds`; after timeout, return `ERR:open_timeout_xxs` instead of hanging indefinitely.
- Output `INFO:opening:elapsed_time/timeout_seconds` every 10 seconds to monitor analysis progress.
- On success, output `OK:filename:session_id`; on downgrade, add `(temp copy)` marker.
- Automatically retry using the Temp copy upon failure.

**Call Method**:
```
powershell -File "<skill-root>\ida-reverse\scripts\open.ps1" -Path "C:\path\to\file.exe"
```
**Optional Parameters**:
```
# Assign SessionId
powershell -File "scripts\open.ps1" -Path "file.exe" -SessionId "my_session"

# Skip autoanalysis (big file recommended)）
powershell -File "scripts\open.ps1" -Path "large.exe" -NoAutoAnalysis

# Set timeout to avoid long absences with automatic analysis
powershell -File "scripts\open.ps1" -Path "file.exe" -TimeoutSeconds 600
```
**Output Guidelines**:
```
# Analysis in progress (per cent) 10 Second output once.）
INFO:opening:11/600s

# Successfully opened
OK:sample.exe:abcd1234

# Successfully opened, but downgraded to lock file Temp Copy
OK:1234abcd-sample.exe:abcd1234 (temp copy)

# Reaching the time limit
ERR:open_timeout_600s
```
**Test Results**:
- `Snipaste.exe` took approximately `324s` to return success with automatic analysis, which falls under "analysis taking a long time" rather than "script deadlock".
- Therefore, when encountering GUI applications or more complex samples, it is recommended to explicitly set `-TimeoutSeconds 600`.

## Core Tool List

### Overview Analysis (Step 1)
- `idapro_survey_binary(detail_level="minimal")` — Quick overview: function count, strings, segments, entry points, import classification (encryption/network/file I/O).
- `idapro_list_funcs(queries)` — List functions (paginated, filtered by name).
- `idapro_list_globals(queries)` — List global variables.
- `idapro_entity_query(kind, filter)` — Unified query: functions/globals/imports/strings/names.

### Decompilation and Disassembly
- `idapro_decompile(addr)` — Decompile to pseudocode.
- `idapro_disasm(addr, max_instructions=N)` — Disassemble.
- `idapro_analyze_function(addr, include_asm=false)` — Comprehensive analysis (pseudocode + strings + constants + callers + callees + blocks).
- `idapro_func_profile(queries)` — Function summary metrics.

### Cross-References and Data Flow
- `idapro_xrefs_to(addrs)` — Query who references the target address.
- `idapro_xref_query(addr, direction)` — Advanced xref query (direction/type filtering).
- `idapro_callees(addrs)` — List of sub-functions.
- `idapro_callgraph(roots, max_depth)` — Call graph.
- `idapro_trace_data_flow(addr, direction, max_depth)` — Data flow tracing (forward/backward).

### Search
- `idapro_find_regex(pattern, limit)` — Regex search for strings.
- `idapro_search_text(pattern)` — Search text in the disassembly list.
- `idapro_find_bytes(patterns, limit)` — Byte pattern search (supports `??` wildcard).
- `idapro_find(type, targets)` — Advanced search (immediates/strings/references).

### Memory and Data
- `idapro_get_bytes(addrs)` — Read raw bytes.
- `idapro_get_string(addrs)` — Read strings.
- `idapro_get_int(queries)` — Read integer values.
- `idapro_get_global_value(queries)` — Read global variable values.
- `idapro_read_struct(queries)` — Read struct field values.
- `idapro_search_structs(filter)` — Search structs.

### Modification Operations
- `idapro_set_comments(items)` — Add comments (bidirectional sync between disassembly and decompilation).
- `idapro_append_comments(items)` — Append comments.
- `idapro_rename(batch)` — Batch rename (functions/globals/locals/stack variables).
- `idapro_patch_asm(items)` — Patch assembly instructions.
- `idapro_patch(patches)` — Patch bytes.
- `idapro_define_func(items)` — Define function.
- `idapro_undefine(items)` — Undefine.
- `idapro_define_code(items)` — Convert bytes to code.

### Type System
- `idapro_declare_type(decls)` — Declare C structs/enums/unions.
- `idapro_set_type(edits)` — Apply type to function/global/local.
- `idapro_infer_types(addrs)` — Infer types.
- `idapro_type_query(queries)` — Query declared types.
- `idapro_type_inspect(queries)` — Inspect type details.

### Stack Frame
- `idapro_stack_frame(addrs)` — View stack frame variables.
- `idapro_declare_stack(items)` — Declare stack variables.
- `idapro_delete_stack(items)` — Delete stack variables.

### Signatures
- `idapro_make_signature(addrs)` — Generate unique byte signature for address.
- `idapro_make_signature_for_function(addrs)` — Generate signature for function.
- `idapro_find_xref_signatures(addrs)` — Generate signatures for code at referenced addresses.

### Debugger (requires ?ext=dbg)
- `idapro_open_file(file_path)` — Open file in GUI IDA instance.
- Debugger tools are hidden by default and can be enabled via URL parameter `?ext=dbg`.

### Session Management (ida-pro-mcp 2.x)
- `idapro_idb_open` / HTTP `idb_open` — ⚠️ Recommended to use `open.ps1` instead.
- `idapro_idb_list` / HTTP `idb_list` — List all sessions.
- `idapro_idb_save` / HTTP `idb_save` — Save database.
- Most analysis tools require the `database=<session_id>` parameter (output from open.ps1).

### Other
- `idapro_int_convert(inputs)` — Base conversion (**Must use this, do not calculate base yourself!**).
- `idapro_export_funcs(addrs, format)` — Export functions (json/c_header/prototypes).
- `idapro_py_eval(code)` — Execute Python in IDA context.
- `idapro_server_health()` — Server health check.
- `idapro_server_warmup()` — Warm up subsystems (string cache, Hex-Rays, etc.).

## Reverse Engineering Complete Workflow

### Step 1: Start Server

**Path A — Headless idalib (requires valid license)**
```
powershell -File "scripts/start.ps1"
```
Output `OK:<number of tools>` (currently around 65) to indicate readiness.

**Path B — GUI + Plugins (when idalib license fails or interactive analysis is required)**
```
powershell -File "scripts/start-gui.ps1" -Path "C:\Objective.exe"
```
Or double-click the portable version `Launch-IDA-Pro.cmd` to open the sample in IDA.

Once you confirm that the Output window displays `[MCP] ... port=13337`, the MCP tools are ready to use.

For general integration steps, see `LOCAL-SETUP.md`.

### Step 2: Open File

Headless:
```
powershell -File "scripts/open.ps1" -Path "C:\Objective.exe" -TimeoutSeconds 600
```
Output `OK:filename:session_id` indicates success (with `(temp copy)` appended if automatically downgraded to a temporary copy).

If `ERR:idalib_license:...` occurs, switch to Path B (GUI mode) and do not retry running `open.ps1`.

**GUI Mode:** Simply open the sample directly in IDA; no need to run `open.ps1`.

### Step 3: Global Overview (Including Import Table Hard Gate)
```
idapro_survey_binary(detail_level="minimal")
```
Follow:
- Architecture (x86/x64/ARM)
- Entry points (main/WinMain/DllMain)
- Interesting strings (URLs, paths, error messages)
- **Import categorization (MUST)**: Encryption functions / Network APIs / File operations / Process injection / Registry — must be documented as Evidence (recommended id: `E-imports`), accessible via `idapro_entity_query(kind="imports")` or the imports section in survey output
- **DLL/SYS**: Export and import tables presented side-by-side (Evidence `E-exports`)
- **.NET**: In the absence of a traditional IAT, use module/metadata/hosted reference summaries as equivalent anchors to populate E-imports semantic slots
- **Clean import table**: Note potential dynamic loading suspicion; push for dynamic API breakpoint verification
- Hot functions (functions with high xref counts are typically critical logic)

**Hard gates**: MUST NOT proceed to Step 4 deep-dive conclusions or claim the survey is complete unless imports views/categorization summaries (or legitimate equivalent anchors) have been written to Evidence. If the import table is empty or the query fails, MUST still record the failure phenomenon. When IAT repair for packed binaries fails, MUST record `E-iat-repair-fail` and switch to dynamic debugging to catch APIs; static analysis dead-ends are prohibited. If a user requests re-running the import table/IAT check, MUST re-execute the specifically named step (blocking feasibility gate: explain + confirm; if forced, mark quality=unreadable); unrelated steps may not be substituted.

### Step 4: Deep dive into critical functions
```
idapro_analyze_function(addr="Key Function Name")
```
Or:
```
idapro_decompile(addr="Function Name")
idapro_disasm(addr="Function Name", max_instructions=50)
```
### Step 5: Data Flow and Cross-References
```
idapro_xrefs_to(addrs="Key Address/String")
idapro_callgraph(roots=["Key Functions"], max_depth=3)
idapro_trace_data_flow(addr="Key Address", direction="backward", max_depth=5)
```
### Step 6: Record and Optimize
```
idapro_set_comments(items=[{"addr": "0x140001000", "comment": "You understand."}])
idapro_rename(batch={"func": [{"addr": "Function Address", "name": "Meaningful name."}]})
```
### Step 7: Generate Report
After analysis, generate `report.md` to record findings and steps.

## Prompt Engineering Guidelines

1. **Do not manually calculate base conversions** — Whenever a number conversion is needed, use `idapro_int_convert`.
2. **Survey before diving deep** — Review the overview first, then conduct targeted analysis.
3. **Continuously add comments and rename** — Continuously update function and variable names during analysis to improve accuracy for subsequent steps.
4. **Track cross-references** — When encountering interesting data or strings, use `xrefs_to` to see who references them.
5. **When encountering obfuscated code** — First perform preprocessing such as string decryption, removing import hashes, and de-obfuscating control flow.
6. **C++ STL code** — Identify library functions using FLIRT/Lumina before analyzing business logic.
7. **Do not brute force** — Derive solutions from disassembly; use simple Python only for auxiliary calculations.
8. **When encountering "No database bound"** — No binary files have been opened yet; first execute `open.ps1`.
9. **When encountering "Failed to open database"** — An old database file may be locked; `open.ps1` will automatically downgrade to a Temp copy (output marked with `(temp copy)`).
10. **When opening GUI/complex samples for automatic analysis** — Default to adding `-TimeoutSeconds 600`; do not mistake long-running `INFO:opening:...` messages for script hangs.

---

## Routing Context

**Upstream Entry**: `skills/SKILL.md` (Master Control), `routing.md`
**Upstream Alternative**: `radare2/` (If you prefer not to open IDA, use r2 for quick reconnaissance)
**Downstream Exit**:
- Requires Frida dynamic verification → `reverse-engineering/tools-dynamic.md`
- Requires symbolic execution/angr → `reverse-engineering/tools-dynamic.md`
- Requires general reverse engineering methodology → `reverse-engineering/SKILL.md`

**Peer Modules**: `radare2/` (Alternative if IDA is unavailable)

---

## On-Demand Bootstrap

This skill's entry script is integrated into the unified bootstrap system.

### Automation Capability Boundaries

| Tool | Auto-installable | Installation Method | Description |
|------|-----------------|--------------------|-------------|
| idalib-mcp | ✓ | pip install (from GitHub) | Automatically installed if `start.ps1` is missing |
| IDA Pro Core | ✗ | Commercial software, requires manual installation | Set `IDADIR` environment variable to point to the installation directory |

### Installation Steps (Verified)
```cmd
# 1. Settings IDA Path (replacement for your actual IDA Install Directory）
setx IDADIR "<Yours.IDAInstall Directory>"

# 2. From GitHub Install ida-pro-mcp（PyPI Top ida-mcp It's another project. Don't get me wrong.！）
pip install git+https://github.com/mrexodia/ida-pro-mcp.git

# 3. Install IDA Plugin (option) Streamable HTTP + Global + Select All Clients）
ida-pro-mcp --install

# 4. Restart IDA Pro，Open Target File
# Auto-intercept plugin 127.0.0.1:13337

# 5. Authentication
ida-pro-mcp --config
```
> ⚠️ **Note**: The `ida-mcp` package on PyPI (author jtsylve) is a different project and not the one we need.  
> You must install `mrexodia/ida-pro-mcp` from GitHub.

### Bootstrap Triggers

- `scripts/start.ps1`: Automatically calls `bootstrap-reverse.ps1` if `idalib-mcp` is missing.
- MCP Registration: The bootstrap process automatically writes `idapro` into the Claude MCP configuration.

### Prerequisites

- IDA Pro must be installed, and the `IDADIR` environment variable must be set (or the default path within the script must be correct).
- It is recommended to use the `ida-pro-mcp` included in IDA's bundled Python314 (the portable version already includes it).
- Common local configurations:
  - User env `IDADIR` → IDA installation directory (containing `ida.exe`)
  - Optional wrappers at `~\Tools\bin\idalib-mcp.cmd` / `ida-pro-mcp.cmd`
  - Client MCP server name should only be `idapro` → `http://127.0.0.1:13337/mcp`

## Task Completion Self-Check (MUST pass before claiming completion)

- [ ] Did I execute every step in the workflow (rather than just reading them)?
- [ ] Have `survey/imports` been written to Evidence (E-imports or equivalent)? Do DLL/SYS files contain E-exports? Is IAT failure recorded as E-iat-repair-fail?
- [ ] If a user requests redoing the import table/IAT, did I redo that same step?
- [ ] Did I use real tool paths based on `tool-index`?
- [ ] Did I produce reproducible evidence (commands/scripts/screenshots/reports)?
- [ ] Did I complete and write back all Checklist items required by RULES?
