# Frida Bypass Kit — Universal Android Security Bypass Framework

> Source: [FridaBypassKit](https://github.com/okankurtuluss/FridaBypassKit) (2025)  
> Use Cases: Bypass root detection, SSL pinning, emulator detection, and anti-debugging during dynamic APK analysis.

## Overview

FridaBypassKit is a comprehensive Frida script integrating four bypass capabilities, requiring no app-specific customization for immediate use.

## Four Core Bypass Capabilities

### 1. Root Detection Bypass

- Hook `File.exists()` to hide the `su` binary
- Intercept root check calls within `Runtime.exec()`
- Hide root-related packages (e.g., Magisk, SuperSU) from PackageManager
- Modify system properties to make the device appear unrooted

### 2. SSL Pinning Bypass

- Hook `TrustManagerImpl.verifyChain()`
- Hook `TrustManagerImpl.checkTrustedRecursive()`
- Bypass certificate chain validation
- Return an empty certificate chain to avoid verification
- Compatible with OkHttp, Retrofit, and custom implementations

### 3. Emulator Detection Bypass

- Forge `TelephonyManager` return values
- Return fake phone numbers and carrier names
- Modify Build properties

### 4. Anti-Debugging Bypass

- Hook `Debug.isDebuggerConnected()`
- Prevent debugger detection
- Bypass anti-debugging checks

## Usage Instructions

```bash
# Prerequisites
pip install frida-tools
adb push frida-server /data/local/tmp/
adb shell chmod 755 /data/local/tmp/frida-server
adb shell su -c /data/local/tmp/frida-server &

# Inject target app
frida -U -f com.example.app -l FridaBypassKit.js
```

## Other Recommended Frida Bypass Scripts

| Project | Feature | Link |
|---------|---------|------|
| httptoolkit/frida-interception-and-unpinning | Direct MITM of all HTTPS traffic | [GitHub](https://github.com/httptoolkit/frida-interception-and-unpinning) |
| 0xCD4/SSL-bypass | General-purpose non-customized SSL bypass | [GitHub](https://github.com/0xCD4/SSL-bypass) |
| incogbyte/ssl-bypass gist | Bypass common SSL pinning methods | [Gist](https://gist.github.com/incogbyte/1e0e2f38b5602e72b1380f21ba04b15e) |
| Zero3141/Frida-OkHttp-Bypass | Specifically targets OkHttp CertificatePinner | [GitHub](https://github.com/Zero3141/Frida-OkHttp-Bypass) |

## Integration with This Package

Use this package in the `apk-reverse` workflow under the following conditions:

1. App detects root and refuses to run → Enable Root Detection Bypass
2. HTTPS requests appear as ciphertext during packet capture → Enable SSL Pinning Bypass
3. App detects emulator and refuses to run → Enable Emulator Detection Bypass
4. App crashes after attaching Frida → Enable Debug Detection Bypass

Recommended approach: Run the full FridaBypassKit first, then make targeted adjustments as needed.
