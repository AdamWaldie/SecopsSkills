# APK Security Testing Cheat Sheet

> Compiled based on OWASP MASTG (Mobile Application Security Testing Guide).
> Covers six dimensions: static analysis, dynamic analysis, network communication, data storage, authentication/authorization, and code protection.

---

## Static Analysis Checklist

### Manifest Audit

```text
□ android:debuggable="true" → Debuggable (should not appear in production)
□ android:allowBackup="true" → Data is backupable/extractable
□ Components with android:exported="true" → Exposed Activity/Service/Receiver/Provider
□ Custom permission protectionLevel → Is it "normal" (should be "signature")
□ scheme in intent-filter → Can custom deeplinks be hijacked?
□ android:usesCleartextTraffic="true" → Allows plaintext HTTP
□ minSdkVersion too low → May lack security features
```

### Code Audit Key Points

```text
□ Hardcoded keys/Tokens (search for "key", "secret", "password", "api_key")
□ Insecure random number generation (java.util.Random instead of SecureRandom)
□ Insecure encryption (ECB mode, DES, MD5 for passwords)
□ WebView configuration (setJavaScriptEnabled + addJavascriptInterface = RCE risk)
□ SQL injection (rawQuery with concatenated user input)
□ Path traversal (ContentProvider's openFile lacks path validation)
□ Log leakage (Log.d/Log.i outputting sensitive information)
□ Clipboard leakage (ClipboardManager storing sensitive data)
□ Implicit Intent leakage (sendBroadcast without specifying package name)
```

### Third-Party Library Audit

```text
□ Outdated OkHttp/Retrofit versions (known vulnerabilities)
□ Outdated WebView kernel
□ SDKs with known vulnerabilities (check CVE)
□ Ad SDK data collection scope
□ Push SDK configuration (does it leak tokens?)
```

---

## Dynamic Analysis Checklist

### Frida Hook Priority Targets

| Target | Hook Point | Purpose |
|--------|------------|---------|
| Login Authentication | `LoginActivity.login()` | Observe credential handling |
| Signature Generation | `*Sign*`, `*sign*`, `*encrypt*` | Reconstruct signature algorithm |
| SSL Pinning | `CertificatePinner.check` | Bypass packet capture |
| Root Detection | `*root*`, `*su*`, `*magisk*` | Bypass detection |
| Encryption Operations | `javax.crypto.Cipher` | Extract key/IV |
| Token Storage | `SharedPreferences.getString` | Observe token read/write |
| Network Requests | `OkHttpClient.newCall` | Observe request construction |

### Common One-Liner Frida Commands

```bash
# Trace all encryption operations
frida-trace -U -f com.target.app -j '*Cipher*!*'

# Trace all HTTP requests
frida-trace -U -f com.target.app -j '*OkHttp*!*'

# Trace SharedPreferences read/write
frida-trace -U -f com.target.app -j '*SharedPreferences*!*'

# Trace all native function calls
frida-trace -U -f com.target.app -i 'Java_*'
```

### Objection Quick Commands

```bash
# Connect
objection -g com.target.app explore

# Common commands
android hooking list activities
android hooking list services
android sslpinning disable
android root disable
android clipboard monitor
env                              # View app directory
sqlite connect <db_path>         # Connect to database
```

---

## Network Communication Security

### Packet Capture Configuration

```text
Method 1: System Proxy + Burp/mitmproxy
- Set WiFi proxy → Burp listen address
- Install CA certificate on device
- Android 7+ requires network_security_config or Frida bypass

Method 2: VPN Mode (Recommended)
- Use HttpCanary / Packet Capture
- No root required, no proxy configuration needed
- Cannot decrypt SSL Pinning traffic

Method 3: Frida + r2frida
- Intercept network calls directly within the process
- Not limited by proxy/VPN
```

### Check Items

