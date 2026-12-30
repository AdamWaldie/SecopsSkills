# Advanced Android Reverse Engineering Reference

> Covers Native SO analysis, advanced Frida usage, SSL Pinning bypass, Root detection evasion, anti-tampering and deobfuscation, and Flutter/React Native reverse engineering.

---

## Native SO Reverse Engineering

### Analysis Workflow

```text
1. Extract .so files from the APK
   unzip app.apk lib/arm64-v8a/*.so -d extracted/

2. Verify architecture and basic information
   file libxxx.so
   rabin2 -I libxxx.so

3. Locate JNI entry points
   - Search for JNI_OnLoad (dynamic registration)
   - Search for Java_com_xxx_yyy (static registration)
   - nm -D libxxx.so | grep -i java

4. Load and analyze in IDA/Ghidra
   - Import JNI header files (jni.h type)
   - Annotate JNIEnv* parameters
   - Locate RegisterNatives calls (function table for dynamic registration)

5. Pinpoint critical logic
   - Trace from Java layer native method names
   - Cross-reference from strings (keys, URLs, error messages)
   - Trace calls to crypto library functions (AES/MD5/SHA)
```

### JNI Function Registration

```c
// Static registration: function name = Java_package_class_method
JNIEXPORT jstring JNICALL Java_com_example_app_Security_getSign(
    JNIEnv *env, jobject thiz, jstring input) { ... }

// Dynamic registration: call RegisterNatives in JNI_OnLoad
static JNINativeMethod methods[] = {
    {"getSign", "(Ljava/lang/String;)Ljava/lang/String;", (void*)native_getSign},
};

JNIEXPORT jint JNI_OnLoad(JavaVM *vm, void *reserved) {
    JNIEnv *env;
    vm->GetEnv((void**)&env, JNI_VERSION_1_6);
    jclass clazz = env->FindClass("com/example/app/Security");
    env->RegisterNatives(clazz, methods, sizeof(methods)/sizeof(methods[0]));
    return JNI_VERSION_1_6;
}
```

### Tips for Analyzing JNI in IDA

```text
1. Import JNI type library
   File → Load File → Parse C Header → jni.h

2. Annotate the first parameter as JNIEnv*
   Right-click parameter → Set type → JNIEnv*
   This allows env->FindClass / env->GetMethodID and other calls to be automatically recognized

3. Locate RegisterNatives
   Search for calls to JNIEnv vtable offset 0x35C (ARM64)
   → The third argument is a JNINativeMethod array
   → Extract all native function addresses from the array
```

---

## Advanced Frida Usage

### Hooking Native Functions

```javascript
// Hook libc functions
Interceptor.attach(Module.findExportByName("libc.so", "open"), {
    onEnter: function(args) {
        this.path = args[0].readUtf8String();
        console.log("[open] " + this.path);
    },
    onLeave: function(retval) {
        if (this.path.includes("su") || this.path.includes("magisk")) {
            console.log("[open] Blocked root check: " + this.path);
            retval.replace(-1);  // Return failure
        }
    }
});

// Hook functions in custom SO
var base = Module.findBaseAddress("libsecurity.so");
var targetFunc = base.add(0x1234);  // Offset address
Interceptor.attach(targetFunc, {
    onEnter: function(args) {
        console.log("arg0: " + args[0].readUtf8String());
    },
    onLeave: function(retval) {
        console.log("return: " + retval.readUtf8String());
    }
});
```

### Hooking Java Methods

```javascript
Java.perform(function() {
    // Hook instance method
    var Security = Java.use("com.example.app.Security");
    Security.getSign.implementation = function(input) {
        console.log("[getSign] input: " + input);
        var result = this.getSign(input);  // Call original method
        console.log("[getSign] output: " + result);
        return result;
    };

    // Hook constructor
    Security.$init.overload('java.lang.String').implementation = function(key) {
        console.log("[Security.<init>] key: " + key);
        this.$init(key);
    };

    // Hook overloaded method
    Security.encrypt.overload('java.lang.String', 'int').implementation = function(data, mode) {
        console.log("[encrypt] data=" + data + " mode=" + mode);
        return this.encrypt(data, mode);
    };
});
```

