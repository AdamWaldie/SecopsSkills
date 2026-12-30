# NSM Detection Engineering — Data Types and Telemetry Triage

The ability to understand the relative fidelity, cost, and investigative value of each NSM data type, and to select the correct type for a given detection hypothesis or investigative question.

---

## The data types

| Type | What it contains | Best used for |
|---|---|---|
| Statistical | Counts, rates, volume distributions | Anomaly baselining, DDoS, long-run trend detection |
| Metadata | Enrichment — WHOIS, ASN, GeoIP, certificate info, reputation | Attribution context, threat intelligence correlation |
| Alert | Signature matches, threshold crossings | High-confidence known-bad confirmation |
| Session | Who spoke to whom, when, how long, how much | C2 beaconing, lateral movement mapping, scope assessment |
| Transaction | Request/reply detail per protocol — HTTP, DNS, FTP, SSH | Protocol anomaly, user-agent analysis, query pattern analysis |
| Extracted Content | Files, binaries, reconstructed streams | Malware identification, data staging, exfiltration confirmation |
| Full Content | Complete wire capture | Ground truth for unencrypted traffic; TLS handshake metadata for encrypted |

---

## The encryption constraint

In environments where the majority of traffic is TLS-encrypted, full content capture loses most of its investigative value for payload inspection. The effective detection ceiling for most traffic is the session and transaction layer. Extracted content and full content remain valuable for unencrypted protocols and for extracting TLS handshake metadata — but treat payload content as opaque unless the environment has confirmed TLS inspection infrastructure.

This is not a failure of the framework — it is the operational reality. Session and transaction data provide sufficient signal for the majority of detection and investigation tasks. The shift is from "confirm via payload" to "confirm via behavioural pattern."

---

## How to select the right data type

Match the data type to the objective before writing any logic.

**For writing a detection:** identify the minimum data type that reliably surfaces the behaviour. Prefer session or transaction data over full content — they survive encrypted environments and are cheaper to retain.

**For threat hunting:** begin at session or transaction data. These provide enough context to form and test hypotheses without the cost of full content retrieval.

**For alert triage:** pivot upward through the hierarchy. Alert → transaction → session → DNS → full content (where available). Use the minimum level needed to confirm or refute the alert before escalating to higher-fidelity data.

**For investigation scope assessment:** session data is the primary tool. It establishes who spoke to whom, and when, across the full scope of a suspected compromise without requiring full content retention.

**For long-term retention design:** session and transaction data provide the best fidelity-to-storage-cost ratio. Full content is ground truth but expensive; prioritise session and transaction data for extended retention windows.

---

## Failure modes

Writing detections against full content when only session data is available in the target environment — the detection will never fire.

Treating alert data as conclusive without pivoting to session or transaction context — alerts tell you a signature matched, not what actually happened.

Dismissing statistical data as too noisy — this discards the most sensitive anomaly signal for slow, volume-based threats.

Conflating metadata enrichment with detection logic — reputation scores and ASN lookups are context, not detections.

---

## Quality indicator

A well-structured detection names the data type it depends on and states explicitly what happens to the detection if that data type is unavailable or incomplete. A detection that silently produces no output when its data source disappears is not a detection — it is a gap masquerading as coverage.