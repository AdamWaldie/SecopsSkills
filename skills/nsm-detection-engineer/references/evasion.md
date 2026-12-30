# NSM Detection Engineering — Evasion-Aware Rule Construction

The ability to write network detections that remain valid when an adversary is actively attempting to defeat them.

---

## Living-off-the-land (LotL) detection

LotL is the dominant technique in advanced adversary operations. Adversaries avoid introducing custom executables or novel tooling, instead using: native system utilities; legitimate remote management tools; standard cloud service APIs; and built-in scripting environments.

At the network layer, LotL produces traffic that is individually indistinguishable from legitimate activity. Signature-based detection and tool identification are ineffective. Effective LotL detection at the network layer requires:

**Role deviation.** A host using protocols or contacting services inconsistent with its function. A developer workstation making WMI connections to production servers has no business justification. An HR system making LDAP enumeration queries to engineering OUs is anomalous regardless of whether the credentials are valid.

**Access pattern anomaly.** Valid credentials accessing resources at unusual times, in unusual sequences, or at unusual rates. Sequential access to a large number of distinct internal targets within a short window is consistent with automated traversal regardless of the tool used.

**Volume anomaly.** Legitimate tools generating volumes of activity inconsistent with their normal use. A remote management agent generating 10x its typical connection count is anomalous even if each individual connection looks legitimate.

**Destination novelty.** First-seen internal or external destinations from a given host, even when using legitimate protocols and valid credentials.

LotL detection cannot rely on blocking or flagging specific tools. It must reason about what the activity achieves and whether that outcome is consistent with the host's role, the account's function, and the timing of the activity.

---

## Fragility taxonomy

Avoid these patterns. Each is a known failure mode.

| Pattern | Why it fails | Preferred alternative |
|---|---|---|
| Single IOC match | Trivially evaded by rotating infrastructure | Behavioural profile of the underlying TTPs |
| Port-based protocol identification | Adversaries use non-standard ports | Protocol inspection or fingerprinting |
| User-Agent string matching alone | Trivially spoofed | Header ordering combined with field combination analysis |
| Volume threshold only | Low-and-slow bypasses it | Cumulative volume combined with destination novelty |
| Single data type dependency | Data type may be absent or incomplete | Logic that degrades gracefully with partial data |
| Exact interval beaconing match | Jitter evades exact matching | Statistical periodicity with jitter tolerance |
| SNI-based destination matching | ECH encrypts SNI on ECH-enabled connections | Combine with IP/ASN, behavioural analysis, certificate metadata |
| Destination reputation only | Cloud API C2 and domain fronting use legitimate infrastructure | Session behaviour analysis alongside reputation |

---

## Failure modes

Not testing network detections against adversary simulation (PCAP replay, red team traffic, C2 framework lab traffic) before deployment. A detection that has never been validated against realistic network artefacts is an untested hypothesis.