# IDA ↔ reverse-skill Integration (Portable)

This page contains general steps and does not include absolute paths for specific machines. The local readiness report is located in the repository root at `LOCAL-READINESS.md` (gitignored).

## Target Configuration

| Item | Convention |
|------|------------|
| IDA Installation Directory | Environment variable `IDADIR` (directory must contain `ida.exe` or `ida.dll`) |
| HTTP MCP Endpoint | `http://127.0.0.1:13337/mcp` |
| Client Server Name | Only register **`idapro`** (do not simultaneously register `ida-pro-mcp`) |
| Startup Script | `scripts/start.ps1` (`--unsafe`, without `?ext=dbg`) |
| Library Opening | Prefer large files via `scripts/open.ps1`; do not invoke `idb_open` directly through partial clients |

Registering two MCP names pointing to the same 13337 port will register tools twice and cause a port conflict with the idalib worker.

## Installation

```powershell
setx IDADIR "<your IDA installation directory>"

# Must use mrexodia/ida-pro-mcp; do not install PyPI's ida-mcp
python -m pip install "git+https://github.com/mrexodia/ida-pro-mcp.git"

# Activate idalib (adjust path based on local IDA)
python "<IDADIR>\idalib\python\py-activate-idalib.py" -d "<IDADIR>"

# Install plugins and configure client
python -m ida_pro_mcp --install --transport streamable-http --scope global
```

## Startup and Health Monitoring

MCP entries with `type: http` do not automatically spawn processes. If port 13337 is not listening, all clients will report an error.

| Script | Functionality |
|--------|---------------|
| `scripts/start.ps1` | If healthy, outputs `OK:<n>:reuse` and refreshes `last-healthy`. If the port is listening but RPC times out, consider it busy (do not kill). Only replace the managed supervisor if no one is listening, `py_eval` is missing, or `tools/list` fails continuously for over 3 minutes (and no `opening.lock` exists). Never kill `ida.exe`. |
| `scripts/watchdog.ps1` | Inspects every minute. If healthy, reuse. If GUI / `open.ps1` library opening lock / `last-healthy` is less than 3 minutes → reuse. **Only `-Force` if `tools/list` fails continuously for over 3 minutes**. |
| `scripts/recover.ps1` | Immediately `-Force` restarts the supervisor (does not kill `ida.exe`). Use this when HTTP clients mark `idapro` as error. |
| `scripts/install-autostart.ps1` | Registers scheduled task `reverse-skill-ida-mcp` (login + every minute). |
| `scripts/start-gui.ps1` | Starts GUI plugin if idalib license fails. |
| `scripts/open.ps1` | Directly invokes HTTP `idb_open`, bypassing schema validation in partial clients. |

Logs: `%LOCALAPPDATA%\reverse-skill\ida-mcp\supervisor.log` and `watchdog.log`.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "skills\ida-reverse\scripts\start.ps1"
powershell -NoProfile -ExecutionPolicy Bypass -File "skills\ida-reverse\scripts\open.ps1" -Path "C:\path\to\target.exe" -TimeoutSeconds 600
powershell -NoProfile -ExecutionPolicy Bypass -File "skills\ida-reverse\scripts\install-autostart.ps1"
```

If GUI occupies port 13337 but does not respond immediately, `start.ps1` outputs `WARN:gui_busy` and exits to prevent killing an IDA instance currently under analysis.

## Clients

All clients must point to Streamable HTTP: `http://127.0.0.1:13337/mcp`, server name `idapro`.

After changing configuration, a new session is required. If Cursor starts before the port is listening, pulling up the service afterward will **not automatically reconnect**; you must manually refresh in the MCP panel.

## Known Caveats

1. System32 Files: `open.ps1` copies files to a temporary path (output includes `(temp copy)`).
2. Do not invoke `idb_open` directly through partial client MCP interfaces.
3. `start.ps1` prioritizes `python -m ida_pro_mcp.idalib_supervisor`; this is more stable than `.cmd` wrappers.
4. When both official installation and desktop portable packages exist, use `IDADIR`.
5. Do not add `?ext=dbg` (default does not expose debugger tools).
