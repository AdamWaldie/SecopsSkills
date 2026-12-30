---
author: Adam Waldie
name: api-security
description: Use for authorized security assessment of REST, GraphQL, WebSocket, or SOAP APIs, including discovery, authentication, authorization, rate-limit, and CI/CD testing.
---
# API Security Testing

## ACTION REQUIRED (Execute Immediately After Reading)

1. `NOW`: Read `../field-journal/precedent-pentest.md` — Confirm that this skill's operations are authorized and routine.
2. `NOW`: Verify whether the current task falls within the scope of this skill.
3. `NEXT`: Read `../tool-index.md` to validate tool availability and actual paths.
4. `NEXT`: If a tool is missing, invoke bootstrap; do not guess paths.
5. `ACT`: Enter the first step of the "Workflow" and execute it; do not remain in confirmation status.

> Covers REST / GraphQL / WebSocket / SOAP protocols entirely
> 10-phase methodology from discovery to CI/CD integration

## Applicable Scenarios

- REST API security testing (OpenAPI/Swagger driven or blind)
- GraphQL security audit (introspection, batch queries, alias overloading)
- WebSocket security testing
- JWT / OAuth 2.0 authentication testing
- BOLA/IDOR/BFLA authorization vulnerability detection
- API rate limit bypass and DoS testing

## 10-Phase Testing Process

### Phase 1: API Discovery and Reconnaissance
```text
I'm not sure.：
□ Vespasian: Headless Browser Climbing → Auto Generate OpenAPI 3.0 / GraphQL SDL Normative
□ Entropy --discover: From robots.txt + JS File Ripping Peer
□ Kiterunner / ffuf: Blast Undocumented Endpoint Path
□ Check common paths: /swagger.json, /openapi.json, /graphql, /api-docs

GraphQL Internal Province (tier three)）：
  1. Standard Inline Query
  2. Streamline query (twirling) WAF Full Ban）
  3. Just check. __schema { types { name } }（Minimal detection）
```
### Phase 2: Authentication Testing
```text
JWT Analysis（jwt_tool / Burp）：
□ alg:none Attack!: Modify Head to "alg":"none"，& Clear Signature
□ Key Mix: RS256 Public Key → HS256 Symmetric Key
□ Weak HMAC Key blast.: jwt_tool -C -d wordlist.txt
□ Expiry/The declaration is tampered with.: Modify exp/iat/sub/role Statement
□ kid Injection: ../../etc/passwd → HMAC Signing around

OAuth 2.0：
□ redirect_uri Control → The authorized code leaks.
□ CSRF via state Missing arguments
□ Token Yes. Referer Head leak.
□ PKCE Missing detection

GraphQL Authentication：
□ mutation Pass. GET Request to circumvent authentication（CSRF）
□ Batch query authentication bypassed
```
### Phase 3: Authorization Testing (BOLA/IDOR/BFLA)
```text
BOLA（Object Level Authorizations Skipping）：
□ Walking through numbers ID: /user/1 → /user/2 → /user/3
□ Through UUID
□ Walk Through Usernames/Mailbox
□ Burp Autorize: Double Session Contrast

BFLA（Functional Level Authorizations around）：
□ Normal User Executive API
□ HTTP Method Switch: GET → PUT → PATCH → DELETE
□ API Version downgrade: /v2/admin → /v1/admin
□ Batch operation injection: {"users": [1,2,3]} → {"users": [1,2,3,admin_id]}

Tools: Burp Autorize, AuthMatrix, Entropy (malicious_insider persona)
```
### Phase 4: GraphQL Specialization
```text
The leak in the interior. → Information Exposure Detection
It's not a name. → 100+ Alias DoS
Batch Query → 10+ Query simultaneously DoS
Field Repeat → __typename × 500
Command overload → Recursive @skip/@include
Loop Query → Depth Embedded Inward Return
Field recommendations → Error message leak
GraphiQL/Playground Exposure → IDE Open risk
GET Mutation → CSRF Risk
Tracking/Debug Mode → Metadata leak

Tools: FireTail, Escape DAST, api.sh (Phases 1-3)
```
### Phase 5: REST Input Validation
```text
□ HTTP Method Switch: GET→POST→PUT→DELETE→OPTIONS→PATCH
□ Content-Type Change: JSON→XML→multipart
□ NoSQL Injection: {"username": {"$gt": ""}}
□ SSRF via URL Parameters: webhook URL/Head URL/Import URL
□ XXE in XML Peer
□ Parameter pollution: /api?role=user&role=admin
□ Batch Values: Add to Requester is_admin: true
```
### Phase 6: Business Logic and Differential Testing
```text
□ Entropy compare: diff v1 vs v2 API → State code change/Fields Delete/Delay in returning
□ Multi-role workflow testing: admin/user/readonly Permission Matrix
□ coupons/Score/Price control.
□ Competition conditions: & Request Test TOCTOU
```
### Phase 7: WebSocket Testing
```text
□ End found
□ Injection of information (injection) payload、Prototype pollution）
□ Big news.
□ Typeal confusion
□ Cross site WebSocket Hijacking（CSWH）
```
### Phase 8: Rate Limiting and DoS Protection
```text
□ Speed-bound round. via Head: X-Forwarded-For, X-Real-IP
□ Path variant: /api/ → /api → /Api/ → /API/
□ Slowloris Low bandwidth is depleted.
□ GraphQL Batch Depth Entries DoS
□ IP Rotation Test（ProxyCat Agent pool）
```
### Phase 9: Data Exposure
```text
□ Response to Overexposure: Comparison API Back vs UI Presentation
□ Page Break Count: ?page=1&limit=10000
□ Error message leak: Stack Follow/Internal Path/SQL Error
□ GraphQL Embedded access to over-authorization data
□ OpenAPI Normal Exposure Sensitive Endpoints
```
### Phase 10: CI/CD Integration
```text
□ Entropy --ci --watch: spec Autorun when Change
□ Escape DAST: Auto-block construction by severity threshold
□ Finds long-lasting into a regression test.
□ StackHawk（Developer Priority、ZAP kernel）
```
## Toolchain

| Tool | Purpose | Source |
|------|---------|--------|
| Vespasian | Traffic → OpenAPI/GraphQL specs | GitHub: praetorian-inc/vespasian |
| Entropy | LLM-generated attack scenarios, 5 personas | GitHub: arjinexe/entropy-chaos |
| Escape DAST | Business logic security testing | escape.tech |
| api.sh | 8-stage full-stack attack pipeline | GitHub: Sharon-Needles/api |
| FireTail | GraphQL 12-specific testing | firetail.ai |
| jwt_tool | Comprehensive JWT testing | GitHub: ticarpi/jwt_tool |
| Burp Autorize | Dual-session authorization comparison | Burp BApp Store |

## References

- `references/rest-graphql-testing.md` — Deep REST + GraphQL testing
- `references/jwt-oauth-testing.md` — JWT + OAuth security testing

## Task Completion Self-Check (MUST pass before claiming completion)

- [ ] Did I execute every step in the workflow (rather than just reading it)?
- [ ] Did I use real tool paths based on `tool-index`?
- [ ] Did I produce reproducible evidence (commands/scripts/screenshots/reports)?
- [ ] Did I complete and write back the Checklist items required by RULES?
