# Deep Usage of Frida + Objection

## Frida Core API

### Java Runtime (Android)
```javascript
Java.perform(function() {
    // Get Class Examples
    var String = Java.use("java.lang.String");

    // Hook Static Method
    var System = Java.use("java.lang.System");
    System.getProperty.overload('java.lang.String').implementation = function(key) {
        console.log("System.getProperty: " + key);
        return this.getProperty(key);
    };

    // Hook Construct Functions
    var File = Java.use("java.io.File");
    File.$init.overload('java.lang.String').implementation = function(path) {
        console.log("File opened: " + path);
        return this.$init(path);
    };

    // Element Class Loaded
    Java.enumerateLoadedClasses({
        onMatch: function(className) { console.log(className); },
        onComplete: function() {}
    });

    // Modify Return Value
    var RootDetector = Java.use("com.app.security.RootDetector");
    RootDetector.isDeviceRooted.implementation = function() {
        return false;
    };
});
```
### Native Layer (Android + iOS)
```javascript
// Hook Export Functions
Interceptor.attach(Module.findExportByName(null, "open"), {
    onEnter: function(args) {
        this.path = Memory.readUtf8String(args[0]);
    },
    onLeave: function(retval) {
        console.log("open(" + this.path + ") = " + retval);
    }
});

// Hook Any address (by offset)）
var base = Module.findBaseAddress("libnative.so");
var target = base.add(0x12345);
Interceptor.attach(target, {
    onEnter: function(args) {
        console.log("Function called from: " + Thread.backtrace(this.context, Backtracer.ACCURATE)
            .map(DebugSymbol.fromAddress).join('\n'));
    }
});

// Modify Return Value
Interceptor.attach(Module.findExportByName(null, "strcmp"), {
    onLeave: function(retval) {
        if (retval.toInt32() === 0) return; // strings equal, skip
        // Force match
        retval.replace(0);
    }
});
```
### Objective-C Runtime (iOS)
```javascript
// Hook ObjC Methodology
var hook = ObjC.classes.ViewController["- viewDidLoad"];
Interceptor.attach(hook.implementation, {
    onEnter: function(args) {
        console.log("viewDidLoad called");
    }
});

// Count all categories
ObjC.enumerateLoadedClasses({
    onMatch: function(className) { console.log(className); },
    onComplete: function() {}
});

// Call ObjC Methodology
var NSString = ObjC.classes.NSString;
var str = NSString.stringWithString_("Hello from Frida");
```
## Objection Command Quick Reference

### General
```bash
objection -g "com.app" explore           # Start
objection -g "com.app" explore -q        # Quietly start (injected without waiting)）
objection patchapk --source app.apk      # Auto Injection Frida Gadget
objection signapk --source app.apk       # Sign only

# File System
env              # Application data directories
ls               # List Files
file download /path/to/file  # Download File
file upload local.txt /remote/path  # Uploading files

# SQLite
sqlite connect /path/to/db.sqlite
.tables          # List tables
select * from users;  # Query
```
### Android Specific
```bash
android root disable              # Around Root Test
android sslpinning disable        # Around SSL Pinning
android hooking list classes      # Enumeration Classes
android hooking list class_methods com.app.Main  # Enumeration method
android hooking watch class com.app.Main  # Hook All methods
android intent launch_activity com.app.MainActivity  # Start Activity
android heap search instances com.app.User  # Stack Search
android keystore list             # Keystore Entry
```
### iOS Exclusive
```bash
ios jailbreak disable             # - I'm gonna go around the escape.
ios sslpinning disable            # Around SSL Pinning
ios keychain dump                 # Export Keychain
ios nsuserdefaults get            # NSUserDefaults
ios nsurlcache dump               # HTTP Cache
ios cookies get                   # Read Cookies
ios pasteboard monitor            # Listen to clipboard
ios ui dump                       # UI Level structure
ios plist cat Info.plist          # Read plist
```
## Rootless/Jailbreak-Free Deployment

### Android — Frida Gadget Injection
```bash
# 1. Unpack APK
apktool d app.apk -o app_unpacked

# 2. Download frida-gadget And put in lib Contents
cp frida-gadget-17.x.x-android-arm64.so \
   app_unpacked/lib/arm64-v8a/libfrida-gadget.so

# 3. Yes. smali Injection System.loadLibrary("frida-gadget")
# Modify Master Activity It's... onCreate or attachBaseContext

# 4. Rebuild & Sign
apktool b app_unpacked -o app_patched.apk
uber-apk-signer -a app_patched.apk

# 5. Objection Automation
objection patchapk --source app.apk --skip-resources
```
### iOS — Frida Gadget Injection
```bash
# 1. Decrypt App Store IPA
python3 frida-ios-dump.py -u -p com.app.target

# 2. Injection FridaGadget.dylib
# Modify Mach-O Load Commands，Add @executable_path/FridaGadget.dylib

# 3. Organisation
codesign -f -s "Apple Development" Payload/App.app

# 4. Pass. Xcode sideload or AltStore Install
```
## Advanced SSL Pinning Bypass

### Multi-layer Bypass (Android)
```javascript
// 1. OkHttp CertificatePinner
var CertificatePinner = Java.use("okhttp3.CertificatePinner");
CertificatePinner.check.overload('java.lang.String', 'java.util.List').implementation = function() {};

// 2. TrustManager Custom
var TrustManagerImpl = Java.use("com.android.org.conscrypt.TrustManagerImpl");
TrustManagerImpl.verifyChain.implementation = function() { return []; };

// 3. WebView SSL Error
var SslErrorHandler = Java.use("android.webkit.SslErrorHandler");
SslErrorHandler.proceed.implementation = function() { return this.proceed(); };

// 4. Network Security Config
// Change required AndroidManifest.xml → android:networkSecurityConfig="@xml/network_security_config"
// xml Add trusted user certificates
```
### Multi-layer Bypass (iOS)
```javascript
// 1. NSURLSession
var SecTrustEvaluate = Module.findExportByName("Security", "SecTrustEvaluate");
Interceptor.replace(SecTrustEvaluate, new NativeCallback(function(trust, result) {
    Memory.writeU32(result, 1); // kSecTrustResultProceed = 1
    return 0; // errSecSuccess
}, 'int', ['pointer', 'pointer']));

// 2. Alamofire
// Hook ServerTrustManager.evaluate → Always return success
```

Source: Frida docs, Objection wiki, OWASP MSTG