### Memory Search and Modification

```javascript
// Search for strings in memory
Process.enumerateModules().forEach(function(module) {
    if (module.name === "libtarget.so") {
        Memory.scan(module.base, module.size, "48 65 6C 6C 6F", {  // "Hello"
            onMatch: function(address, size) {
                console.log("Found at: " + address);
            }
        });
    }
});

// Modify memory (patch instruction)
var addr = Module.findBaseAddress("libsecurity.so").add(0x5678);
Memory.patchCode(addr, 4, function(code) {
    var writer = new Arm64Writer(code, {pc: addr});
    writer.putNop();  // Replace with NOP
    writer.flush();
});
```

---

## SSL Pinning Bypass

### General Solution (Recommended)

```javascript
// Frida General SSL Pinning Bypass
// Source: https://github.com/0xCD4/SSL-bypass
Java.perform(function() {
    // 1. TrustManager Bypass
    var TrustManager = Java.registerClass({
        name: 'com.custom.TrustManager',
        implements: [Java.use('javax.net.ssl.X509TrustManager')],
        methods: {
            checkClientTrusted: function(chain, authType) {},
            checkServerTrusted: function(chain, authType) {},
            getAcceptedIssuers: function() { return []; }
        }
    });

    // 2. SSLContext Replacement
    var SSLContext = Java.use('javax.net.ssl.SSLContext');
    var sslContext = SSLContext.getInstance("TLS");
    sslContext.init(null, [TrustManager.$new()], null);

    // 3. OkHttp CertificatePinner Bypass
    try {
        var CertificatePinner = Java.use('okhttp3.CertificatePinner');
        CertificatePinner.check.overload('java.lang.String', 'java.util.List').implementation = function() {};
    } catch(e) {}
});
```

### Framework-Specific Bypasses

| Framework | Bypass Method |
|---|---|
| OkHttp3 | Hook `CertificatePinner.check` to return empty |
| Retrofit | Same as OkHttp (uses OkHttp underneath) |
| Volley | Hook the SSL factory in `HurlStack` |
| Flutter | Hook `SecurityContext` in `dart:io` (requires special scripts) |
| React Native | Hook `OkHttpClientProvider` |
| WebView | Hook `WebViewClient.onReceivedSslError` |

### Flutter Specifics

```javascript
// Flutter SSL Pinning Bypass (requires finding the ssl_verify_peer_cert function)
var flutter_lib = Module.findBaseAddress("libflutter.so");
// Search for the signature of ssl_verify_peer_cert
var pattern = "FF 03 05 D1 FD 7B 0F A9";  // ARM64 signature
Memory.scan(flutter_lib, Module.findModuleByName("libflutter.so").size, pattern, {
    onMatch: function(address) {
        Interceptor.replace(address, new NativeCallback(function() {
            return 0;  // Return success
        }, 'int', []));
    }
});
```

---

## Root Detection Bypass

### Common Detection Methods

| Detection Method | Bypass Method |
|---|---|
| Check `/system/app/Superuser.apk` | Hook `File.exists()` to return false |
| Check `su` command | Hook `Runtime.exec()` to intercept su calls |
| Check `/proc/self/mounts` | Hook file reading to filter Magisk-related entries |
| SafetyNet/Play Integrity | Magisk Hide / Zygisk + Shamiko |
| Check Magisk package name | Randomize Magisk package name |
| Check `/data/adb/` | Hook `opendir`/`access` |

### Frida General Root Bypass

```javascript
Java.perform(function() {
    // Hook File.exists
    var File = Java.use("java.io.File");
    File.exists.implementation = function() {
        var path = this.getAbsolutePath();
        var blacklist = ["su", "Superuser", "magisk", "busybox", "xposed"];
        for (var i = 0; i < blacklist.length; i++) {
            if (path.toLowerCase().includes(blacklist[i])) {
                return false;
            }
        }
        return this.exists();
    };

    // Hook System.getProperty
    var System = Java.use("java.lang.System");
    System.getProperty.overload('java.lang.String').implementation = function(key) {
        if (key === "ro.debuggable" || key === "ro.secure") {
            return "1";
        }
        return this.getProperty(key);
    };
});
```

