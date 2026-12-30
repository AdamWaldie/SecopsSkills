# Code Audit Checklist (Condensed)

- [ ] List of all external input entry points
- [ ] Authentication/Authorization middleware coverage
- [ ] Whether multi-tenant IDs are bound to sessions
- [ ] Deserialization / pickle / YAML load vulnerabilities
- [ ] SSRF outbound access and protocol restrictions
- [ ] Key and token storage
- [ ] File upload paths and types
- [ ] Dangerous exec/system/Runtime calls