```text
□ Is HTTPS used (all API calls)
□ Is there SSL Pinning (certificate binding)
□ Is certificate validation correct (does not accept self-signed)
□ Is Certificate Transparency (CT) check present
□ Are API keys transmitted in plaintext in requests
□ Does the token have an expiration mechanism
□ Is there request signing to prevent tampering
□ Is there replay attack protection (nonce/timestamp)
□ Is WebSocket encrypted
□ Is sensitive data in URL parameters (logged by default)
```

---

## Data Storage Security

### Location Checks

| Location | Risk | Check Command |
|----------|------|---------------|
| SharedPreferences | Plain text storage of tokens/passwords | `adb shell cat /data/data/pkg/shared_prefs/*.xml` |
| SQLite Database | Unencrypted sensitive data | `adb pull /data/data/pkg/databases/` |
| External Storage | Any app readable | `adb shell ls /sdcard/Android/data/pkg/` |
| Application Logs | Leakage of debug information | `adb logcat \| grep pkg` |
| Backup Files | allowBackup=true | `adb backup -f backup.ab pkg` |
| Keyboard Cache | Input history | Check if `inputType` is set to `textPassword` |
| Screenshot Protection | Sensitive pages can be screenshot | Check for `FLAG_SECURE` |

### Encryption Storage Scheme Comparison

| Scheme | Security Level | Description |
|--------|----------------|--------------|
| SharedPreferences Plain Text | ❌ | Directly readable after rooting |
| EncryptedSharedPreferences | ✓ | AndroidX Security Library |
| SQLCipher | ✓ | Encrypted SQLite |
| Android Keystore | ✓✓ | Hardware-level key protection |
| Custom AES Encryption | ⚠️ | Depends on key management |

---

## Authentication and Authorization

### Common Vulnerabilities

| Vulnerability | Test Method |
|---------------|-------------|
| Weak password policy | Try common passwords like 123456, password |
| No lockout mechanism | Brute force login interface |
| Token does not expire | Replay old token after logout |
| Unauthorized access | Modify user_id in request |
| SMS code brute-force | 4/6 digit codes with no rate limiting |
| OAuth misconfiguration | redirect_uri can be tampered |
| Biometric bypass | Hook BiometricPrompt |
| Device binding bypass | Modify device_id |

### Test Payloads

```bash
# Unauthorized access test
curl -H "Authorization: Bearer USER_A_TOKEN" \
     "https://api.target.com/users/USER_B_ID/profile"

# Token replay
# 1. Log in normally to get token
# 2. Log out
# 3. Request with old token → should return 401

# SMS code brute-force
for code in $(seq 0000 9999); do
    curl -X POST "https://api.target.com/verify" \
         -d "phone=13800138000&code=$code"
done
```

---

## Code Protection Assessment

| Protection Measure | Detection Method | Bypass Difficulty |
|--------------------|------------------|-------------------|
| ProGuard obfuscation | Check class names in jadx output (e.g., a/b/c) | Low (just renaming) |
| String encryption | Search for decryption functions, Hook to get plaintext | Medium |
| Anti-debugging | Try attaching debugger | Medium (Frida can bypass) |
| Root detection | Run on rooted device | Medium (generic script bypass) |
| Emulator detection | Run on emulator | Low-Medium |
| Integrity check | Install modified APK | Medium (patch integrity function) |
| Armoring/Shell | Check entry class and .so files | Medium-High (requires shell removal) |
| Native protection | Core logic in .so | High (requires IDA analysis) |
| VMP Virtualization | Code executed virtually | Very High |

---

## Quick Test Workflow (30 Minutes)

```text
1. [5min] Unpack + Manifest Audit
   apktool d app.apk
   Check debuggable/allowBackup/exported/cleartext

2. [10min] Quick Code Audit
   jadx -d out app.apk
   Search for: password, key, secret, token, http://

3. [5min] Network Testing
   Configure proxy → Operate APP → Check for plaintext/weak encryption

4. [5min] Storage Check
   adb shell → Check shared_prefs and databases

5. [5min] Dynamic Verification
   Frida hook critical functions → Confirm findings
```
