# SBOM + SCA Methodology

## SBOM Standard Comparison

| Standard | Format | Ecosystem | Recommended Scenario |
|---|---|---|---|
| SPDX | JSON/YAML/tag-value | Linux Foundation, Yocto | License compliance priority |
| CycloneDX | JSON/XML | OWASP, Kubernetes | Security analysis priority |
| SWID | XML | ISO standards | Enterprise asset management |

## SBOM Generation Toolchain

```bash
# cdxgen: Generate CycloneDX SBOM from source code
cdxgen -o bom.json -t cyclonedx

# Syft: Generate from container or filesystem
syft nginx:latest -o spdx-json > sbom.spdx.json

# SBOM-Tool: Microsoft toolchain
sbom-tool generate -b ./build -bc ./src -pn MyApp -pv 1.0
```

## SCA Tool Comparison

| Tool | Free | Speed | Database | Accessibility |
|---|---|---|---|---|
| OSV-Scanner | ✅ | Very Fast | OSV.dev | ❌ |
| Trivy | ✅ | Fast | Multi-source | ❌ |
| Dependency-Track | ✅ | Medium | NVD + OSV + GitHub | ❌ (Requires plugin) |
| Snyk | ❌ | Medium | Proprietary | ✅ |
| CodeQL | ✅ | Slow | Code-level | ✅ |

## Vulnerability Prioritization Strategy

```
CVSS ≥ 9.0 + Public PoC available + Accessible → P0: Fix immediately
CVSS ≥ 7.0 + PoC available + Accessible → P1: Fix this week
CVSS ≥ 7.0 + No PoC or Not Accessible → P2: Fix in next iteration
Others → Follow standard process
```

## Manual Verification Three-Step Method

```bash
# 1. Confirm version (Do not blindly trust SBOM fields)
# Inside container: dpkg -l | grep <package>
# Node: cat node_modules/<pkg>/package.json | jq .version
# Python: pip show <package>

# 2. Confirm vulnerability
# Search CVE: https://osv.dev / https://nvd.nist.gov
# Check affected version ranges
# Locate GitHub Advisory / oss-security mailing list

# 3. Verify impact
# Search for public PoC: GitHub/Exploit-DB
# Analyze exploitation conditions: Authentication required? Local access? Specific config?
# Verify in isolated environment: docker run --rm -it vulnerable-image bash
```

## Continuous Monitoring

```yaml
# Daily SBOM update + scanning
schedule:
  - cron: "0 6 * * *"  # Every day at 6 AM
    steps:
      - cdxgen -o bom.json
      - osv-scanner scan --sbom bom.json
      - trivy fs --exit-code 1 --severity CRITICAL .
```

Source: OWASP CycloneDX, SPDX, Google OSV, CISA SBOM Guidance
