# Scenario library (seed themes)

The default MSSP-client pilot in `references/default-model.md` (identity-led
cloud compromise) is one proven skeleton, not the only one. The themes below
are seed patterns, generalised from the range of scenarios national exercise
programmes (NCSC Exercise in a Box, CISA CTEP) publish, kept here so scenario
design does not default to ransomware every time. Treat each as a starting
point to tailor against the client's actual architecture, sector and threat
context (Stage 5, `references/scenario-and-state.md`), never as a script to
hand over unmodified.

| Seed theme | Core test | Good fit when |
|---|---|---|
| Phishing-led ransomware | User susceptibility, malware defence, backup/recovery trust, ransom decision-making | Client has not exercised the ransom-payment decision or backup validity assumptions |
| Third-party / vendor supply-chain compromise | Vendor risk visibility, contractual containment authority, notification obligations to downstream customers | Client has significant third-party dependencies or is itself a supplier needing to test the "we are the vector" angle |
| Software supply-chain compromise (build/update pipeline) | Detection of unauthorised changes in trusted software, patch/rollback decision-making, blast-radius assessment | Client has CI/CD or software distribution exposure |
| Insider threat resulting in data breach | Access-review discipline, HR/security/legal coordination, evidentiary handling for internal action | Objective concerns internal control rather than external attacker capability |
| Threatened leak of sensitive data (extortion without encryption) | Legal/privacy assessment under uncertainty, executive risk-tolerance, communications under attacker-set deadlines | Testing decision-making without a "clean" technical containment action available |
| Heightened cyber threat (elevated sector alert, no confirmed compromise) | Proactive posture escalation, threshold-setting for action versus watching | Testing whether the organisation can act on ambiguous, pre-incident intelligence |
| Managing a vulnerability disclosure | Patch/vulnerability management process, risk-based prioritisation, external researcher engagement | Client has internet-facing assets and an immature vulnerability handling process |
| Mobile device theft or loss | Endpoint/data protection at the edge, remote wipe authority, BYOD policy in practice | Testing device-level control rather than network-level response |
| BYOD-enabled compromise | Boundary between personal and corporate control, monitoring/containment authority on unmanaged devices | Client has a live or proposed BYOD programme |
| Identity-led cloud compromise (the default pilot) | End-to-end MSSP-client coordination through detection, containment, recovery | Default for mature joint MSSP-client split-cell exercises; see `references/default-model.md` |

## Using this library

Pick a theme from the objectives backward, not the other way round. If the
Stage 2 objectives concern legal and privacy engagement under statutory
deadlines, "threatened leak of sensitive data" tests that far better than a
generic ransomware default, because it removes the easy technical
containment action and forces the decision the objective actually cares
about.

Combine themes where realistic — a phishing-led initial compromise that
turns into a software supply-chain persistence mechanism is a legitimate
composite scenario, provided it stays within the Stage 3 scope and the
Adversary State capability model rather than sprawling into "test
everything."
