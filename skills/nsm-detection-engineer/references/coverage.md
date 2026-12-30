# NSM Detection Engineering — Coverage and Blind Spot Management

The ability to identify where monitoring does not exist, where data is missing or incomplete, and where detections will silently fail — and to reason accurately about what cannot be detected given current visibility.

---

## Coverage dimensions to assess

Before writing or validating any detection, confirm the monitoring environment provides the required visibility across each of these dimensions.

**Network segment coverage.** Which segments have sensors? Perimeter (north-south), internal east-west, DMZ, wireless, out-of-band management networks, cloud VPC/VNet, Kubernetes pod networks.

**Data type coverage.** Is full content available? Session data? Transaction logs? Alert-only? See `data-types.md` for the implications of each.

**Protocol coverage.** Which protocols are parsed and logged? Which are flowing but treated as opaque? QUIC in particular may be collected but unparsed.

**Encryption coverage.** What percentage of monitored traffic is TLS? Is ECH affecting SNI availability on a material share of connections? Is DoH or DoT bypassing DNS monitoring?

**NAT and proxy impact.** Where does address translation break source IP attribution? Where does a forward proxy absorb individual host identity, making all outbound traffic appear to originate from the proxy IP?

---

## Structural blind spots in traditional network architectures

**East-west traffic.** Traffic between hosts on the same VLAN or subnet is invisible to perimeter sensors. Most lateral movement is east-west. Perimeter monitoring alone produces chronic blind spots for post-initial-access activity.

**NPAT/PAT attribution loss.** At sensor positions outside the NAT boundary, all outbound traffic from wireless and internal networks appears to originate from the NAT device's IP. Individual host attribution is lost. Sensors must be placed inside the NAT boundary to preserve source IP context.

**Wireless node-to-node.** Traffic between wireless nodes is encrypted at L2. Only traffic leaving the wireless segment for a wired segment is visible to wired sensors.

**Remote and mobile devices.** Devices operating outside the monitored network perimeter generate no sensor-visible traffic. Their activity is only observable when they connect through VPN or return to the monitored network.

**Proxy impact on detection.** When forward proxies handle outbound web traffic, the network-layer source IP for all HTTP/HTTPS connections is the proxy, not the originating host. Detection logic anchored to source IP attribution will misattribute activity. Anchor detections to proxy log fields — authenticated username, originating internal IP as logged by the proxy — rather than network-layer source IP.

---

## Protocol-level blind spots

### QUIC / HTTP3

QUIC runs over UDP port 443, embeds TLS natively, and accounts for roughly 20% of web request traffic. Many IDS, IPS, and network analysis tools do not parse QUIC, treating it as undifferentiated encrypted UDP. Signature-based and DPI-based detection logic is ineffective against QUIC flows in environments where QUIC is not parsed.

Options: deploy tooling with native QUIC inspection; restrict detection to statistical and volume-based analysis for QUIC flows; or enforce a firewall policy blocking QUIC (browsers automatically fall back to HTTP/2 over TCP/TLS, restoring inspection capability at the cost of QUIC performance benefits).

### Encrypted Client Hello (ECH)

ECH encrypts the SNI field in the TLS ClientHello message, removing the last hostname indicator available to passive monitors. Connections to ECH-enabled infrastructure present a shared relay domain as the outer SNI rather than the true destination. Detection logic relying on SNI hostname matching silently fails against these connections.

Handle by: combining session behaviour (volume, timing, destination ASN) with certificate metadata and IP-level analysis rather than relying on SNI; treating connections to known ECH relay domains with elevated attention; and accepting the visibility limitation explicitly rather than assuming it does not exist.

### DNS over HTTPS and DNS over TLS

DoH (DNS over HTTPS on port 443) and DoT (DNS over TLS on port 853) move DNS queries inside encrypted channels, bypassing passive DNS monitoring on port 53/UDP. An endpoint using DoH or DoT generates no observable DNS traffic on traditional DNS monitoring infrastructure.

