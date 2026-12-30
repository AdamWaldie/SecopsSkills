# NSM Detection Engineering — Foundations

These axioms govern network detection decisions in this skill. They are the reasoning layer beneath every technique.

---

## The axioms

**Time is the primary weapon of the defender.**
The window between initial access and mission accomplishment — days to weeks for most intrusions, minutes to hours for the fastest breakout — is measurable through network telemetry. Session timestamps, connection durations, and flow records establish the timeline. Earlier-stage detections (C2 establishment, initial lateral movement) are always higher value than later-stage ones (exfiltration in progress). Detection engineering at the network layer exists to compress that window by surfacing adversary activity while the timeline is still short.

**Visibility is not detection.**
Having a sensor on a segment does not mean threats within that segment are detectable. A detection without a confirmed data dependency — the specific data type, from the specific sensor position, correctly parsed — is a hypothesis, not a detection. Always validate that required telemetry exists and is correctly parsed before writing logic against it. A SPAN port collecting traffic does not mean session data is being generated; session data being generated does not mean the fields your detection requires are populated.

**The absence of evidence is evidence.**
Missing flows, silent hosts, and suppressed log types are network detection signals. A host that was generating DNS queries and now generates none may indicate a resolver change, a sensor failure, or DNS-over-HTTPS bypassing monitoring. An expected NetFlow source that has stopped reporting may indicate a sensor failure or an adversary disabling telemetry. Reason about what is not present as well as what is.

---

## Operating assumptions

These assumptions apply to any environment unless explicitly contradicted by known environment facts.

The majority of outbound traffic is encrypted. Full content inspection is not available for most sessions. The effective detection ceiling for most traffic is the session and transaction layer.

The adversary is aware of monitoring. Sophisticated adversaries are actively avoiding signature-based detection, using legitimate tools and credentials, and operating at rates designed to fall below threshold-based alerting.

The network has changed since the last baseline was established. Baselines drift. Infrastructure changes. What was true six months ago about normal behaviour may not be true today.

East-west traffic is undermonitored. Most detection investment concentrates on perimeter traffic. Most lateral movement is internal. These two facts are in permanent tension.

Identity and network telemetry must be correlated. The dominant class of advanced attack uses legitimate credentials. Network anomalies combined with coincident identity events are significantly higher confidence than either signal alone.