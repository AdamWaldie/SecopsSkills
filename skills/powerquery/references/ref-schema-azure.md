# Schema — Azure Platform (Entra ID / Event Hub)

Two ingest pipelines exist. Field access is fundamentally different between
them.

---

## Cribl Pipeline

Azure Event Hub fields are unpacked by Cribl to flat top-level fields.

### Source scoping

```
category = 'SignInLogs'
category = 'NonInteractiveUserSignInLogs'
category = 'AuditLogs'
```

### Key fields (Cribl — direct top-level)

| Field | Notes |
|-------|-------|
| `category` | Log type: `SignInLogs`, `NonInteractiveUserSignInLogs`, `AuditLogs`, etc. |
| `resultType` | Numeric: `resultType = 0` for success |
| `userPrincipalName` | UPN e.g. `user@domain.com` |
| `ipAddress` | Sign-in source IP |
| `riskLevelDuringSignIn` | Values: `none`, `low`, `medium`, `high` |
| `authenticationProtocol` | Sparse in longer windows — values include `ropc`, `saml20`, `none` |
| `appId` / `appDisplayName` | Application identifiers |
| `locationCountryOrRegion` | Country |
| `userAgent` | Browser/client user agent |
| `clientAuthMethod` | Use for device code: `clientAuthMethod = 'deviceCode'` |
| `deviceDetailIsManaged` | Boolean |
| `autonomousSystemNumber` | ASN for IP geolocation |
| `userId` | Entra object ID — join key between log types |
| `operationName` | For AuditLogs: `'Add member to role'`, etc. |
| `targetResources` | JSON blob containing target details |
| `initiatedBy` | JSON blob containing actor details |

### Sparse / inconsistent fields (Cribl)

These are inconsistently populated across time windows:
`authenticationProtocol`, `clientAppUsed`, `resourceDisplayName`,
`initiatedByUserUserPrincipalName`, `homeTenantId`, `homeTenantName`,
`flaggedForReview`.

---

## NativeS1 Pipeline

The Azure Event Hub payload arrives as a raw JSON blob in `message`. The S1
pipeline applies partial OCSF normalisation. Most Azure-specific fields are
accessible as `unmapped.*` fields.

### Source scoping

```
dataSource.name = 'Azure Platform'
metadata.log_name = 'SignInLogs'
```

**Always include both** `dataSource.name` and `metadata.log_name`.
`dataSource.name` alone scans all Azure Platform log types.

**Exception — MicrosoftGraphActivityLogs:** this log type does NOT populate
`metadata.log_name`. Scope with `unmapped.category` instead:

```
dataSource.name = 'Azure Platform'
unmapped.category = 'MicrosoftGraphActivityLogs'
```

This was validated against live data. Using `metadata.log_name = 'MicrosoftGraphActivityLogs'`
returns zero results.

### Field access priority (NativeS1)

1. `unmapped.properties.*` — prefer where confirmed present
2. `unmapped.*` top-level — for root Azure payload fields
3. OCSF fields (`actor.user.name`, `src_endpoint.ip`, etc.)
4. `message` + `extract_matches` — fallback only, most expensive

### Confirmed field mapping — SignInLogs

| Detection field | KQL (Sentinel) | Cribl | NativeS1 | Notes |
|----------------|---------------|-------|----------|-------|
| Log type | `SigninLogs` / `AADNonInteractiveUserSignInLogs` | `category = 'SignInLogs'` | `metadata.log_name = 'SignInLogs'` | KQL table name is `SigninLogs` (lowercase i) |
| Success | `ResultType == 0` | `resultType = 0` | `unmapped.resultType = '0'` | **String** in NativeS1 |
| UPN | `UserPrincipalName` | `userPrincipalName` | `unmapped.properties.userPrincipalName` | |
| Source IP | `IPAddress` | `ipAddress` | `unmapped.properties.ipAddress` | |
| Risk level | `RiskLevelDuringSignIn` | `riskLevelDuringSignIn` | `unmapped.properties.riskLevelDuringSignIn` | |
| Auth protocol | `AuthenticationProtocol` | `authenticationProtocol` | `unmapped.properties.authenticationProtocol` | |
| App ID | `AppId` | `appId` | `unmapped.properties.appId` | |
| App name | `AppDisplayName` | `appDisplayName` | **parse from message** | `extract_matches('"appDisplayName":"([^"]+)")` |
| Country | **`Location`** | `locationCountryOrRegion` | **parse from message** | See warning below |
| User agent | `UserAgent` | `userAgent` | `unmapped.properties.userAgent` | |
| Device managed | `DeviceDetail.isManaged` | `deviceDetailIsManaged` | **not available** | |
| Device compliant | `DeviceDetail.isCompliant` | `deviceDetailIsCompliant` | **not available** | |

**KQL country field — `Location` not `LocationDetails`:**

The `LocationDetails` column does **not resolve** in Sentinel KQL for
`SigninLogs` or `AADNonInteractiveUserSignInLogs`. Use the `Location`
column instead — it is a flat string containing the two-letter country
code (e.g. `"US"`, `"RU"`, `"GB"`). This was validated against a live
Sentinel workspace. Do **not** use `LocationDetails.countryOrRegion`,
`tostring(LocationDetails.countryOrRegion)`, or
`parse_json(LocationDetails).countryOrRegion` — all fail.

```kql
// WRONG — column does not exist
| extend Country = tostring(LocationDetails.countryOrRegion)

// CORRECT — flat string column
| where Location in ("RU", "KP", "IR")
| extend country = Location
```

### message field parsing (NativeS1)

The `message` field contains the full Azure Event Hub JSON payload. Use
`extract_matches` with JSON key anchors:

```
| let AppName = message.extract_matches('"appDisplayName":"([^"]+)"')
| let Country = message.extract_matches('"countryOrRegion":"([^"]+)"')
```

**Ordering discipline:**
1. Apply all `unmapped.*` field filters first
2. Place `let` + `extract_matches` after all field filters
3. Place `isempty()` checks after the `let` statements

### AuditLogs fields

- `operationName` values for role assignment: `'Add member to role'`,
  `'Add member to role requested (PIM activation)'`,
  `'Add member to role completed (PIM activation)'`,
  `'Add eligible member to role'`
- `targetResources` — JSON blob. Array functions blocked in alert rules.
  Use `parse` with JSON anchor: `| parse '"type":"User","userPrincipalName":"$UPN{regex=[^"]+}$"' from targetResources`
- `initiatedBy` — JSON blob. Use `json_object_value()`:
  `json_object_value(json_object_value(initiatedBy, "user"), "userPrincipalName")`

### riskLevelDuringSignIn values

`none`, `low`, `medium`, `high`. If all values are `'none'`, P2 is not
licensed.

---

## Log Types (categories)

| Category | Volume | Notes |
|----------|--------|-------|
| `MicrosoftGraphActivityLogs` | Highest | API activity — ⚠️ NativeS1: scope with `unmapped.category`, NOT `metadata.log_name` |
| `NonInteractiveUserSignInLogs` | High | Background token refreshes |
| `SignInLogs` | Medium | Interactive sign-ins |
| `ServicePrincipalSignInLogs` | Medium | App/service principal auth |
| `AuditLogs` | Lower | Directory changes, role assignments |
| `ProvisioningManagement` | Low | |
| `UserManagement` / `GroupManagement` | Low | |

---

## Time Fields

- `timeGenerated` / `time` — ISO 8601 strings from Azure payload. **Do not
  use for PowerQuery time arithmetic.**
- Use PowerQuery's native `timestamp` field for all time operations,
  `timebucket()`, `newest()`, `oldest()`.
