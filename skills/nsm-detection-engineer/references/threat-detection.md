# NSM Detection Engineering — Threat Detection Patterns

Network-layer detection for the primary adversary actions: command-and-control, lateral movement, and exfiltration. These three are treated together because they are sequentially linked — lateral movement follows C2 establishment, exfiltration follows lateral movement — and detection of one should trigger investigation of the others.

---

## C2 and beaconing detection

### Beacon characteristics

- Periodicity — connections occurring at regular intervals, with or without jitter
- Small, consistent payload sizes — check-ins typically exchange minimal data
- Long connection duration or persistent sessions — some frameworks maintain long-lived connections rather than repeated short ones
- Small fixed set of destinations — beaconing to a fixed IP or rotating set of domains
- Off-hours persistence — beaconing continues when no user is active, distinguishing automated from human-initiated traffic

### Statistical periodicity analysis

Calculate inter-arrival time between sessions for a given source-destination pair. A coefficient of variation (standard deviation divided by mean) below approximately 0.3 across multiple sessions is a strong beacon indicator. This approach works regardless of the specific period and is more resilient than exact-period matching.

Modern C2 frameworks introduce jitter — randomisation of up to ±20-30% of the base interval — specifically to defeat exact-period detection. Detect the underlying period through statistical methods that tolerate jitter rather than matching precise intervals.

### Long connection and session analysis

Sessions with duration significantly exceeding the baseline for that protocol are anomalous. HTTP connections lasting hours are inconsistent with normal web browsing. SSH sessions outside business hours from unexpected source hosts warrant investigation regardless of destination.

### Destination novelty

New external destinations with no prior history in the observation baseline are disproportionately likely to be adversary infrastructure. First-seen IP or domain contact from a given host is a lightweight but high-value signal, particularly when combined with timing or session characteristics.

### DGA indicators

- High NXDOMAIN ratio from a single host
- Queries for high-entropy, algorithmically structured domain names
- Queries for domains with very recent registration dates
- Rapid succession of queries across multiple TLDs for similar-looking domain strings

### Cloud API C2

A significant and growing adversary technique routes C2 entirely through legitimate cloud service APIs — Microsoft Graph API (OneDrive, SharePoint, Teams), Google Drive, Slack webhooks, GitHub issues. All traffic routes to Microsoft, Google, or Slack-owned domains and IPs, making destination reputation and allowlisting ineffective as detection mechanisms.

Network-layer detection requires behavioural analysis of these connections: anomalous outbound API call volumes from hosts that do not normally interact with the service; API call timing with beacon-like periodicity; access to file paths or resources not previously accessed by the account; and volumes of file enumeration operations inconsistent with normal application use.

Correlate with identity telemetry: unexpected OAuth token grants; API access from non-standard locations; service accounts generating interactive-style access patterns. The cloud API connection itself is not suspicious — the behavioural pattern around it is.

### Failure modes

Tuning for exact intervals. Jitter defeats exact-period detection — use coefficient of variation, not period matching.

Ignoring encrypted C2. Session data (timing, size, frequency, duration) reveals beaconing without payload access. Encryption does not hide periodicity.

Missing low-frequency beaconing. A host checking in once every four hours will not surface in short observation windows. Detection logic must operate across multi-day windows.

Treating all traffic to known-good domains as clean. Domain fronting and cloud API C2 deliberately use legitimate infrastructure.

---

## Traffic graph reasoning and lateral movement

### Peer relationship baselining

Map the expected communication graph for each segment. A workstation should communicate with a predictable set of destinations: domain controllers, DNS, DHCP, known SaaS, and its default gateway. Communication with other workstations, with servers outside its role-based scope, or with infrastructure it has never previously contacted is anomalous regardless of protocol.

### New edge detection

A new source-destination pair with no prior history in the observation baseline is one of the most reliable signals for early-stage lateral movement. This is particularly valuable for east-west (internal-to-internal) traffic, where most detection tooling is underinvested. Perimeter sensors are blind to east-west communication; only segment-level sensors or east-west monitoring infrastructure will observe this.

### Fan-out analysis

A host contacting an unusually large number of distinct internal destinations in a short window is consistent with network scanning, credential spraying across internal services, or worm propagation. Establish a per-host baseline for daily distinct destination count and alert on statistically significant deviation.

### Port and service anomaly

Lateral movement frequently involves administrative services on unexpected source-destination pairs — SMB to non-domain-joined hosts, WMI, remote execution services to servers outside expected management scope. Detect internal hosts accepting connections on administrative ports from sources that do not normally initiate such connections.

### Unexpected initiator pattern

A host that is not normally a connection initiator that begins initiating connections to new internal targets is a high-value signal for post-compromise pivoting.

### Failure modes

Focusing exclusively on perimeter traffic. Most lateral movement is east-west and entirely invisible to perimeter sensors.

Not profiling legitimate administrative tooling — RMM platforms, vulnerability scanners, patch management systems generate high fan-out and new edges as part of normal operation. These must be baselined separately.

Treating all internal traffic as trusted.

### Adversarial counterpoint

Slow lateral movement — one hop at a time with extended dwell periods between pivots — deliberately avoids triggering fan-out and new-edge thresholds. Correlate new edges across extended time windows, not just per-hour or per-day windows.

---

## Exfiltration detection

### Volume-based detection

Establish a per-host outbound byte baseline by destination type — internal, known SaaS, unknown external. Alert on single-session or cumulative daily outbound transfer to unknown external destinations significantly above baseline. Alert on transfer to destinations with no prior relationship to the source host.

### Staging indicators

Most exfiltration is preceded by data staging. Detect: unusual internal file access volume from a single host; archive or compression activity correlated with subsequent network transfer; sequential large inbound followed by large outbound on the same host within a short window.

Detecting staging prevents exfiltration even when initial access was not caught earlier in the kill chain.

### Protocol-specific patterns

- HTTP/HTTPS POST: large body sizes; POST to destinations that previously served only GET requests from this host
- DNS: high query volume, long query labels, high-entropy subdomains
- FTP/SFTP: large outbound transfers to external IPs with no prior relationship
- Cloud storage: uploads to consumer cloud storage services not used for business purposes; upload volumes inconsistent with the account's normal usage pattern

### Transfer timing analysis

Exfiltration often occurs in discrete bursts — adversaries compress and stage in batches. Detect hosts with high outbound volume concentrated into short windows separated by long idle periods. This pattern is distinct from steady high-volume traffic and from normal incremental file sync behaviour.

### Multi-day cumulative tracking

Per-session thresholds are insufficient for low-and-slow exfiltration. An adversary extracting 500MB per day over 30 days transfers 15GB total with each day individually below a per-session alert threshold. Cumulative volume tracking across multi-day windows is structurally more resistant to calibration evasion.

### Failure modes

Monitoring only perimeter traffic. Internal staging (host-to-host transfers) precedes external exfiltration and requires separate detection logic on east-west traffic.

Assuming encryption hides exfiltration. TLS encrypts content, not volume, timing, or destination. All three remain detectable at the session layer.

Setting volume thresholds so high that low-and-slow exfiltration is invisible by design.

### Quality indicator

An exfiltration detection should specify whether it targets staging, transfer, or both, and should include both session-level (volume/timing) and transaction-level (protocol behaviour) logic where the data types are available.