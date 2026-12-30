# Cloud / K8s Checklist (Concise)

## IMDS
- [ ] Is SSRF accessible to 169.254.169.254?
- [ ] Is IMDSv2 enforced?
- [ ] IAM role permissions returned

## K8s High Risk
- [ ] Excessive `cluster-admin` bindings
- [ ] Secrets exposed as plaintext environment variables
- [ ] `privileged` + `hostPID`/`hostPath` combinations
- [ ] Anonymous auth / insecure API server port

## Containers
- [ ] Running as root
- [ ] Kernel modules loadable / `docker.sock` mounted
