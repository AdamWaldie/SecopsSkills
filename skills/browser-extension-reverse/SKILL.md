---
author: Adam Waldie
name: browser-extension-reverse
description: Use for authorized reverse engineering of browser extensions (Chrome/Firefox) including manifest analysis, background workers, and extension-based credential or traffic logic recovery.
---
# Browser Extension Reverse Engineering

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `../field-journal/precedent-reverse.md`
2. `NOW`: Confirm the target is a **browser extension** (crx/xpi/extracted directory), not standard webpage JS (standard → `js-reverse/`)
3. `NEXT`: Extract the extension; read manifest
4. `ACT`: Permissions side → Background script → Network/storage hooks

## Applicable Scenarios

- Chrome/Edge MV2/MV3 extension analysis
- Firefox extensions
- Malicious extension IOC, supply chain poisoning investigation
- Extension implementation signature/encryption/proxy logic reconstruction

## Workflow

### 1. Package Body

```text
□ Extract crx / Retrieve extension directory from profile
□ manifest.json: permissions, host_permissions, background, content_scripts
□ Evaluate excessive permissions (<all_urls>, webRequest, debugger)
```

### 2. Logic

```text
□ service_worker / background entry point
□ content_script injection points and world (isolated)
□ chrome.storage / IndexedDB keys
□ Same as `js-reverse`: Observe network and message passing (runtime.sendMessage)
```

### 3. Dynamic

```text
□ Load extracted directory in Developer Mode
□ Check errors in chrome://extensions
□ Attach service worker to DevTools
□ Use Frida/Browser CDP (jshookmcp) if necessary
```

## Toolchain

| Tool | Purpose |
|------|---------|
| Extract/jq | manifest |
| Chrome DevTools | worker debugging |
| js-reverse toolchain | Deep JS analysis |
| YARA | Malicious extension rules |

## References

- `references/extension-analysis.md`
- Field-journal extension recovery entries
- `../js-reverse/` `../malware-analysis/`

## Routing Context

**Upstream**: MASTER R30  
**Downstream**: Complex obfuscated JS → `js-reverse`; Poisoning investigation → supply-chain / malware

## Task Completion Self-Check

- [ ] Are permissions and entry scripts listed?
- [ ] Is key data flow reconstructed?
- [ ] Checklist completed?
