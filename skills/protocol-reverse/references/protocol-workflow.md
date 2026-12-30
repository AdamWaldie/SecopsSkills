# Protocol Reverse Quick Reference

> Applicable: `protocol-reverse` skill · 2026-07-18

## Common Layout Patterns

| Pattern | Characteristics | Hint |
|---------|------------------|------|
| Fixed-length header + body | First 2/4 bytes indicate length | Check if it includes the header length |
| Magic number | Fixed values like `0xDEAD` | Facilitates stream resynchronization |
| TLV | Repeated type-length-value | The type enum serves as the message dictionary |
| Protobuf | Field numbers as varints | Use `protoc --decode_raw` |
| Encrypted frames | High entropy, no plaintext URL | First locate the nonce/IV neighborhood |

## Minimal Python Skeleton

```python
import struct
def parse_frame(buf: bytes):
    magic, length, msg_type = struct.unpack_from(">IHI", buf, 0)
    body = buf[10:10+length]
    return {"magic": magic, "type": msg_type, "body": body}
```

## Extract TCP Payload from PCAP

```bash
tshark -r cap.pcap -Y "tcp.port==4433" -T fields -e tcp.payload | head
```
