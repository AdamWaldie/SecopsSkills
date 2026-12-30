---
author: Adam Waldie
name: js-reverse
description: "Use js-reverse-mcp for frontend JavaScript reverse engineering, including signature-chain discovery, browser observation, runtime sampling, local environment reconstruction, and evidence-backed output. Adapt to the available js-reverse_* tools and use jshookmcp when broader browser, CDP, or hook access is required."
---
# MCP Frontend JS Reverse Engineering Guidelines

## ACTION REQUIRED (Execute Immediately After Reading)

1. `NOW`: Read `../field-journal/precedent-reverse.md` — Confirm that this skill's operation is authorized and routine.
2. `NOW`: Verify if the current task falls within the scope of this skill.
3. `NEXT`: Read `../tool-index.md` to validate tool availability and actual paths.
4. `NEXT`: If a tool is missing, call bootstrap; do not guess paths.
5. `ACT`: Enter the first step of the "Workflow" and execute it; do not stop at the confirmation state.

## Scope of Application

Prioritize using this skill when tasks belong to the following scenarios:

- Locating interface signatures, encryption parameters, and risk control fields.
- Observing page request chains and script origins.
- Capturing function inputs and return values during runtime.
- Tracing the trigger point of a specific XHR/Fetch/WebSocket call.
- Bringing page evidence back to Node for local reproduction and environment supplementation.

If the target is binary, APK, PE, ELF, DLL, or SO, please use `ida-reverse`, `radare2`, or `reverse-engineering` instead.

## Current Environment Default Tool Mapping

This skill does not assume the existence of bare tool names; it defaults to binding available `js-reverse_*` tools within the current client environment.

If the current task explicitly mentions `jshookmcp`, `JS hook`, `CDP`, browser breakpoints, network interception, SourceMap, or AST deobfuscation, still proceed via this skill; however, route the underlying MCP surface to `jshookmcp` rather than treating it as a new top-level entry point.

**Prerequisite:** `jshookmcp` is not a local bare command tool; it is an MCP server that must be downloaded, explicitly registered, and enabled. Only after integrating and enabling it in the MCP configuration of the selected client (Claude, Codex, etc.) will the relevant tool surface actually become callable.

**Common Mappings:**

- `list_scripts` -> `js-reverse_list_scripts`
- `get_script_source` -> `js-reverse_get_script_source`
- `search_in_sources` -> `js-reverse_search_in_sources`
- `break_on_xhr` -> `js-reverse_break_on_xhr`
- `evaluate_script` -> `js-reverse_evaluate_script`
- `get_paused_info` -> `js-reverse_get_paused_info`
- `set_breakpoint_on_text` -> `js-reverse_set_breakpoint_on_text`
- `list_network_requests` -> `js-reverse_list_network_requests`
- `get_request_initiator` -> `js-reverse_get_request_initiator`
- `get_websocket_messages` -> `js-reverse_get_websocket_messages`
- `take_screenshot` -> `js-reverse_take_screenshot`
- `new_page` -> `js-reverse_new_page`
- `navigate_page` -> `js-reverse_navigate_page`
- `select_page` -> `js-reverse_select_page`
- `select_frame` -> `js-reverse_select_frame`
- `pause/resume` -> `js-reverse_pause_or_resume`

If future tool prefixes change, update this section first; do not guess temporarily during execution.

### Positioning of jshookmcp

- **Role:** Enhanced execution surface for `js-reverse`, not an independent controller.
- **Suitable for:** Browser automation, CDP debugging, JS Hook, network interception, SourceMap reconstruction, AST-assisted understanding.
- **Call Prerequisite:** Download and register `@jshookmcp/jshook` in the MCP client configuration first, then ensure the server is enabled.
- **Suggested Entry Point:** Still follow `Observe → Capture → Rebuild`, but prioritize calling `jshookmcp`'s browser and Hook capabilities during the `Observe/Capture` phases.
- **Relationship with anything-analyzer:** Both can perform browser/network forensics; `anything-analyzer` leans more toward packet capture and HTTP analysis, while `jshookmcp` focuses on JS runtime, CDP, Hook, and source code understanding.

## Core Principles

- `Observe-first`
- `Hook-preferred`
- `Breakpoint-last`
- `Rebuild-oriented`
- `Evidence-first`

Observe the page first, then minimize sampling, then supplement the local environment; do not skip forensics to guess the environment.

## Five-Phase Workflow

### 1. Observe

**Goal:** Confirm target requests, related scripts, and candidate functions without guessing the environment.

**Default Actions:**

- Open the target page using `js-reverse_new_page` or `js-reverse_navigate_page`.
- Find the target request using `js-reverse_list_network_requests`.
- Trace back to the caller source using `js-reverse_get_request_initiator`.
- Narrow down script scope using `js-reverse_list_scripts` and `js-reverse_search_in_sources`.

**Required Outputs:**

- Target request URL or characteristics.
- Initiator clues.
- Suspicious script URL.
- Initial task record.

### 2. Capture

**Goal:** Perform minimally invasive sampling on the target request to obtain parameter samples, call order, and runtime evidence.

**Rules:**

