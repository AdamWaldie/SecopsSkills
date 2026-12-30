# Schema — Microsoft 365 (SharePoint Online / OneDrive / Exchange)

Two ingest pipelines exist. Field access is fundamentally different between them.

---

## Cribl Pipeline

O365 audit log fields are unpacked by Cribl to flat top-level fields.

### Source scoping

```
dataSource.name = 'Microsoft O365 Graph Api'
Workload = 'SharePoint'
Workload = 'OneDrive'
Workload = 'Exchange'
```

Always include `dataSource.name` and filter by `Workload` to scope to a specific service.

### Key fields (Cribl — direct top-level)

| Field | Notes |
|-------|-------|
| `Workload` | Service: `SharePoint`, `OneDrive`, `Exchange`, `MicrosoftTeams`, etc. |
| `Operation` | Audit operation name — see operation reference below |
| `UserId` | UPN of the actor — exclude `app@sharepoint` to remove system events |
| `UserAgent` | HTTP client string — key signal for token replay / automation |
| `SourceFileName` | File name of the accessed item |
| `SourceFileExtension` | File extension without dot — e.g. `iso`, `docx` |
| `SiteUrl` | SharePoint site collection URL |
| `ObjectId` | Full URL or path of the accessed object |
| `ClientIP` | Source IP of the request |
| `RecordType` | Numeric record type — see Microsoft docs |
| `IsManagedDevice` | Boolean — whether the device is Intune/AAD joined |

---

## NativeS1 Pipeline

The O365 audit payload arrives with partial OCSF normalisation. Most O365-specific
fields are accessible as `unmapped.*`.

### Source scoping

```
dataSource.name = 'Microsoft O365'
unmapped.Operation = 'FileDownloaded'
```

**No `Workload` equivalent exists in NativeS1.** Use `unmapped.Operation` values to
scope to a specific service — SharePoint/OneDrive operations are distinct from
Exchange operations and do not overlap in practice.

### Confirmed NativeS1 field mapping

| Concept | Cribl field | NativeS1 field | Notes |
|---------|-------------|----------------|-------|
| Source scope | `dataSource.name = 'Microsoft O365 Graph Api'` | `dataSource.name = 'Microsoft O365'` | Different values |
| Operation | `Operation` | `unmapped.Operation` | |
| User ID / UPN | `UserId` | `unmapped.UserId` | |
| User agent | `UserAgent` | `unmapped.UserAgent` | |
| Site URL | `SiteUrl` | `unmapped.Site` | Different field name |
| Item URL | `ObjectId` | `unmapped.ItemUrl` | Different field name |
| Client IP | `ClientIP` | `unmapped.ClientIPAddress` | Also `unmapped.ClientIP` — prefer `ClientIPAddress` (higher cardinality) |
| Managed device | `IsManagedDevice` | `unmapped.IsManagedDevice` | |
| File extension | `SourceFileExtension` | **Not available** | Extract from `unmapped.ItemUrl` using `contains '.ext'` |
| Workload | `Workload` | **Not available** | Scope via `unmapped.Operation` instead |
| App access context | — | `unmapped.AppAccessContext.*` | Device ID, token ID, correlation ID — useful for token replay correlation |
| User object ID | — | `unmapped.AppAccessContext.UserObjectId` | Entra object ID — join key to SignInLogs |
| Device ID | — | `unmapped.AppAccessContext.DeviceId` | |
| Correlation ID | — | `unmapped.AppAccessContext.CorrelationId` | Ties activity to an authentication session |
| Token issued at | — | `unmapped.AppAccessContext.TokenIssuedAtTime` | Useful for token replay detection — compare to current time |

### OCSF-mapped fields (NativeS1)

| OCSF field | Value | Notes |
|------------|-------|-------|
| `actor.user.email_addr` | UPN | May duplicate `unmapped.UserId` — prefer `unmapped.UserId` for consistency |
| `actor.user.uid` | User object ID | |
| `activity_name` | Operation description | Human-readable — less reliable for filtering than `unmapped.Operation` |
| `src_endpoint.ip` | Source IP | May duplicate `unmapped.ClientIPAddress` |

---

## SharePoint / OneDrive Operations Reference

| Operation | Trigger | Attack relevance |
|-----------|---------|-----------------|
| `FileDownloaded` | Direct file download via browser or client | Primary bulk collection signal |
| `FileSyncDownloadedFull` | OneDrive sync client — full library sync | Initial sync by new/attacker client |
| `FileSyncDownloadedPartial` | OneDrive sync client — incremental sync | Ongoing attacker sync session |
| `FileAccessed` | File opened (may not download) | Lower fidelity — consider for access pattern detection |
| `FileAccessedExtended` | Extended access session | |
| `SearchQueryPerformed` | SharePoint search | Useful for reconnaissance detection |
| `FilePreviewed` | Preview without download | |
| `SiteCollectionCreated` | Site collection created | Lateral movement / staging |

---

## Caveats and Known Gaps

- **No `SourceFileExtension` in NativeS1** — use `unmapped.ItemUrl contains '.ext'` as a proxy. This matches substrings so `.iso` will match `.isolationist` — use `unmapped.ItemUrl matches ".*\\.iso(\\?.*)?$"` for precision if needed.
- **No `Workload` in NativeS1** — the absence of a workload discriminator means NativeS1 queries scoped to SharePoint/OneDrive operations must rely entirely on `unmapped.Operation` values to avoid mixing in Exchange events. SharePoint and OneDrive operations do not overlap with Exchange operation names.
- **`unmapped.IsManagedDevice`** — stored as a string (`'true'`/`'false'`) in NativeS1, not a boolean.
- **`unmapped.ClientIPAddress` vs `unmapped.ClientIP`** — both fields appear in the schema. `ClientIPAddress` has higher cardinality (1145 vs 557 in observed data) and is preferred.
- **`actor.user.email_addr`** — lower cardinality than `unmapped.UserId`. Use `unmapped.UserId` for filtering and grouping.
