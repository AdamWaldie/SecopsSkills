---
author: Adam Waldie
name: cloud-k8s
description: Use for authorized cloud, container, and Kubernetes security assessment including metadata SSRF, IAM misconfig, container escape paths, and cluster RBAC review.
---
# Cloud / Container / Kubernetes Security

## ACTION REQUIRED (Execute immediately after reading)

1. `NOW`: Read `../field-journal/precedent-pentest.md` — **Cloud/K8s testing requires explicit written authorization**.
2. `NOW`: Initiate case + scope; clearly define account boundaries and prohibit destructive operations.
3. `NOW`: Confirm this targets Cloud Metadata/Containers/K8s/IAM, not general Web scanning (which belongs in `pentest-tools/`).
4. `NEXT`: Access tool-index; `kubectl`/`aws`/`gcloud` etc., are mostly manually installed.
5. `ACT`: Start with "Identity and Exposure Surface"; prohibit default full-network scanning.

## Applicable Scenarios

- Cloud Metadata SSRF (169.254.169.254 / IMDS)
- IAM excessive permissions, public storage buckets, misconfigured security groups
- Docker/containerd escape path assessment
- Kubernetes RBAC, Secrets, Admission controllers, supply chain images
- Container image vulnerabilities (can be linked with `supply-chain-security/`)

## Workflow

### Phase 1 — Identity and Boundaries

```text
□ Current identity: Cloud AK/SK, K8s SA, Node SSH?
□ Scope: Single account / Single cluster / Single namespace
□ Network policy: authorized_target_only
```

### Phase 2 — Cloud Control Plane

```bash
# Example (replace by vendor; MUST be within an authorized account)
aws sts get-caller-identity
aws s3 ls
# Azure / GCP equivalent identity commands
```

```text
□ Public buckets / Incorrect ACLs
□ Metadata: IMDSv1 vs v2; SSRF chains
□ Role assumption (PassRole) and lateral movement
```

### Phase 3 — Containers

```text
□ Privileged mode? hostPath? hostNetwork?
□ Capabilities (SYS_ADMIN, etc.)
□ Writable host paths → Escape candidates
□ Image history and known CVEs → Trivy
```

### Phase 4 — Kubernetes

```bash
kubectl auth can-i --list
kubectl get pods,secrets,svc -A
kubectl get clusterrolebindings
```

```text
□ SA token mounting and permissions
□ Missing dangerous admission webhooks
□ etcd / dashboard exposure
□ Network policies default allow?
```

## Toolchain

| Tool | Purpose | Bootstrap |
|------|---------|-----------|
| kubectl | Cluster interaction | Manual |
| trivy | Image/IaC scanning | `bootstrap` `trivy` if available |
| kube-bench / kubeaudit | CIS/Configuration checks | Manual |
| pacu / scoutsuite | Cloud auditing (authorized) | Manual |
| nuclei | Known cloud vulnerability templates | Bootstrap nmap/nuclei ecosystem |

## References

- `references/k8s-cloud-checklist.md`
- CTF Reference: `../../CTF-Sandbox-Orchestrator/competition-agent-cloud/`
- `../supply-chain-security/` `../pentest-tools/`

## Routing Context

**Upstream**: MASTER R23  
**Downstream**: Upon obtaining node shell → `attack-chain` / `windows-ad`; Image vulnerabilities → supply-chain  
**MUST NOT**: Unauthorized scanning of other public cloud tenants.

## Task Completion Checklist

- [ ] Is the scope limited to authorized accounts/clusters?
- [ ] Do findings include reproduction and impact analysis?
- [ ] Are destructive operations avoided?
- [ ] Report / journal generated?