---

## Hardening/Shell Detection and Unshelling

### Common Hardening Vendors

| Vendor | Identification Feature | Unshell Method |
|---|---|---|
| 360 Hardening | `libjiagu.so`, `com.stub.StubApp` | FART / Frida dump dex |
| Tencent LeGuo | `libshell*.so`, `com.tencent.StubShell` | FART / BlackDex |
| BangBao Hardening | `libDexHelper.so`, `com.secneo.apkwrapper` | FART |
| AiJianMi | `libexec.so`, `s.h.e.l.l` | Frida dump |
| NetEase YiDun | `libnesec.so` | Frida dump |
| Naga | `libnaga.so` | Frida dump |

### General Unshell Methods

```text
Method 1: FART (ART environment unshelling)
- Flash FART ROM or use the Frida version of FART
- Automatically dump all dex files loaded by ClassLoader
```

Method 2: Frida DEX Dump
- `frida -U -f com.target.app -l dex_dump.js`
- Hook at `DexFile::OpenMemory` to dump the dex in memory

Method 3: BlackDex
- Rootless deobfuscation tool
- Directly install the BlackDex APK, select the target app for deobfuscation

Method 4: Manual Dump
- Enumerate all ClassLoaders using Frida
- Locate the app's ClassLoader → Retrieve the DexFile object
- Read the dex memory region and save it

### Frida DEX Dump Script

```javascript
Java.perform(function() {
    Java.enumerateClassLoaders({
        onMatch: function(loader) {
            try {
                var dexFiles = loader.getDexFileList();
                console.log("ClassLoader: " + loader);
                console.log("  DEX files: " + dexFiles);
            } catch(e) {}
        },
        onComplete: function() {}
    });
});
```

---

## Reverse Engineering React Native / Flutter

### React Native

```text
1. Extract APK → assets/index.android.bundle (JS code)
2. Format JS → Search for API addresses, keys, and signature logic
3. If Hermes bytecode (.hbc files) exist → Decompile using hermes-dec
4. Hook: Use Frida to hook the Java layer's ReactBridge
```

### Flutter

```text
1. Flutter code is compiled into libapp.so (Dart AOT)
2. Cannot directly decompile to Dart source code
3. Analysis methods:
   - reFlutter tool: Patch libflutter.so to get snapshot
   - Doldrums: Parse Dart snapshot to restore class/function info
   - Frida hook critical functions within libflutter.so
4. Network analysis: Flutter does not use system proxy, requires special SSL handling
```

---

## Tool Quick Reference

| Tool | Purpose | Installation |
|------|---------|--------------|
| jadx | Java decompilation | Already in bootstrap |
| apktool | Unpack/Repackage APK | Already in bootstrap |
| Frida | Dynamic Hooking | `pip install frida-tools` |
| Objection | Frida wrapper (easier to use) | `pip install objection` |
| MobSF | Automated mobile security analysis | Docker deployment |
| BlackDex | Rootless deobfuscation | APK installation |
| FART | ART deobfuscation | Flash ROM or use Frida version |
| hermes-dec | Hermes bytecode decompilation | npm install |
| reFlutter | Flutter reverse engineering aid | pip install |
| Magisk + Shamiko | Root hiding | Flash |

---

## Reference Resources

| Resource | Description | Link |
|----------|-------------|------|
| OWASP MASTG | Mobile Application Security Testing Guide | https://mas.owasp.org/ |
| FridaBypassKit | General bypass framework | https://github.com/okankurtuluss/FridaBypassKit |
| SSL-bypass | General SSL Pinning bypass | https://github.com/0xCD4/SSL-bypass |
| awesome-frida | Frida resource collection | https://github.com/dweinstein/awesome-frida |
| Android Security Awesome | Android security resources | https://github.com/ashishb/android-security-awesome |
