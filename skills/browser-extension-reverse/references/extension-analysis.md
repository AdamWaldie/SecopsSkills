# Key Points for Extension Analysis

| Field | Risk Signal |
|------|----------|
| `host_permissions` `<all_urls>` | Can read/write arbitrary sites |
| `webRequestBlocking` | Man-in-the-middle style rewriting |
| `nativeMessaging` | Browser to native communication |
| `externally_connectable` | Web-driven extension |

MV3: Focus on `service_worker` lifecycle and `declarativeNetRequest`.
