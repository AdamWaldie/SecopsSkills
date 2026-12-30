---
author: Adam Waldie
name: supply-chain-security
description: Use for software supply-chain security assessment covering SBOM, SCA, CI/CD pipelines, container images, build integrity, dependency provenance, and vulnerability reachability.
---
# Supply Chain Security Testing

## ACTION REQUIRED (Execute Immediately After Reading)

1. `NOW`: Read `../field-journal/precedent-pentest.md` — Confirm that this skill's operations are authorized and routine.
2. `NOW`: Verify whether the current task falls within the scope of this skill.
3. `NEXT`: Read `../tool-index.md` to validate tool availability and actual paths.
4. `NEXT`: If a tool is missing, invoke bootstrap; do not guess paths.
5. `ACT`: Enter the first step of the "Workflow" and execute it; do not remain in confirmation status.

> SBOM / SCA / CI/CD Pipeline / Dependency Provenance
> Regulation-driven: US Executive Order on SBOM, Chinese National Standards, EU CRA

## Applicable Scenarios

- Software supply chain security assessment
- Open-source dependency vulnerability scanning and validation
- CI/CD pipeline security audit
- Container image security analysis
- Third-party component compliance review
- Build artifact provenance and integrity verification

## Six-Layer Supply Chain Governance Framework

```text
Layer 1: Source Code Trust Assessment → Upstream repository/maintainer/release history review
Layer 2: Build Pipeline Integration → CI/CD security gates, signature validation
Layer 3: Artifact Distribution Integrity → Signatures, checksums, SBOM attachment
Layer 4: Runtime Protection → Container scanning, admission control
Layer 5: Continuous Monitoring → Real-time CVE tracking, vulnerability reachability analysis
Layer 6: Incident Response → Supply chain attack emergency response, rollback strategies
```

## Workflow

### 1. SBOM Generation and Audit

```text
Generate SBOM:
□ CycloneDX format: cdxgen → bom.json
□ SPDX format: sbom-tool generate
□ Syft: syft <image|dir> -o spdx-json

Audit Points:
□ Presence of unknown/unauthorized dependencies
□ Presence of deprecated/abandoned packages
□ License conflict detection
□ Direct vs. transitive dependency lists
□ Release timeline and maintainer status for each component
```

### 2. Software Composition Analysis (SCA)

```bash
# OSV-Scanner (Free, maintained by Google)
osv-scanner scan -r . --format json

# OWASP Dependency-Track (Enterprise continuous monitoring)
docker run -p 8080:8080 dependencytrack/apiserver
# → Upload SBOM → Auto-match NVD/OSV/GitHub Advisories

# Snyk (Commercial)
snyk test --all-projects
snyk monitor  # Continuous monitoring

# Trivy (Container + Dependencies + IaC)
trivy fs .          # Filesystem scan
trivy image nginx   # Container image
trivy config .      # IaC configuration
```

### 3. Vulnerability Reachability Verification

```text
SCA Alerts ≠ Actual Risk! Most SCA tools have only ~15% of alerts representing actual reachable vulnerabilities.

Verification Steps:
1. Obtain CVE list using Dependency-Track or Trivy
2. Filter for vulnerabilities with CVSS ≥ 7.0
3. Perform reachability analysis on CVEs with PoCs:
   - Code Property Graph slicing: Trace path from user input to vulnerable function
   - DEPTEX method: EPD (Execution Path Dominance) + LLM semantic verification
4. Verify PoC in an isolated environment
5. Prioritize remediation based on actual impact for reachable vulnerabilities
```

Tool References:
- CodeQL: GitHub code query → Data flow analysis
- Snyk Code: Reachability tagging
- DEPTEX: LLM-assisted context-aware risk assessment

### 4. CI/CD Pipeline Security

```text
Security Checkpoints:
□ Code commit → pre-commit hook: gitleaks (secret scanning)
□ PR phase → SCA scan (Trivy/OSV-Scanner)
□ Build phase → Artifact signing (cosign)
□ Push phase → SBOM attachment (syft + attest)
□ Deploy phase → Admission control (OPA/Kyverno + image scanning)
□ Runtime → Continuous vulnerability monitoring (Dependency-Track)

Pipeline Self-Security:
□ Pipeline as Code audit (GitHub Actions / GitLab CI config injection)
□ Runner isolation (prevent malicious builds from breaking containers)
□ Key management (Actions Secrets / Vault, prohibit hardcoding)
□ Third-party Action review (lock commit SHA, not tag)
```

### 5. Container Image Security

```bash
# Dockerfile audit
hadolint Dockerfile

# Image scanning (Multi-layer: OS + App dependencies + Config)
trivy image --severity HIGH,CRITICAL nginx:latest

# Minimal base images
# Priority: distroless → alpine → slim → avoid latest
docker scout quickview nginx:latest

# Image signing
cosign sign --key cosign.key myimage:tag
cosign verify --key cosign.pub myimage:tag
```

### 6. Third-Party Dependency Review

```text
New Dependency Checklist:
□ Maintenance status: Recent commits in the last 6 months? Maintainer activity?
□ Security history: Any history of malicious code injection?
□ Dependency tree: How many new transitive dependencies are introduced?
□ License: Compatible with project license?
□ Alternatives: Are there safer alternatives (Snyk Advisor / Socket.dev scores)?
```

Risk Assessment Matrix:
High Maintenance × Low Dependency Count × Compatible License → Low Risk
Low Maintenance × High Dependency Count × License Conflicts → High Risk

## Toolchain

| Tool | Purpose | Installation |
|------|---------|---------------|
| OWASP Dependency-Track | Enterprise-grade continuous SCA | `docker pull dependencytrack/apiserver` |
| OSV-Scanner | Free SCA (OSV.dev ecosystem) | `go install github.com/google/osv-scanner` |
| Trivy | Image + Dependency + IaC scanning | `apt install trivy` |
| Syft | SBOM generation | `curl -sSfL https://raw.githubusercontent.com/anchore/syft/main/install.sh` |
| cdxgen | CycloneDX SBOM generation | `npm install -g @cyclonedx/cdxgen` |
| Cosign | Container signing | `go install github.com/sigstore/cosign/v2/cmd/cosign` |
| Gitleaks | Secret/credential scanning | `go install github.com/gitleaks/gitleaks/v8` |
| Snyk | Commercial SCA + vulnerability reachability | `npm install -g snyk` |
| CodeQL | Code analysis + data flow | Built-in in GitHub Actions |

## References

- `references/sbom-sca-methodology.md` — SBOM + SCA methodology
- `references/cicd-pipeline-security.md` — CI/CD pipeline security audit

## Task Completion Self-Check (MUST pass before claiming completion)

- [ ] Did I execute every step in the workflow (rather than just reading them)?
- [ ] Did I use real tool paths based on `tool-index`?
- [ ] Did I produce reproducible evidence (commands/scripts/screenshots/reports)?
- [ ] Did I complete and update the Checklist items required by RULES?
