# CI/CD Pipeline Security Audit

## Pipeline Attack Surface
```text
Threat model（STRIDE）:
□ Liar.: Fake Build/Signature/Source
□ Change: Modify Source/Build products/Dependency
□ Denied.: Malicious operation without audit logs
□ Information leak: Pipe Log/Build the product leak key
□ Refuse Service: It's exhausted. CI Resources/Disruption Build
□ Permissions Up: Runner Run!/Key Steal
```
## Audit Checklist

### 1. Pipeline as Code Configuration
```yaml
# GitHub Actions Audit highlights
# ❌ Risk mode
on:
  pull_request_target:  # Accessible secrets It's... PR Trigger
    types: [opened]

# ❌ Script Infusion
- run: echo "${{ github.event.issue.title }}"  # User Input → shell

# ❌ Unlimited. token Permissions
permissions: write-all

# ✅ Security mode
on:
  pull_request:  # None secrets Visits
    types: [opened]

# ✅ Fixed to SHA
- uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683

# ✅ Minimum permissions
permissions:
  contents: read
```
### 2. Key Management
```bash
# Scan key in history submission
gitleaks detect --source . --verbose
trufflehog git file://. --only-verified

# Inspection Actions Secrets Use
gh secret list
# Confirm.: No hard-coded key, periodic rotation, minimum permission

# Runtime Key Injection
# ✅ Use OIDC Replace Long-Term Keys
# ✅ Secrets Only specific steps are exposed when needed
```
### 3. Build Integrity
```bash
# Build trace
# Generate unmovable construction records（SLSA L2+）
slsa-provenance generate --source . --output provenance.json

# Product signature
cosign sign-blob --key cosign.key artifact.tar.gz

# Authentication
cosign verify-blob --key cosign.pub --signature artifact.tar.gz.sig artifact.tar.gz
```
### 4. Runner Security
```text
□ Whether to use GitHub-hosted runner？（It's recommended. Every time it's completely new,）
□ Self-hosted runner: Is it quarantined? VM/Run in a container？
□ Whether or not to run fork PR？（self-hosted runner The risk is extremely high.）
□ Runner Is there a network access limit?？
□ Whether building caches can cross build leaks？
```
### 5. Dependency Pull Security
```text
□ npm: package-lock.json Submitted? --force / --legacy-peer-deps
□ pip: requirements.txt Freezing Versions? Prohibited pip install <Source not validated>
□ Docker: FROM Fixed digest？ Ban latest tag
□ Go: go.sum Whether to submit？
□ Private: Short term certificate certification token？
```
## Automated Check Pipeline
```yaml
# .github/workflows/supply-chain.yml
name: Supply Chain Security
on: [push, pull_request]

jobs:
  sca:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: SBOM Generate
        run: |
          npm install -g @cyclonedx/cdxgen
          cdxgen -o sbom.json
      
      - name: OSV Scan
        run: |
          go install github.com/google/osv-scanner/cmd/osv-scanner@latest
          osv-scanner scan --sbom sbom.json --format sarif > osv-results.sarif
      
      - name: Trivy Scan
        uses: aquasecurity/trivy-action@master
        with:
          scan-type: fs
          severity: CRITICAL,HIGH
          exit-code: 1
      
      - name: Secret Scan
        run: |
          docker run --rm -v $PWD:/src ghcr.io/gitleaks/gitleaks:latest \
            detect --source /src --verbose
      
      - name: Dependency-Track Upload
        run: |
          curl -X POST https://dtrack.example.com/api/v1/bom \
            -H "X-Api-Key: ${{ secrets.DTRACK_API_KEY }}" \
            -F "autoCreate=true" -F "project=myapp" -F "bom=@sbom.json"
```

Source: SLSA Framework, OWASP CI/CD Top 10, GitHub Security Lab
