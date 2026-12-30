---
author: Adam Waldie
name: apk-reverse
description: "Use for Android APK reverse engineering from a CLI, including unpacking, Java decompilation, smali changes, rebuilding, Frida hooks, and native .so analysis when needed. Prefer locally installed jadx, apktool, Frida, adb, ida-reverse, and radare2."
---
## ACTION REQUIRED (Execute immediately after reading)

> Compare endpoint extraction/Frida adaptive capabilities with community standards: `../references/community-security-skills.md`; dynamic analysis requires authorized device scoping.

1. `NOW`: Read `../field-journal/precedent-reverse.md` — confirm this skill's operation is an authorized routine action.
2. `NOW`: Verify if the current task falls within the scope of this skill.
3. `NEXT`: Read `../tool-index.md` to validate tool availability and actual paths.
4. `NEXT`: If a tool is missing, invoke bootstrap; do not guess paths.
5. `ACT`: Enter the first step of the "workflow" and execute it; do not stop at the confirmation state.

# APK Reverse CLI Job Specification

## Scope of Application

Prioritize using this skill when tasks belong to the following scenarios:

- Analyzing Java business logic within an APK
- Locating login, signature, risk control, certificate verification, or root detection mechanisms
- Viewing and modifying `AndroidManifest.xml`
- Viewing and modifying smali code
- Repackaging APKs
- Using Frida for dynamic Hooking of Java/native code
- Switching to native analysis when the APK contains `.so` files

## CLI Tools Verified Available on Current Machine

- `jadx` `1.5.5`
- `apktool` `3.0.2`
- `frida-ps` `17.9.6`
- `adb`
- `java`

## Scenarios Requiring Priority Use of Scripts

The following workflows are high-frequency and prone to parameter errors; prioritize using the skill's built-in scripts:

- Complete `jadx + apktool` disk writes and generate summaries in one go: `scripts/decode.ps1`
- Perform Frida device checks, process listing, spawn/attach injection: `scripts/frida-run.ps1`
- Rebuild, align, sign, and install APKs: `scripts/rebuild-sign-install.ps1`
- Quickly extract key components and permissions from the Manifest: `scripts/manifest-summary.ps1`

The following single-line commands should be called directly without separate encapsulation:

- `adb devices`
- `adb logcat`
- `frida-ps -U`
- `jadx --version`
- `apktool --version`

## Built-in Scripts

### `scripts/decode.ps1`

Purpose:

- Unified execution of `jadx` and `apktool`
- Creates task output directories in the same folder as the original APK by default
- Outputs summaries including `package`, `java_files`, `smali_dirs`, `so_files`, etc.
- Compatible with scenarios where `jadx` encounters partial decompilation errors but still yields usable artifacts

Example:

```powershell
pwsh -File "<skill-root>\apk-reverse\scripts\decode.ps1" -ApkPath "D:\DOWNLOAD\app.apk" -Clean
pwsh -File "<skill-root>\apk-reverse\scripts\decode.ps1" -ApkPath "D:\DOWNLOAD\app.apk" -Name demo -SkipJadx
```

### `scripts/frida-run.ps1`

Purpose:

- Unified entry point for Frida device, process, spawn/attach operations
- Avoids confusion when manually writing parameters like `-f`, `-n`, `-U`

Example:

```powershell
pwsh -File "<skill-root>\apk-reverse\scripts\frida-run.ps1" -ListDevices
pwsh -File "<skill-root>\apk-reverse\scripts\frida-run.ps1" -Usb -ListProcesses
pwsh -File "<skill-root>\apk-reverse\scripts\frida-run.ps1" -Usb -Spawn -Package com.example.app -ScriptPath "D:\hooks\test.js"
```

### `scripts/rebuild-sign-install.ps1`

Purpose:

- Rebuild APK using `apktool b`
- Align with `zipalign`
- Sign and verify with `apksigner`
- Optionally directly `adb install`

Example:

```powershell
pwsh -File "<skill-root>\apk-reverse\scripts\rebuild-sign-install.ps1" -ProjectDir "C:\work\apktool_out" -Clean
pwsh -File "<skill-root>\apk-reverse\scripts\rebuild-sign-install.ps1" -ProjectDir "C:\work\apktool_out" -Install -Reinstall -DeviceSerial "127.0.0.1:7555"
```

Notes:

- By default, generates and reuses a debug keystore
- By default, outputs to the same directory as `ProjectDir` for easy consolidation with original packages and unpacked directories

### `scripts/manifest-summary.ps1`

Purpose:

- Extract package name
- List permissions
- List activities/services/receivers/providers
- Highlight the main launch activity

Example:

```powershell
pwsh -File "<skill-root>\apk-reverse\scripts\manifest-summary.ps1" -ManifestPath "C:\work\apktool_out\AndroidManifest.xml"
```

To analyze `.so`, `lib/arm64-v8a/*.so`, and `lib/armeabi-v7a/*.so` files, combined with:

- `ida-reverse`
- `radare2`

## Tool Responsibilities

### `jadx`

Used for:

- Java decompilation and reading
- Searching package names, class names, and method names
- Understanding APK high-level logic first

Common commands:

```bash
jadx -d jadx_out app.apk
jadx --single-class com.example.LoginActivity -d jadx_out app.apk
jadx --deobf -d jadx_out app.apk
```

### `JEB Pro` (Optional Commercial Tool)

Used for:

- Cross-verifying Android DEX / APK / ARM and performing deep decompilation
- Supplementing static analysis when JADX output is incomplete or heavily obfuscated
- Validating class, method, and call relationships for the same target using a second toolchain

Boundaries:

- JEB Pro is commercial software; users must obtain and install it with a valid license themselves. This package will not download, crack, or bypass licenses.
- Only invoke if `tool-index` confirms JEB is available on the local machine; otherwise continue using `jadx`, `apktool`, Ghidra, IDA, or radare2.
- Third-party JEB MCP bridges are not dependencies of this package. Before installation, review source code, permissions, network behavior, and version against `../ops/skill-supply-chain.md`, then obtain explicit user confirmation for registration.

### `apktool`

Used for:

- Unpacking APKs
- Viewing and modifying `AndroidManifest.xml`
- Viewing and modifying smali files
- Rebuilding APKs

Common commands:

```bash
apktool d app.apk -o apktool_out
apktool b apktool_out -o rebuilt.apk
```

### `frida`

Used for:

- Dynamically observing Java method calls
- Hooking native exported functions
- Bypassing root detection, certificate verification, and debug detection

Common commands:

```bash
frida-ps -U
frida -U -f com.example.app -l hook.js
frida-trace -U -f com.example.app -j '*!*certificate*'
```

### `adb`

Used for:

- Connecting to devices
- Installing APKs
- Viewing logs
- Pulling files

Common commands:

```bash
adb devices
adb install -r app.apk
adb shell pm list packages
adb logcat
adb pull /data/local/tmp/file .
```

## Recommended Workflow

### 1. Triage

First determine the APK's general composition without rushing to modify or hook it.

Suggested actions:

1. Export Java code using `jadx -d jadx_out app.apk`
2. Export smali and resources using `apktool d app.apk -o apktool_out`
3. Review:
   - `AndroidManifest.xml`
   - The main `package`
   - `application`, `activity`, `service`, `receiver` components
   - Whether `.so` files exist in the `lib/` directory

Refer to Issue #65 for threat morphology quick reference (authorized samples/devices; see `../reverse-engineering/references/nonpe-format-cookbook.md` §7–8):

- Transparent/hidden icons (AU): `aapt dump badging` + manifest theme/label/icon → `E-android-hidden-icon-manifest`
- Magisk/script rooting features and remote curl|sh (AR/AS) → Document characteristics and URLs, **do not execute** destructive commands
- Persistence paths (AT): `service.d`, `priv-app`, etc. → `E-android-persistence`

### 2. Java Logic Observation

Prioritize reading from `jadx_out`:

- `MainActivity`
- `Application`
- Classes related to login, networking, encryption, and risk control
- Third-party SDK initialization classes

Common keywords:

- `login`
- `sign`
- `encrypt`
- `cipher`
- `token`
- `root`
- `certificate`
- `trust`
- `okhttp`
- `retrofit`
- `webview`

If Java code is readable, locate business logic here first.

### 3. Smali and Resource Layer Confirmation

When `jadx` results are incomplete, heavily obfuscated, or actual patching is required, switch to `apktool_out`:

- Review `smali*/`
- Review `res/values/strings.xml`
- Review `AndroidManifest.xml`

Prioritize patching:

- `android:exported`
- Debug flags
- Root detection return values
- Login verification logic
- Certificate validation branches

### 4. Rebuild and Install

After modifications:

```bash
apktool b apktool_out -o rebuilt.apk
```

Or use a script for a closed-loop process:

```powershell
pwsh -File "<skill-root>\apk-reverse\scripts\rebuild-sign-install.ps1" -ProjectDir "apktool_out" -Install -Reinstall -DeviceSerial "127.0.0.1:7555"
```

- This skill guarantees only the `apktool` rebuild chain.
- If formal installation on a device is required later, the signing process is typically still needed.
- If the task enters the signing/alignment phase, supplement with `apksigner` / `zipalign`.

### 5. Dynamic Hooking

When static analysis is insufficient, use Frida:

- Hook login functions.
- Hook key points in `OkHttp` / `Retrofit` / `WebView`.
- Hook `javax.crypto`, `MessageDigest`.
- Hook root detection functions.
- Hook SSL pinning logic.

Principles:

- First hook the Java layer, then determine if a native hook is needed.
- First print parameters and return values, then decide whether to actively modify return values.

Suggestions:

- For simple one-off commands, use `frida-*` directly.
- For stable reusable injection workflows, prioritize using `scripts/frida-run.ps1`.

### 6. Native `.so` Diversion

If the APK contains critical `.so` files:

- Use `apktool` or `jadx` to locate `lib/**/*.so`.
- If you only need exported symbols, strings, or quick triage, use `radare2`.
- For long-term deep analysis, decompilation, renaming, and type restoration, use `ida-reverse`.

Switch to native immediately upon encountering these signals:

- The Java layer is merely a JNI wrapper.
- Core signing logic resides outside Java.
- Critical logic disappears after `System.loadLibrary()`.
- Certificate verification/risk control occurs within `.so`.

## Output Requirements

The final output must clearly state:

- Entry components and key classes.
- Whether critical logic resides in Java, smali, or `.so`.
- Confirmed sensitive points: login, signing, root, SSL, WebView, JNI.
- If a patch was applied, specify what was changed.
- If hooking was performed, specify which class/method/exported function was hooked.

## Prohibitions

- Do not blindly modify smali at the start.
- Do not write hooks before reviewing the manifest and main entry point.
- Do not equate incomplete Java decompilation with "logic unanalyzable."
- Do not persistently struggle with the Java layer when `.so` clearly carries core logic.

## Quick Command Reference

```bash
# Decompile Java
jadx -d jadx_out app.apk

# Unpack APK
apktool d app.apk -o apktool_out

# Rebuild APK
apktool b apktool_out -o rebuilt.apk

# Device and Process
adb devices
frida-ps -U

# Start and Inject
frida -U -f com.example.app -l hook.js
```

---

## Routing Context

**Upstream Entry**: `skills/SKILL.md` (Master Control), `routing.md`
**Downstream Exit**:
- Core logic in `.so` → `ida-reverse/` or `radare2/`
- Requires dynamic Hooking/Verification → `reverse-engineering/tools-dynamic.md` (Frida section)
- General Reverse Engineering Methodology → `reverse-engineering/SKILL.md`

**Peer Modules**: `reverse-engineering/` (.so analysis and advanced Frida usage)

---

## On-Demand Bootstrap

This skill's entry script is integrated into the unified bootstrap system. If tools are missing, it will not throw an error directly but will automatically attempt installation.

### Automation Capability Boundaries

| Tool | Auto-installable | Installation Method | Notes |
|------|-----------------|--------------------|-------|
| jadx | ✓ | GitHub Release ZIP | Automatically downloads and extracts to `%USERPROFILE%\Tools\jadx\` |
| apktool | ✓ | GitHub Release JAR + wrapper | Automatically downloads the jar and generates a bat file to `%USERPROFILE%\Tools\apktool\` |
| JEB Pro | ✗ | Manual installation with valid license | Optional Android / ARM cross-validation tool; third-party MCP bridge requires separate audit |
| frida / frida-ps | ✓ | pip install frida-tools | Requires Python to be installed |
| adb | ✓ | winget / fallback path | Automatically installs Android Platform-Tools |
| zipalign | ✗ | Manual installation of Android Build-Tools | `sdkmanager "build-tools;35.0.0"` |
| apksigner | ✗ | Manual installation of Android Build-Tools | Same as above |

### Bootstrap Triggers

- `scripts/decode.ps1`: Automatically calls `bootstrap-reverse.ps1` if jadx or apktool is missing.
- `scripts/rebuild-sign-install.ps1`: Automatically calls bootstrap if adb or apktool is missing.
- `scripts/frida-run.ps1`: Currently still manual check (Frida is usually installed via pip).

### On Bootstrap Failure

If automatic installation fails, the script will throw a clear error with a link for manual installation. Common causes:
- Network issues (GitHub API / PyPI unreachable)
- winget unavailable (Windows version too low)
- Java not installed (apktool depends on JDK)


## Task Completion Self-Check (MUST pass before claiming completion)

- [ ] Did I execute every step in the workflow (rather than just reading them)?
- [ ] Did I use real tool paths based on `tool-index`?
- [ ] Did I produce reproducible evidence (commands/scripts/screenshots/reports)?
- [ ] Did I complete and write back all Checklist items required by RULES?
- [ ] If hidden icons/trigger sequences/persistence clues are detected: Did I record E-android-* Evidence per the U–AV cookbook (within authorization limits)?
