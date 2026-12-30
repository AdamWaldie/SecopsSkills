# NSM Detection Engineering — Baselining and False Positive Management

Two tightly coupled skills: characterising normal behaviour so deviations are detectable, and suppressing predictable legitimate events that share characteristics with malicious activity.

---

## Baselining and normalcy profiling

The ability to characterise what legitimate, expected network behaviour looks like for a given host, segment, protocol, or time window.

### What to baseline

**Host-level:**
- Expected destination IP space — internal, known SaaS, CDN ranges, patch infrastructure
- Expected protocols and ports in use
- Expected byte volume per session and per day
- Expected connection frequency per destination
- Expected DNS query rate and query type distribution

**Segment-level:**
- Expected traffic directionality — DMZ servers receive inbound; internal clients initiate outbound
- Expected peer relationships — which hosts communicate with which
- Expected protocol distribution by percentage of sessions

**Time-stratified profiling.** Network behaviour has a circadian rhythm. A single average baseline computed across all hours is dangerously misleading. Build separate profiles for: business hours vs. off-hours; weekday vs. weekend; and where relevant, month-end vs. standard periods. A workstation initiating outbound connections at 03:00 is anomalous regardless of the destination — time stratification surfaces this; global averages hide it.

### How to establish baselines

Minimum observation window: two weeks. Four to six weeks is preferable to capture business cycles.

Flag and exclude known anomalies from the baseline calculation window — patch windows, backup jobs, large planned transfers. Including these events in the baseline normalises them and hides future recurrence.

Re-baseline after significant infrastructure changes: new applications, cloud migrations, network redesigns, significant user population changes.

### Baseline dimensions

Volume alone is insufficient. An adversary performing low-and-slow exfiltration at 1–5MB per day is specifically designed to fall below volume-based thresholds. Baseline independently across: volume; frequency; timing; destination novelty; and peer relationships. A host within all volume thresholds but contacting a destination it has never previously spoken to is still anomalous.

### Failure modes

**Static baselines** — built once, never updated. The network changes while the baseline does not, producing chronic false positives or growing blind spots.

**Global averages** — averaging across all hosts or all hours collapses the signal. A server that routinely transfers 10GB per day makes a workstation doing the same for the first time invisible.

**Single-metric baselines** — volume alone misses frequency, timing, and novelty anomalies.

**Seasonality blindness** — failing to recognise that certain traffic patterns (end-of-quarter exports, annual audit activity) repeat predictably and are legitimate.

---

## Temporal false positive management

The ability to suppress predictable, legitimate events sharing characteristics with malicious activity — without creating blind spots.

### Categories of temporal false positive

**Scheduled infrastructure activity:** backup jobs, patch downloads, AV signature updates, software deployment agents, log forwarding. These generate high-volume, periodic, outbound connections that superficially resemble C2 beaconing or exfiltration.

**Business process traffic:** end-of-day batch exports, ERP synchronisation, payroll processing, cloud backup bursts. These generate large, periodic outbound transfer volumes.

**Protocol housekeeping:** NTP, DNS TTL refresh, OCSP/CRL checks, LDAP heartbeats, keepalives. These generate regular, low-volume, external connections at predictable intervals.

**Seasonal and event-driven spikes:** month-end reporting, software release deployments, on-call rotations causing unusual-hours access.

### Suppression techniques — in order of preference

**Contextual exclusion** — exclude based on source host role (server vs. workstation), known destination (CDN ranges, patch infrastructure, known SaaS endpoints), or known service account. Scoped to the specific context, not to broad classes.

**Time-window scoping** — restrict detection logic to windows where the behaviour is anomalous. A large outbound transfer at 03:00 from a workstation is suspicious; the same transfer at 14:00 from a backup server is not. Do not suppress entire time windows — suppress specific, well-characterised events within time windows.

**Cardinality thresholding** — require a minimum number of distinct destinations or sessions before firing. This eliminates single-destination scheduled tasks while preserving multi-destination anomaly detection.

**Rate limiting with grace windows** — allow the first N occurrences within a predictable cycle before alerting.

### What not to suppress on

Do not suppress by IP allowlist unless that range is stable, documented, and subject to active review. IP allowlists silently break when infrastructure changes.

Do not suppress by hostname — hostnames resolve to different IPs and can be spoofed.

### Adversarial counterpoint

Living-off-the-land and scheduled-task mimicry specifically exploit suppression logic. An adversary aware that backup agent communications are suppressed at 02:15 will schedule exfiltration for 02:15 with similar volumes and destinations. Suppression must target specific, well-characterised events — not entire time windows or broad destination categories.

