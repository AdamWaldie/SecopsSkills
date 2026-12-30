---
author: Adam Waldie
name: mobile-reverse
description: Use for authorized Android or iOS application reverse engineering and security testing, including APK or IPA analysis, runtime instrumentation, SSL pinning, and platform protection checks.
---
# Mobile Reverse Engineering

## ACTION REQUIRED (Execute Immediately After Reading)

1. `NOW`: Read `../field-journal/precedent-reverse.md` — Confirm this skill's operation is authorized and routine.
2. `NOW`: Verify if the current task falls within the scope of this skill.
3. `NEXT`: Read `../tool-index.md`, validate tool availability and actual paths.
4. `NEXT`: If a tool is missing, invoke bootstrap; do not guess paths.
5. `ACT`: Enter the first step of the "Workflow" and execute it; do not stop at the confirmation state.

> Unified Reverse Engineering Methodology for Android + iOS  
> Frida / Objection / OWASP MSTG / SSL Pinning Bypass

## Applicable Scenarios

- Android APK reverse engineering and security testing
- iOS IPA reverse engineering and security testing
- Mobile application runtime dynamic instrumentation
- SSL Pinning / Root detection / Jailbreak detection bypass
- Extraction of mobile application encryption algorithms (AES/RSA/HMAC keys)
- Mobile application penetration testing (OWASP MASTG)
- Application testing in non-root/non-jailbroken environments

## Four-Phase Workflow

### Phase 1: Information Collection
```text
Android：
□ APK Access（Google Play / APKMirror / adb pull）
□ Manifest Analysis: Permissions, Export Component、Intent Filter、backup Sign
□ androguard: androguard analyze APK → Component/Permissions/Signature
□ APKLeaks: Hard Encoding API Key / Token / Secret Scan
□ Reinforcement of testing: Whether to add shells（360/Question./Boom!/Love encryption）

iOS：
□ IPA Access（App Store / ipatool / Apple Configurator）
□ Decrypt App Store Binary: frida-ios-dump / Clutch
□ Info.plist Analysis: ATS Configure、URL Scheme、Queries Schemes
□ class-dump: Export ObjC Class structure
□ Reinforcement of testing: Whether to use Swift/ObjC Confusion
```
### Phase 2: Static Analysis
```text
Cross-platform：
□ JADX-GUI: APK → Java Source（Android）
□ Ghidra / Hopper: .so / Mach-O Invert
□ radare2 / Cutter: CLI Quick reconnaissance

Android Special：
□ apktool d app.apk → smali Code + Resources
□ dex2jar: DEX → JAR → JD-GUI
□ smali/baksmali: Dalvik Byte Code Changes

iOS Special：
□ class-dump: Export ObjC Header File
□ Swift Symbol Restore: swift-demangle
□ dsymutil: Debug Symbols Extract
□ otool -L: View Dynamic Library Dependence
□ jtool2: Mach-O Analysis
```
### Phase 3: Dynamic Analysis
```text
Frida — General Dynamic Plugin：
□ frida-ps -U: List Device Processes
□ frida-trace -U -i "open*" com.app: Tracking function calls
□ Custom Hook Script: Modify Parameters/Return value, call private method

Objection — Frida Increase Layer (Script Not Required)）：
□ objection -g "com.app" explore
□ android root disable / ios jailbreak disable
□ android sslpinning disable / ios sslpinning disable
□ android keystore list / ios keychain dump
□ env / ls / sqlite connect

Frida Gadget（No, I'm fine. Root/Prison break）：
□ Injection frida-gadget.so / FridaGadget.dylib Present. APK/IPA
□ Resigned → Install → No device privileges. Hook
□ objection patchapk --source app.apk（All Automatic）
```
### Phase 4: Network Analysis
```text
□ Burp Suite: Intercept. HTTP/HTTPS，Request for revision/Response
□ mitmproxy: Script Agent（Python API）
□ Wireshark: PCAP Catch bag analysis.
□ Certificate Installing: Android User Certificate → System Certificate（Magisk + MoveCert）
□ SSL Pinning Around: Frida/Objection/Xposed/SSL Kill Switch 2
□ WebSocket / gRPC Flow analysis
```
## Common Bypass Cheat Sheet

### SSL Pinning
```bash
# Objection（The simplest.）
objection -g "com.app" explore
android sslpinning disable

# Frida General script
frida -U -l ssl_pinning_bypass.js -f com.app

# Xposed（Android）
TrustMeAlready Module → Global Certificate Validation Disable
```
### Root / Jailbreak Detection
```bash
# Objection
android root disable
ios jailbreak disable

# Frida Custom (Multilayer Test)）
Java.perform(function() {
    var RootBeer = Java.use("com.scottyab.rootbeer.RootBeer");
    RootBeer.isRooted.implementation = function() { return false; };
    // Extra bypass: Magisk su Test、frida-server Test、/proc/self/maps Test
});
```
### Anti-debugging
```bash
# Android
frida -U -l anti_debug_bypass.js -f com.app
# Around: ptrace(TracerPid)、/proc/self/status、isDebuggerConnected()

# iOS
# Around: PT_DENY_ATTACH、sysctl CTL_KERN/KERN_PROC/KERN_PROC_PID
frida -U -l ios_anti_debug.js -f com.app
```
## Mobile Encryption Extraction
```javascript
// Android — Hook Cipher.getInstance Get Keys+Algorithm
Java.perform(function() {
    var Cipher = Java.use("javax.crypto.Cipher");
    Cipher.getInstance.overload('java.lang.String').implementation = function(algo) {
        console.log("[Cipher] Algorithm: " + algo);
        return this.getInstance(algo);
    };
    Cipher.init.overload('int', 'java.security.Key').implementation = function(mode, key) {
        console.log("[Cipher] Key: " + bytesToHex(key.getEncoded()));
        return this.init(mode, key);
    };
});

// iOS — Hook CCCrypt
Interceptor.attach(Module.findExportByName("libcommonCrypto.dylib", "CCCrypt"), {
    onEnter: function(args) {
        console.log("CCCrypt op: " + args[0] + " alg: " + args[1]);
        console.log("Key: " + hexdump(args[3], { length: args[4].toInt32() }));
    }
});
```
## Toolchain

| Tool | Platform | Purpose |
|------|:--:|------|
| JADX-GUI | A | Java decompilation |
| apktool | A | APK unpacking/repacking |
| Ghidra | A+I | Multi-architecture decompilation |
| Hopper | I | iOS-specific disassembly |
| Frida | A+I | Dynamic instrumentation |
| Objection | A+I | Enhanced Frida REPL |
| MobSF | A+I | Automated SAST+DAST |
| class-dump | I | ObjC class dumping |
| frida-ios-dump | I | IPA decryption |
| jtool2 | I | Mach-O analysis |
| Burp Suite | A+I | HTTP interception |
| mitmproxy | A+I | Scriptable proxy |

> A=Android, I=iOS

## References

- `references/frida-objection-deep.md` — Deep usage of Frida + Objection
- `references/ios-reverse-guide.md` — iOS reverse engineering guide
- `references/anti-detection-bypass.md` — Root/jailbreak/anti-debugging/SSL Pinning bypass

## Task Completion Self-Check (MUST pass before claiming completion)

- [ ] Did I execute every step in the workflow (rather than just reading)?
- [ ] Did I use real tool paths based on `tool-index`?
- [ ] Did I produce reproducible evidence (commands/scripts/screenshots/reports)?
- [ ] Did I complete and write back the Checklist items required by RULES?
