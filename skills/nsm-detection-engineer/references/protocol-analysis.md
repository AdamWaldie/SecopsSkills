# NSM Detection Engineering — Protocol Anomaly Detection and Fingerprinting

The ability to identify when a protocol is being used in ways that deviate from its specification, implementation norms, or observed baseline — indicating misuse, tunnelling, or evasion.

---

## Protocol conformance analysis

Every major protocol has a defined specification and observed implementation norms. Deviations from both are detectable.

**What to look for:**
- Unusual field values — abnormal DNS query types, HTTP methods inconsistent with application function
- Unexpected payload sizes for the protocol — DNS responses far exceeding typical answer sizes
- Malformed or non-standard header construction
- Protocol fields used for data encoding — DNS TXT records carrying encoded payloads, HTTP headers used for out-of-band signalling, ICMP payloads with content inconsistent with standard ping

**Protocol-over-protocol tunnelling indicators:**
- DNS: unusually long query labels, high-entropy subdomains, high query volume per domain, elevated NXDOMAIN ratios, regular inter-query timing suggesting automation
- ICMP: payload size and content inconsistent with standard ping behaviour
- HTTP/HTTPS: long-lived connections with periodic small transfers inconsistent with web browsing; POST to destinations that previously served only GET requests
- DoH/DoT: DNS queries travelling over HTTPS (port 443) or TLS (port 853) rather than UDP/TCP 53 — these bypass passive DNS monitoring entirely

---

## Application fingerprinting

Network applications leave characteristic signatures that can be used to identify them and detect impersonation.

**TLS fingerprinting.** JA4+ is the current standard. JA3 has been superseded for modern clients — Chrome extension-order randomisation in TLS 1.3 produces unstable JA3 hashes, effectively breaking JA3 for modern browser fingerprinting. JA4+ sorts extensions before hashing, is more stable across protocol variations, and is supported across major NDR and analysis platforms. Both JA4 (client) and JA4S (server) fingerprints should be collected where available.

Use fingerprints to: establish a baseline of expected TLS client profiles per application per host; detect hosts using TLS parameters inconsistent with the application they claim to be; and identify C2 frameworks with characteristic TLS profiles even when SNI indicates a legitimate destination.

**HTTP fingerprinting.** User-Agent strings alone are trivially spoofed. Combine with: header ordering; presence and values of Accept-Language, Accept-Encoding, and Connection headers; and timing between requests. A non-human access pattern with a human-looking User-Agent string is detectable through these combined signals.

**SSH fingerprinting.** Key exchange algorithm ordering and version strings are stable per client implementation. Deviation from expected profiles for a given source host warrants investigation.

**DNS fingerprinting.** Query ID patterns, recursion flag usage, and EDNS options vary by resolver implementation. Unusual DNS behaviour from a known host may indicate resolver change or DNS-based C2.

---

## The encrypted traffic constraint

### TLS 1.3 and what it removed

TLS 1.3 removed several fields that were previously available to passive monitors: the server certificate is now encrypted in transit; many cipher suite negotiation fields used for fingerprinting are no longer visible. Detection logic that relied on inspecting these fields silently fails against TLS 1.3 connections without error.

### Encrypted Client Hello

Encrypted Client Hello (ECH) encrypts the SNI field — previously the last reliable hostname indicator available to passive TLS monitors. ECH is deployed in production by major CDNs and is enabled by default in current versions of Chrome and Firefox. Connections to ECH-enabled infrastructure present an outer SNI of a shared relay domain rather than the true destination.

Detection logic relying on SNI matching will silently fail against ECH-enabled connections. Apply elevated scrutiny to connections where SNI resolves to a known ECH relay domain, combining with IP/ASN analysis, session volume and timing, and certificate metadata rather than relying on hostname.

### QUIC and HTTP/3

QUIC runs over UDP port 443, embeds TLS natively, and is partially or fully opaque to most DPI-based detection tooling. It accounts for roughly 20% of web request traffic across the global internet, with higher concentrations in traffic to Google, Cloudflare, and Meta properties. Many existing IDS, IPS, and Zeek configurations treat QUIC as undifferentiated encrypted UDP.

Assess the share of monitored traffic that is QUIC before relying on protocol-based detection for web traffic. Options when QUIC inspection is unavailable: apply statistical and volume-based detection only to QUIC flows; enforce a network policy blocking QUIC (browsers automatically fall back to HTTP/2 over TCP/TLS, preserving monitoring capability); or deploy tooling with native QUIC parsing.

---

## Failure modes

Relying solely on port numbers to identify protocols. Adversaries routinely use non-standard ports and tunnel protocols inside each other.

Treating JA4 matches to known-bad hashes as high-confidence without behavioural corroboration — fingerprints can be deliberately crafted to match or avoid specific hashes.

Not accounting for protocol evolution — detection logic calibrated to TLS 1.2 behaviour may be incorrect or silent against TLS 1.3 or QUIC.

Assuming SNI availability in all monitored traffic — ECH makes this assumption incorrect for an increasing share of connections.

---

## Quality indicator

A protocol anomaly detection should specify which field or fields are evaluated, the expected value distribution for that field in the monitored environment, and how the deviation threshold was determined from observed baseline data rather than assumed from specification.