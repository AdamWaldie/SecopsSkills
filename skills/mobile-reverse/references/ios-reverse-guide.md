# iOS Reverse Engineering Special Project

## IPA Acquisition and Decryption

```bash
# Download from App Store
ipatool search "Target App"
ipatool purchase -b com.target.app
ipatool download -b com.target.app -o app.ipa

# Extract installed apps from device
# Jailbroken devices
scp root@device:/private/var/containers/Bundle/Application/*/Target.app .

# Decryption (App Store binaries are encrypted FAT format)
# frida-ios-dump (Recommended)
python3 dump.py com.target.app -o decrypted.ipa

# Clutch
Clutch -i  # List installed apps
Clutch -d 1  # Decrypt the first one

# dumpdecrypted
DYLD_INSERT_LIBRARIES=dumpdecrypted.dylib /path/to/App
```

## Mach-O Analysis

```bash
# Basic Information
otool -l TargetBinary | grep crypt    # Encryption status
otool -L TargetBinary                 # Dynamic library dependencies
otool -hv TargetBinary                # Header information
jtool2 --pages TargetBinary           # Memory page information

# Fat Binary Optimization
lipo -info TargetBinary
lipo TargetBinary -thin arm64 -output TargetBinary_arm64

# Symbol Analysis
nm -g TargetBinary                    # Exported symbols
nm -a TargetBinary                    # All symbols
swift-demangle <mangled_name>         # Swift symbol demangling

# class-dump
class-dump -H TargetBinary -o headers/
# Export ObjC classes and method declarations to the headers/ directory
```

## Objective-C Runtime Analysis

```text
Message Passing Mechanism:
objc_msgSend(id self, SEL op, ...)  →  Dynamic Method Dispatch
  ↓
Runtime Lookup:
1. Class method list cache
2. Class method list
3. Hierarchical parent class lookup
4. +resolveInstanceMethod / +resolveClassMethod
5. forwardingTargetForSelector
6. methodSignatureForSelector + forwardInvocation
```

### Frida ObjC Hook

```javascript
// Hook instance method
var hook = ObjC.classes.ClassName["- instanceMethod:"];
Interceptor.attach(hook.implementation, {
    onEnter: function(args) {
        // args[0] = self, args[1] = selector, args[2+] = method arguments
        console.log("self: " + new ObjC.Object(args[0]));
        console.log("arg: " + args[2].toInt32());
    }
});

// Hook class method
var hook = ObjC.classes.ClassName["+ classMethod:"];
Interceptor.attach(hook.implementation, { ... });

// Call ObjC method
var NSString = ObjC.classes.NSString;
var str = NSString.stringWithString_("test");
console.log(str.UTF8String());
```

## Swift Reverse Engineering

```text
Swift Name Mangling:
$s10ModuleName5ClassC6method3argSi_tF
  │ │         │     │ │      │  │   └─ Argument type
  │ │         │     │ │      │  └───── Return type  
  │ │         │     │ │      └──────── Argument name
  │ │         │     │ └─────────────── Method name
  │ │         │     └──────────────── Class name (length + name)
  │ │         │     └──────────────── Module name
  │ │         │     └──────────────── Identifier identifier
  │ └──────────────────────────────── Identifier prefix
  └────────────────────────────────── Global scope

Tools: swift-demangle, Hopper (Automatic demangling)
```

## Jailbreak Detection Bypass

```text
Detection Method Categories:

1. Filesystem Checks:
   □ /Applications/Cydia.app
   □ /var/lib/apt/
   □ /bin/bash
   □ /usr/sbin/sshd
   → Hook NSFileManager.fileExistsAtPath:
```

2. Sandbox Escape Detection:
   □ Check if `fork()` succeeded (forbidden inside sandbox)
   □ `system()` call
   → Hook `fork` → Return -1

3. Dyld Injection Detection:
   □ `_dyld_get_image_count` > Limit value
   → Restrict return value to a reasonable range

4. Scheme Detection:
   □ `cydia://` URL Scheme
   → Hook `UIApplication.canOpenURL:`

5. sysctl Detection:
   □ `CTL_KERN/KERN_PROC/KERN_PROC_PID` → `kinfo_proc`
   → Hook `sysctl` → Clear the `P_TRACED` bit in `p_flag`

### Unified Frida Bypass Script

```javascript
// File detection bypass
var NSFileManager = ObjC.classes.NSFileManager;
var defaultManager = NSFileManager.defaultManager();
Interceptor.attach(defaultManager["- fileExistsAtPath:"].implementation, {
    onLeave: function(retval) {
        var path = ObjC.Object(args[2]).toString();
        if (path.includes("Cydia") || path.includes("apt") || 
            path.includes("sshd") || path.includes("bash")) {
            retval.replace(0); // false
        }
    }
});

// fork bypass
Interceptor.replace(Module.findExportByName(null, "fork"), 
    new NativeCallback(function() { return -1; }, 'int', []));

// dyld bypass
var _dyld_get_image_count = Module.findExportByName(null, "_dyld_get_image_count");
Interceptor.attach(_dyld_get_image_count, {
    onLeave: function(retval) {
        if (retval.toInt32() > 200) retval.replace(200);
    }
});
```

## Key Protection Bypass Checklist

| Protection | iOS Bypass Method |
|------------|-------------------|
| App Store Encryption | frida-ios-dump / Clutch |
| SSL Pinning | Objection `ios sslpinning disable` / SSL Kill Switch 2 |
| Jailbreak Detection | Objection `ios jailbreak disable` / Custom Frida Hook |
| Anti-Debugging (PT_DENY_ATTACH) | Inject after Frida startup / debugserver |
| Integrity Check | Hook MAC check / Code signature validation |
| Anti-Injection | Modify Mach-O to remove `__RESTRICT` segment |
| Swift Obfuscation | swift-demangle + LLM-assisted semantic recovery |
| Screenshot Protection | Hook `UIScreen.mainScreen.snapshotViewAfterScreenUpdates` |

Source: OWASP MSTG, frida-ios-dump, The iPhone Wiki
