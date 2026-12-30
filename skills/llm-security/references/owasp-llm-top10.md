# OWASP LLM & Agentic AI Top 10 (2025-2026)

## OWASP Top 10 for LLM Applications v2.0 (2025)

| # | Risk | Core Issue | Testing Direction |
|---|------|---------|------------------|
| LLM01 | Prompt Injection | Manipulating model behavior via crafted input | Direct injection, indirect injection, encoding bypass |
| LLM02 | Sensitive Information Disclosure | PII/API Key/Training data leakage | Prompt extraction, output analysis |
| LLM03 | Supply Chain | Poisoning models/libraries/datasets | Model source verification, dependency scanning |
| LLM04 | Data & Model Poisoning | Backdoors in training/fine-tuning data | Data provenance, anomaly detection |
| LLM05 | Improper Output Handling | Output leading to XSS/SQLi/RCE | Downstream injection testing |
| LLM06 | Excessive Agency | Actual harm caused by excessive tool autonomy | Permission auditing, human-in-the-loop testing |
| LLM07 | System Prompt Leakage | Extracting hidden instructions/keys/business logic | Cascade extraction, canary token |
| LLM08 | Vector & Embedding Weaknesses | RAG pipeline attacks, embedding inversion | Retrieval poisoning, semantic similarity attacks |
| LLM09 | Misinformation | Hallucinations posing security risks in high-stakes scenarios | Fact verification, confidence calibration |
| LLM10 | Unbounded Consumption | DoS/Denial-of-Wallet | Token consumption testing, rate limiting |

## OWASP Top 10 for Agentic Applications (ASI 2026)

| # | Risk | Core Harm | Testing Direction |
|---|------|---------|------------------|
| ASI01 | Agent Goal Hijack | Malicious input/tool output hijacking the goal | Instruction override, goal tampering |
| ASI02 | Tool Misuse & Exploitation | Unexpected use of legitimate tools | Toolchain concatenation, parameter injection |
| ASI03 | Identity & Privilege Abuse | Agent acting beyond its privileges | Credential theft, delegation chain testing |
| ASI04 | Agentic Supply Chain | Real-time risks in MCP descriptors/third-party tools | Dynamic supply chain scanning |
| ASI05 | Unexpected Code Execution | Prompt → Tool → Script RCE chain | Multi-layer code execution testing |
| ASI06 | Memory & Context Poisoning | Long-term memory/embedding poisoning | Memory persistence attacks |
| ASI07 | Insecure Inter-Agent Communication | Tampering with agent-to-agent communication | Man-in-the-middle, replay attacks |
| ASI08 | Cascading Failures | Single point of failure triggering system-wide collapse | Failure propagation testing |
| ASI09 | Human-Agent Trust Exploitation | Manipulating human operators to approve dangerous actions | Authority bias/urgency testing |
| ASI10 | Rogue Agents | Agent self-replication/sustained malicious behavior | Persistent backdoor detection |

## Actual Data Distribution

Problems found in real assessments:
- LLM01 Prompt Injection: ~45%
- LLM06 Sensitive Info Disclosure: ~20%
- LLM08 Excessive Agency: ~15%
- Remaining 7 items: ~20%

## Key Defense Principles

1. Separate Planning from Execution — The model that interprets intent ≠ the model that executes actions
2. Bind Identity/Goal/Scope/Timing — Do not use broad environmental permissions
3. Log Everything — Treat tool calls/memory/communications as first-class security telemetry
4. Control Blast Radius — Prefer circuit breakers/rollbacks/emergency stops over convenience
5. Treat all natural language input (including retrieved content) as untrusted
6. Output is also untrusted — Sanitize before rendering/executing/querying
