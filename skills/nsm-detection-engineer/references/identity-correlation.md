# NSM Detection Engineering — Identity-Correlated Network Detection

Correlating network anomalies with identity events — authentication, authorisation, credential use, token issuance — to detect attacks that are invisible to either layer alone.

---

## Credential-based lateral movement at the network layer

Valid credentials generating unusual network patterns are the primary detection surface for this class of attack.

**Role deviation.** An account accessing systems or services inconsistent with its function: an HR account making SMB connections to engineering servers; a service account generating interactive-style browsing; a developer workstation initiating WMI connections to production databases.

**Temporal anomaly.** Valid accounts accessing resources at times inconsistent with their normal activity pattern. Authentication outside business hours from an account with no prior off-hours activity. Access acceleration — an account that normally generates 50 internal connections per day suddenly generating 500.

**Sequential access patterns.** Valid credentials accessing a large number of distinct internal resources in a short window in a sequence consistent with automated traversal rather than human use. The pattern of access matters as much as the volume.

**Geographic and temporal impossibility.** The same account generating network connections from locations that are geographically or temporally impossible to reconcile — simultaneous sessions from distant locations, or authentication in one location followed immediately by network access from another with insufficient travel time between them.

---

## Token and API anomalies

**New token grants.** OAuth tokens, API keys, or cloud IAM credentials appearing for the first time and immediately generating unusual API call volumes or accessing resources not previously accessed by the account.

**Session token misuse.** Long-lived session tokens generating access patterns that change character over time — increasing in volume, shifting to new resource types, or beginning to access administrative endpoints — without a corresponding user-initiated change in activity.

**Service account drift.** Service accounts generating interactive-style network access patterns inconsistent with their automated function. A service account designed to pull database records generating broad internal network connections is anomalous regardless of credential validity.

---

## Cloud API abuse detection

When adversaries use legitimate cloud APIs as C2 or staging channels (see also `threat-detection.md`), identity telemetry is often the only layer that can distinguish legitimate from malicious use.

Detection at the network layer focuses on: access patterns to cloud API endpoints with beacon-like periodicity; volumes of file enumeration operations (LIST, GET calls to file storage APIs) inconsistent with normal application use; access to file paths or document libraries not previously touched by the account; and API call sequences that follow a staged pattern (enumerate → read → write → delete) consistent with data staging and exfiltration.

Correlate with identity events: unexpected OAuth token grants to cloud storage scopes; API access from host IP addresses that do not normally interact with the cloud service; token usage from multiple concurrent locations.

---

## Correlation patterns

Patterns to look for across both network and identity layers simultaneously:

- Large outbound transfer + concurrent failed MFA events from the same account
- New external destination contact + concurrent new OAuth token grant to a cloud storage service
- Elevated internal fan-out from a host + concurrent unusual authentication from the same host
- API call volume spike + concurrent credential for the relevant service used from a new device or location

The time window for correlation matters. Some identity events precede the network anomaly (credential theft then delayed use); others are concurrent (token grant then immediate exfiltration). Both patterns should be represented in correlation logic.

---

## Failure modes

Not baselining which accounts access which network resources — without this baseline, credential misuse is invisible at the network layer because every connection uses valid credentials.

---

## Quality indicator

An identity-correlated network detection should specify: the identity event types it correlates with; the time window used for correlation; and which half of the signal (network anomaly or identity event) is the primary trigger and which is the enriching context.