Indicators of DoH/DoT usage: absence of expected DNS traffic on UDP/53 from a host that is generating HTTP/HTTPS traffic; connections to well-known DoH provider IP ranges; certificate metadata indicating DoH resolver services.

### OHTTP, MASQUE, and DoQ

Emerging protocols create additional blind spots. Oblivious HTTP (OHTTP) routes requests through relay and gateway infrastructure, separating client identity from request content — adopted by Apple, Google, and Mozilla for privacy-sensitive services. MASQUE proxying tunnels arbitrary TCP/UDP connections over QUIC, appearing as normal HTTPS traffic. DNS over QUIC (DoQ) combines DNS encryption with QUIC transport. These protocols are not yet widespread in enterprise environments but represent the direction of travel for privacy-preserving protocols that are structurally resistant to passive monitoring.

---

## Cloud-native visibility

Traditional tap/SPAN-based NSM does not translate to cloud environments. Hardware network access is not available. The available telemetry sources and their constraints:

**VPC flow logs** (AWS, Azure, GCP equivalents): 5-tuple session summaries at 1-minute or 10-minute aggregation intervals. No payload. No application-layer data. No hostname information. Useful for: traffic volume anomalies, unexpected peer relationships, denied connection patterns. Not useful for: protocol anomaly, content analysis, or sub-minute session analysis.

**Cloud provider audit logs** (CloudTrail, Azure Activity Log, GCP Audit Logs): API-level event records — who called what API, from where, when. Not network telemetry but essential for identity-correlated detection. See `identity-correlation.md`.

**Service mesh telemetry** (Istio, Linkerd, Envoy): L7 visibility for inter-service traffic in Kubernetes environments where a service mesh is deployed. Not universally present. Assess whether the target environment uses a service mesh before depending on this telemetry. Where present, it provides the primary east-west visibility inside Kubernetes clusters.

**eBPF-based monitoring** (Cilium Hubble, Falco, Tracee): kernel-level network observation that does not require hardware tap access. Can observe TCP/UDP connections, DNS queries, and in some configurations TLS metadata captured at the kernel layer before encryption is applied — partially addressing the ECH and TLS 1.3 visibility gaps for outbound connections from monitored hosts. Production-ready for Linux Kubernetes environments. Provides east-west visibility within pod networks that no other cloud-native telemetry source matches at comparable depth.

**Ephemeral workload baseline constraint.** Containers and serverless functions may execute for seconds or milliseconds. Per-instance history baselines are meaningless. Shift to: workload-type baselines (all instances of a given container image should exhibit similar network behaviour); image-level anomaly detection (an instance of a known image making connections inconsistent with that image's expected behaviour); and deployment-event correlation (unusual network activity immediately following a new deployment).

---

## Communicating blind spots

Any detection that cannot be validated due to a coverage gap should be explicitly flagged as unvalidated — not silently deployed as if it were functioning. Coverage gaps affecting multiple detections should be treated as platform gaps requiring remediation, not individual detection failures to be worked around.

---

## Failure modes

Writing detections that implicitly depend on visibility that does not exist in the target environment — producing rules that never fire without any indication of why.

Assuming alert silence means the environment is clean. Alert silence may indicate a coverage gap rather than an absence of threat.

Not reassessing coverage after infrastructure changes: new cloud services, new network segments, encryption policy changes, proxy deployments.

---

## Coverage validation

Distinguish between coverage claimed (a detection exists that targets a technique) and coverage confirmed (that detection has been validated against a real or simulated instance of the technique with the required sensor position and data type available). A detection that claims to cover lateral movement but has no east-west sensor providing session data is claimed coverage, not confirmed coverage. The gap between claimed and confirmed coverage is often the largest unmeasured risk.

Network detections are particularly susceptible to silent decay: sensor positions change when infrastructure is rebuilt; data schemas drift when ingestion pipelines are updated; protocol distributions shift as QUIC and ECH adoption increases. A detection that was confirmed six months ago may no longer fire because the data it depends on has changed underneath it. Track detection decay rate — the rate at which deployed network detections stop firing on real activity — as a leading indicator that the environment is changing faster than the detection estate is adapting.