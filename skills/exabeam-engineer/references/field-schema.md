# Exabeam Field Schema Reference

Standard Exabeam normalised field set and activity type catalogue. Cross-reference
against `/detect-schema` output to establish which fields are populated in a given
deployment. Do not assume field presence — confirm via session schema first.

---

## Core Normalised Fields

These fields are common across activity types in both New-Scale and legacy deployments.

| Field              | Type    | Description                                       |
|--------------------|---------|---------------------------------------------------|
| `src_host`         | string  | Source hostname                                   |
| `src_ip`           | string  | Source IP address                                 |
| `src_user`         | string  | Source username (normalised, may strip domain)    |
| `src_user_domain`  | string  | Source user domain                                |
| `dest_host`        | string  | Destination hostname                              |
| `dest_ip`          | string  | Destination IP address                            |
| `dest_user`        | string  | Destination username                              |
| `dest_port`        | integer | Destination port                                  |
| `src_port`         | integer | Source port                                       |
| `activity_type`    | string  | Normalised event category (see catalogue below)   |
| `event_type`       | string  | Raw/parsed event type from parser                 |
| `log_type`         | string  | Log source type identifier                        |
| `vendor`           | string  | Log source vendor (Microsoft, Palo Alto, etc.)    |
| `product`          | string  | Log source product name                           |
| `event_id`         | string  | Raw event ID (Windows EID, syslog code, etc.)     |
| `session_id`       | string  | Session or logon ID for correlation               |
| `@timestamp`       | datetime| Normalised event timestamp (ISO 8601)             |
| `raw_log`          | string  | Original unparsed log line                        |
| `parser`           | string  | Exabeam parser that processed the event           |
| `risk_score`       | integer | Exabeam-assigned risk score for the event         |
| `reason`           | string  | Human-readable reason from Exabeam model          |

---

## Process Execution Fields

| Field                  | Type    | Description                                   |
|------------------------|---------|-----------------------------------------------|
| `process_name`         | string  | Executable name (e.g. powershell.exe)         |
| `process_path`         | string  | Full path to executable                       |
| `process_args`         | string  | Command line arguments                        |
| `process_id`           | string  | Process ID (PID)                              |
| `parent_process_name`  | string  | Parent executable name                        |
| `parent_process_path`  | string  | Parent executable full path                   |
| `parent_process_id`    | string  | Parent PID                                    |
| `src_process`          | string  | Source/parent process (legacy field alias)    |
| `dest_process`         | string  | Child/spawned process (legacy field alias)    |
| `hash_md5`             | string  | MD5 hash of executable                        |
| `hash_sha256`          | string  | SHA-256 hash of executable                    |
| `integrity_level`      | string  | Process integrity level                       |

Field note: New-Scale uses `process_name` / `parent_process_name`. Legacy Data Lake
parsers often use `dest_process` / `src_process`. Confirm via `/detect-schema`.

---

## Authentication Fields

| Field                  | Type    | Description                                   |
|------------------------|---------|-----------------------------------------------|
| `logon_type`           | string  | Logon type (interactive, network, service)    |
| `auth_protocol`        | string  | Authentication protocol (Kerberos, NTLM, etc.)|
| `auth_method`          | string  | Authentication method detail                  |
| `failure_reason`       | string  | Failure code or description                   |
| `result`               | string  | success / failure                             |
| `is_privileged_user`   | boolean | Whether the account has elevated privilege    |
| `src_country`          | string  | GeoIP country of source IP                    |
| `is_new_device`        | boolean | First-seen device flag from Exabeam model     |
| `is_new_country`       | boolean | First-seen country flag from Exabeam model    |

---

## Network Fields

| Field                  | Type    | Description                                   |
|------------------------|---------|-----------------------------------------------|
| `protocol`             | string  | Network protocol (TCP, UDP, HTTP, DNS, etc.)  |
| `bytes_in`             | integer | Inbound bytes                                 |
| `bytes_out`            | integer | Outbound bytes                                |
| `bytes_total`          | integer | Total bytes transferred                       |
| `packets_in`           | integer | Inbound packet count                          |
| `packets_out`          | integer | Outbound packet count                         |
| `duration`             | integer | Connection duration in seconds                |
| `url`                  | string  | Full URL (web proxy / HTTP events)            |
| `domain`               | string  | Queried or destination domain                 |
| `query_type`           | string  | DNS query type (A, MX, TXT, etc.)             |
| `response_code`        | string  | HTTP or DNS response code                     |
| `user_agent`           | string  | HTTP user agent string                        |
| `action`               | string  | Firewall action (allow, deny, drop)           |

---

## File and Registry Fields

