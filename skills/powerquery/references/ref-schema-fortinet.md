# Schema — Fortinet FortiGate Firewall

Data source scope: `dataSource.vendor = 'Fortinet'`

Primary detection log type: `metadata.log_name = 'forward'`

All fields are OCSF-mapped by the S1 pipeline. Many numeric fields are
stored as **strings** — always cast with `number()` before comparisons.

---

## Source Scoping

```
dataSource.vendor = 'Fortinet'
metadata.log_name = 'forward'
```

---

## Log Types (`metadata.log_name`)

| Value | Volume | Notes |
|-------|--------|-------|
| `forward` | 1.06B | Primary firewall traffic — use for network detections |
| `dns` | 303M | DNS UTM — limited fields (see below) |
| `app-ctrl` | 195M | Application control |
| `local` | 102M | Traffic to/from firewall itself — exclude from most detections |
| `ssl` | 23M | SSL inspection |
| `webfilter` | 8.4M | Web filtering |
| `vpn` | 2.6M | VPN sessions |
| `system` | 1.4M | System events |

---

## Key Fields — Confirmed

| Field | Type | Notes |
|-------|------|-------|
| `src_endpoint.ip` | String | Source IP — primary source identity |
| `dst_endpoint.ip` | String | Destination IP |
| `src_endpoint.port` | String | Source port — cast with `number()` |
| `dst_endpoint.port` | String | Destination port — cast with `number()` |
| `dst_endpoint.location.country` | String | Geo-enriched at ingest. `'Reserved'` = RFC1918 |
| `traffic.bytes_out` | String | Bytes outbound — cast with `number()` |
| `traffic.bytes_in` | String | Bytes inbound — cast with `number()` |
| `duration` | String | Session duration in **seconds** — cast with `number()` |
| `app_name` | String | NGFW application identification |
| `time` | Number | Unix timestamp in **milliseconds** (13 digits) |
| `device.hostname` | String | Reporting firewall hostname |
| `connection_info.protocol_num` | String | IP protocol: `6`=TCP, `17`=UDP, `47`=GRE |
| `actor.session.uid` | String | Fortinet session ID |

### unmapped.* fields

| Field | Notes |
|-------|-------|
| `unmapped.action` | Policy outcome — see action values below |
| `unmapped.srcintfrole` | Source interface role: `lan`, `wan`, `dmz`, `undefined` |
| `unmapped.dstintfrole` | Destination interface role |
| `unmapped.poluuid` | Policy UUID |
| `unmapped.policytype` | Policy type (e.g. `policy`) |
| `unmapped.appcat` | Application category |
| `unmapped.trandisp` | Translation disposition: `noop`, `snat`, `dnat` |
| `unmapped.level` | Fortinet native severity level |
| `unmapped.mastersrcmac` | Source MAC |
| `unmapped.masterdstmac` | Destination MAC |
| `unmapped.transport` | **NOT a protocol field** — ephemeral port on some events |

---

## Action Values (`unmapped.action`)

| Value | Meaning |
|-------|---------|
| `accept` | Allowed — session may still be open |
| `close` | Gracefully closed (FIN) |
| `client-rst` / `server-rst` | TCP reset |
| `deny` | Blocked by policy |
| `timeout` | Session expired |
| `ip-conn` | IP connection event |
| `dns` | DNS within traffic log |

**Completed data-transfer sessions:**
`unmapped.action in ('accept', 'close', 'client-rst', 'server-rst')`

**Include `deny` for scanning detections.**

**`time` field unreliable for time bucketing:** The `time` field (millisecond epoch) returns `0` or `null` on Fortinet events — confirmed on deny events and observed returning 0 on accepted sessions in multiple detections (deny spike, vertical scan, geo exfiltration). **Do not use `timebucket(time, ...)` in Fortinet detections** — it collapses all events into a single bucket. `timebucket(timestamp, '1h')` uses the S1 ingestion timestamp (nanoseconds) and works but renders as raw nanosecond epoch in the UI, which is unreadable. **Recommended approach:** drop time bucketing entirely and let the scheduled rule window control time scope. KQL `bin(TimeGenerated, ...)` works correctly and produces readable timestamps — this is a documented cross-implementation capability gap.

---

## Direction — Use Interface Roles

`connection_info.direction_id` is **always 0** and `direction` is **null**.
Use interface roles instead:

| Flow | srcintfrole | dstintfrole | Volume |
|------|-------------|-------------|--------|
| Outbound | `lan` | `wan` | 488M |
| Internal | `lan` | `lan` | 54M |
| Inbound | `wan` | `lan` | 43M |
| DMZ outbound | `dmz` | `wan` | 260K |

```
// Outbound traffic filter
unmapped.srcintfrole = 'lan' unmapped.dstintfrole = 'wan'
```

---

## Null / Broken Fields

| Field | Issue |
|-------|-------|
| `connection_info.direction_id` | Always `0` — useless |
| `actor.user.name` | Null on all forward log traffic |
| `actor.authorization[0].policy.name` | Array bracket syntax fails — use `unmapped.poluuid` |
| `src_endpoint.intermediate_ips` | Null on most events |
| `unmapped.url` | Near-null (cardinality 1) |

---

## DNS Log Limitations (`metadata.log_name = 'dns'`)

Critical fields are **all null** — not parsed to top-level:
`qname`, `qtype`, `xid`, `qtypeval`, `qclass`, `traffic.bytes_in`,
`traffic.bytes_out`, `duration`.

Only reliable DNS fields: `src_endpoint.ip`, `dst_endpoint.ip`,
`dst_endpoint.port`, `unmapped.eventtype` (`dns-query`/`dns-response`),
`unmapped.profile`.

DNS tunnelling / DGA detection is **not feasible** without `qname`.

---

## Destination Countries

High-volume legitimate (allowlist basis): `United States`,
`United Kingdom`, `Reserved`, `Ireland`, `Germany`, `France`,
`Netherlands`, `Sweden`, `Switzerland`, `Belgium`, `Luxembourg`,
`Australia`, `Japan`, `Singapore`, `Poland`, `Canada`, `India`.

Low-volume notable (flag on spike): `Russian Federation` (2K),
`China` (66K), `Iran` (10), `Afghanistan` (5).

---

## Fortinet-Specific Authoring Rules

1. **All numeric fields are strings** — cast with `number()` first.
2. **`not in` broken** — use `!(field contains ('v1', 'v2'))`.
3. **`in()` works for inclusion** — `unmapped.action in ('accept', 'close')`.
4. **Array bracket syntax `[0]` fails** — use `unmapped.*` alternatives.
5. **`timebucket()` needs explicit field** — `timebucket(time, '5m')`.
6. **Use descriptive aliases** on all `group` output fields.
