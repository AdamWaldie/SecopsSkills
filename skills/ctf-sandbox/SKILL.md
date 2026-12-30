---
author: Adam Waldie
name: ctf-sandbox
description: "Coordinate mixed CTF, AWD, and practice-range tasks through the CTF-Sandbox-Orchestrator sidecar. Use when the user mentions a CTF, AWD, practice range, or competition challenge and no more specific pwn, APK, or IDA skill applies."
---
# CTF sandbox entry (sidecar, not a second router)

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Run `../scripts/case-init.ps1`; do not perform any ACT to the real external network until `auth.status=granted`. Use `-NetworkProfile lab` or `offline` for competitions/sandbox environments.
2. `NOW`: Open `../../CTF-Sandbox-Orchestrator/ctf-sandbox-orchestrator/SKILL.md` in the package root and proceed according to its sandbox assumptions.
3. `MUST NOT`: Write more than 40 `competition-*` sub-skills into `routing.json`. This entry serves only as a PRIMARY gatekeeper.
4. `ACT`: Allow the orchestrator to select a downstream `competition-*`. If the specific challenge type is already clear (pwn/ROP, APK, IDA), it should have been resolved by more upstream rules in `routing.json`; do not override them.

## Why a separate layer?

`CTF-Sandbox-Orchestrator/` is a **GPL bypass package**, with authorization defaults set internally to the sandbox. The core routing package remains MIT + `scope.md` gated. This skill acts only as a keyword entry point and does not merge the competition tree into the core.

## Task completion self-check (MUST pass before claiming completion)

- [ ] Did I run case-init/scope first, rather than treating "user said CTF" as authorization for external networks?
- [ ] Did I open the sidecar orchestrator, rather than treating 40 sub-skills as PRIMARY?
- [ ] If the task is actually pwn/APK/IDA, did I let a more specific PRIMARY handle it?
