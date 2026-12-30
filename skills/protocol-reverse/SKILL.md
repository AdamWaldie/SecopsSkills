---
author: Adam Waldie
name: protocol-reverse
description: Use for authorized reverse engineering of custom binary protocols, Protobuf/gRPC, WebSocket frames, and PCAP-driven protocol recovery.
---
# Protocol Reverse Engineering

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `../field-journal/precedent-reverse.md` — Verify authorization and standard operational boundaries.
2. `NOW`: Confirm if the task is **protocol/traffic/serialization format** reverse engineering (not pure Web parameter signing → route to `js-reverse/`).
3. `NOW`: If there is target network interaction → run `../scripts/case-init.ps1` to complete scope; do not act on targets if `auth` has not been granted.
4. `NEXT`: Read `../tool-index.md`; tools may need bootstrapping (e.g., tshark/wireshark might require manual installation).
5. `ACT`: Enter Workflow Phase 1, producing a draft frame layout or message dictionary.

## Applicable Scenarios

- Custom TCP/UDP binary protocols
- Protobuf / gRPC / FlatBuffers / MessagePack
- WebSocket / MQTT / Private RPC
- PCAP / PCAPNG field reconstruction and state machine analysis
- Client-server validation, sequence numbers, encrypted frame headers

## Do Not Use This Skill

| Scenario | Route To |
|----------|----------|
| Only HTTP parameter signing / JS encryption | `js-reverse/` |
| Only TLS certificate issues | `pentest-tools/` or browser proxy |
| Deep firmware protocol stack analysis + emulation | `firmware-pentest/` then return to this skill |

## Workflow

### Phase 1 — Collection and Triage

```text
□ Obtain samples: PCAP / Proxy export / Client logs / Binary
□ Mark direction: C→S / S→C; check for handshakes, heartbeats, reconnections
□ Fixed header? Magic number? Length field? TLV? Fixed length?
□ Is it compressed (zlib/gzip/lz4) or encrypted (AES/ChaCha within frame)?
□ tshark -r cap.pcap -T fields -e frame.number -e ip.src -e tcp.payload
```

### Phase 2 — Frame Layout Reconstruction

```text
□ Align multiple similar messages to find invariant bytes / auto-incrementing sequence numbers
□ Length field: Big-endian/Little-endian? Includes header or not?
□ Checksums: CRC16/32, checksum, HMAC location
□ Draw state machine: Connect → Auth → Ready → Request/Response → Close
□ Tools: Wireshark custom dissector draft / ImHex / 010 Editor template / Kaitai Struct
```

### Phase 3 — Serialization and Encryption

```text
□ Protobuf: Recover .proto files (blackboxprotobuf / pbtk / protoc --decode_raw)
□ gRPC: HTTP/2 headers + protobuf body
□ Encryption: Identify key derivation (client so/dll/JS) → combine with ida-reverse / js-reverse / apk-reverse
□ Replay: Only within authorized scope; start with benign fields before sensitive operations
```

### Phase 4 — Deliverables

```text
MUST produce:
- Message type table (name / opcode / fields)
- At least one reproducible decoding command or script
- Evidence: Raw hex excerpts + decoded results (sanitized)
```

## Toolchain

| Tool | Required | Purpose | Bootstrapping |
|------|----------|---------|---------------|
| tshark / Wireshark | Highly Recommended | PCAP parsing | Manual / winget |
| Python3 | Yes | Decoding scripts | System |
| blackboxprotobuf | Optional | Unknown protobuf | pip |
| ImHex / 010 | Optional | Structure templates | Manual |
| IDA / r2 / Ghidra | As needed | Client serialization functions | See corresponding skill |

## References

- `references/protocol-workflow.md` — Frame layout and Protobuf quick reference
- Related: `../ida-reverse/`, `../js-reverse/`, `../firmware-pentest/`, `../pentest-tools/`

## Routing Context

**Upstream**: `MASTER-ROUTING` R21 · `routing.md`  
**Downstream**: Requires client algorithm → `ida-reverse`/`js-reverse`; requires replay exploitation → `pentest-tools`/`api-security`  
**Peer**: `malware-analysis` (C2 protocols), `digital-forensics` (traffic forensics)

## Task Completion Self-Check

- [ ] Did you reconstruct the message layout or state machine (not just hex dumps)?
- [ ] Is there a reproducible decoding command?
- [ ] Was scope and sanitization adhered to?
- [ ] Was field-journal / report Checklist updated?