- Prioritize `js-reverse_break_on_xhr`.
- Prioritize `js-reverse_evaluate_script` for lightweight runtime observation.
- Check `js-reverse_get_paused_info` immediately after a hit.
- Use `js-reverse_set_breakpoint_on_text` only if necessary.

### 3. Rebuild

**Goal:** Organize page evidence into locally iteratable Node reproduction materials.

**Rules:**

- Local environment supplementation must be based on page observation evidence.
- Do not allow empty imagination to supplement `window/document/navigator/crypto/storage`.
- Record only one minimal causal patch decision at a time.

### 4. Patch

**Goal:** Supplement the environment driven by errors and first divergence points until the local script stably produces the target parameters.

**Rules:**

- Check what is missing, then supplement it.
- Make only one minimal patch decision at a time.
- Retest immediately after each patch.
- Write every patch into the task record.

### 5. DeepDive

**Goal:** After local execution succeeds, proceed with deobfuscation, control flow restoration, and business logic purification.

**Rules:**

- If the current task is only for signature extraction, this phase can be downgraded.
- If long-term reuse of algorithm chains is required, this phase must be performed.
- **Issue #65 Obfuscation Bypass (U–AV §4):** JSVMP (AD) → `E-js-vmp`; CFF+String Array (AE) → `E-js-deobf`; DevTools/debugger Anti-debugging (AF) → `E-js-anti-debug`. Full trigger table see `../reverse-engineering/references/nonpe-format-cookbook.md`; AST details still use `references/ast-deobfuscation.md`.

## Execution Requirements

- All important steps must be written into local task artifacts.
- If you cannot explain why a tool is being called, do not call it.
- Prioritize using existing `js-reverse_*` or `jshookmcp` MCP capabilities for direct forensics; do not write scripts to recreate capabilities first.
- On failure, fallback per `references/fallbacks.md`.
- Output must follow `references/output-contract.md`.

## Required Reading References

- Automation Entry: `references/automation-entry.md`
- Parameter Defaults: `references/tool-defaults.md`
- Task Input Template: `references/task-input-template.md`
- MCP-Specific Task Orchestration: `references/mcp-task-template.md`
- Task Artifacts: `references/task-artifacts.md`
- Local Reproduction: `references/local-rebuild.md`
- Environment Patching: `references/env-patching.md`
- Node Reproduction: `references/node-env-rebuild.md`
- Instrumentation: `references/instrumentation.md`
- AST Deobfuscation: `references/ast-deobfuscation.md`
- Non-PE/JS Obfuscation Cookbook U–AV (AD/AE/AF): `../reverse-engineering/references/nonpe-format-cookbook.md`
- Fallback: `references/fallbacks.md`
- Output Contract: `references/output-contract.md`

---

## Routing Context

**Upstream Entry:** `skills/SKILL.md` (Master Controller), `routing.md`
**Upstream Alternatives:**
- anything-analyzer MCP (port 23816) browser tools can serve as alternatives or supplements.
- jshookmcp can serve as a stronger browser/CDP/Hook/Network/SourceMap/AST execution surface.
- `reverse-engineering/SKILL.md` (if the target is not frontend JS).

**Downstream Exits:**
- Needs environment supplementation → `references/env-patching.md`
- Needs local reproduction → `references/local-rebuild.md` / `references/node-env-rebuild.md`
- Needs deobfuscation → `references/ast-deobfuscation.md`
- If stuck, fallback → `references/fallbacks.md`

**Peer Modules:** anything-analyzer MCP (browser automation and HTTP capture capabilities can complement each other).

---

## On-Demand Bootstrap

The MCP capabilities relied upon by this skill can be installed via a unified bootstrap system; MCP client registration must explicitly select the target and will not write any global client configuration by default.

### Automation Capability Boundaries

| Capability | Auto-Registerable | Method | Description |
|------------|-------------------|--------|-------------|
| jshookmcp | ✓ | npm-mcp (npx start) | Register after explicitly selecting Claude / Codex / Both |
| anything-analyzer | ✓ | local-http-mcp | Service can auto-start; client registration must be explicit |
| Node.js | ✓ | winget install | Runtime dependency |

### Bootstrap Methods
```powershell
# Install and register jshookmcp；Codex Replace with Claude or Both
powershell -File "<skill-root>\scripts\bootstrap-reverse.ps1" -Capability @('jshookmcp') -McpHostTarget Codex

# Register and start anything-analyzer
powershell -File "<skill-root>\scripts\bootstrap-reverse.ps1" -Capability @('anything-analyzer') -StartServices -McpHostTarget Codex
```
### Important Notes

- After registering `jshookmcp`, you must **enable** this MCP server in the AI client to invoke it.
- If `-McpHostTarget` is not provided, only install/prepare capabilities and return `registration-required`; do not modify Claude or Codex configurations.
- `anything-analyzer` requires pnpm and project source code; bootstrap will automatically clone and install dependencies.
- If Node.js is not installed, bootstrap will first install Node.js 22 via winget.

<br><br>## Self-Check Before Claiming Task Completion (MUST PASS)

- [ ] Did I execute every step in the workflow (rather than just reading them)?
- [ ] Did I use real tool paths based on `tool-index`?
- [ ] Did I produce reproducible evidence (commands/scripts/screenshots/reports)?
- [ ] Did I complete and update the Checklist items required by RULES?