| Field                  | Type    | Description                                   |
|------------------------|---------|-----------------------------------------------|
| `file_name`            | string  | File name                                     |
| `file_path`            | string  | Full file path                                |
| `file_ext`             | string  | File extension                                |
| `file_size`            | integer | File size in bytes                            |
| `file_action`          | string  | create / modify / delete / rename             |
| `registry_key`         | string  | Registry key path                             |
| `registry_value`       | string  | Registry value name                           |
| `registry_data`        | string  | Registry value data                           |

---

## Activity Type Catalogue

Exabeam normalises events into activity types. These are the primary filter field for
scoping queries. Coverage varies by deployment — confirm via `/detect-schema`.

### Endpoint

| Activity Type          | Description                                      | Typical Source          |
|------------------------|--------------------------------------------------|-------------------------|
| `process-creation`     | Process spawned                                  | Sysmon EID 1, EID 4688  |
| `process-termination`  | Process exited                                   | Sysmon EID 5            |
| `file-creation`        | File written to disk                             | Sysmon EID 11           |
| `file-deletion`        | File removed                                     | Sysmon EID 23           |
| `file-modification`    | File content changed                             | Sysmon EID 2            |
| `registry-key-create`  | Registry key created                             | Sysmon EID 12           |
| `registry-value-set`   | Registry value written                           | Sysmon EID 13           |
| `registry-key-delete`  | Registry key deleted                             | Sysmon EID 12/14        |
| `driver-load`          | Kernel driver loaded                             | Sysmon EID 6            |
| `image-load`           | DLL/module loaded into process                   | Sysmon EID 7            |
| `process-injection`    | Process memory access event                      | Sysmon EID 8/10         |
| `wmi-activity`         | WMI event filter / consumer                      | WMI Activity log        |
| `scheduled-task`       | Scheduled task created or modified               | EID 4698/4702           |
| `service-install`      | Service installed                                | EID 4697/7045           |
| `powershell-execution` | PowerShell script block logged                   | EID 4104                |

### Authentication and Identity

| Activity Type             | Description                                   | Typical Source             |
|---------------------------|-----------------------------------------------|----------------------------|
| `authentication`          | Login / logon event                           | EID 4624, VPN, cloud IdP   |
| `authentication-failed`   | Failed login attempt                          | EID 4625, 4771             |
| `kerberos-ticket`         | Kerberos TGT or TGS request                   | EID 4768/4769              |
| `privilege-escalation`    | Sensitive privilege assigned                  | EID 4672                   |
| `account-creation`        | New user account created                      | EID 4720                   |
| `account-modified`        | User account changed                          | EID 4738                   |
| `account-deleted`         | User account deleted                          | EID 4726                   |
| `group-modified`          | Group membership changed                      | EID 4728/4732/4756         |
| `password-change`         | Password reset or change                      | EID 4723/4724              |
| `mfa-event`               | MFA challenge or response                     | Azure AD, Okta, Duo        |

### Network

| Activity Type             | Description                                   | Typical Source             |
|---------------------------|-----------------------------------------------|----------------------------|
| `network-connection`      | TCP/UDP connection established                | Firewall, flow, Sysmon EID 3 |
| `network-denied`          | Connection blocked                            | Firewall deny log          |
| `dns-query`               | DNS lookup                                    | DNS server / Sysmon EID 22 |
| `web-activity`            | HTTP/S proxy event                            | Proxy / web gateway        |
| `email-sent`              | Outbound email                                | Exchange, O365             |
| `email-received`          | Inbound email                                 | Exchange, O365             |
| `vpn-login`               | VPN authentication / connect                  | VPN gateway                |
| `vpn-logout`              | VPN disconnect                                | VPN gateway                |

### Cloud and SaaS

| Activity Type             | Description                                   | Typical Source             |
|---------------------------|-----------------------------------------------|----------------------------|
| `cloud-activity`          | Generic cloud API / console event             | AWS CloudTrail, Azure Activity |
| `cloud-storage-access`    | Cloud storage object accessed                 | S3, Azure Blob, GCS        |
| `saas-activity`           | SaaS platform event                           | O365, Salesforce, etc.     |
| `o365-activity`           | Microsoft 365 audit event                     | O365 Management API        |

---

## Field Availability Notes

- Fields marked as "legacy alias" (`src_process`, `dest_process`) may not be present in
  New-Scale deployments. Always prefer `process_name` / `parent_process_name` in New-Scale.
- Exabeam parser quality varies significantly by log source. Custom parsers may rename
  or omit normalised fields. Session schema from `/detect-schema` is the ground truth.
- Risk score and model-derived fields (`is_new_device`, `is_new_country`) are only
  available in deployments with Exabeam User Behaviour Analytics (UBA) enabled.
- The `reason` field is populated by Exabeam's ML models and is not available on raw
  log events — only on model-generated events.
