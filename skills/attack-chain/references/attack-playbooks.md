# Attack Chain Playbook Quick Reference

> Select the corresponding playbook based on the target type; each playbook defines a standard path from initial access to achieving objectives.

---

## Playbook 1: External Web Application → Domain Controller

```
1. Subdomain enumeration + port scanning
2. Web fingerprinting → Identify vulnerable components
3. Exploit vulnerability to obtain Webshell / RCE
4. Internal information collection (ipconfig/ifconfig, arp, net user)
5. Tunnel establishment (frp/chisel/ssh)
6. Internal network scanning (live hosts, open ports)
7. Credential harvesting (mimikatz/hashdump/config files)
8. Lateral movement (PTH/WMI/PsExec)
9. Domain information collection (BloodHound)
10. Domain privilege escalation (Kerberoasting/DCSync/constrained delegation)
11. Obtain Domain Controller access
```

**Key Toolchain**: subfinder → httpx → nuclei → sqlmap/sstimap → frp → nmap → mimikatz → crackmapexec → bloodhound → certipy

---

## Playbook 2: Phishing → Internal Network Penetration

```
1. Target employee information collection (LinkedIn/Maimai)
2. Construct phishing email (spoofed sender/legitimate subject)
3. Payload creation (macro documents/LNK/ISO/HTML smuggling)
4. Send phishing email
5. Wait for execution (C2 beacon)
6. Local information collection + privilege escalation
7. Credential extraction
8. Lateral movement
9. Persistence
10. Objective achieved
```

**Key Toolchain**: theHarvester → gophish → msfvenom/cobalt-strike → mimikatz → bloodhound

---

## Playbook 3: Near-Source Penetration → Internal Network

```
1. Physical reconnaissance (WiFi signals, door access types, USB ports)
2. WiFi attacks (Fluxion spoofed hotspot / WPA cracking)
   OR BadUSB implantation (Rubber Ducky keyboard injection)
   OR Network implantation (Raspberry Pi / LAN Turtle)
3. Gain internal network access point
4. Internal network scanning
5. Follow steps 5-11 from Playbook 1
```

**Key Toolchain**: fluxion/aircrack-ng → rubber-ducky → frp → nmap → crackmapexec

---

## Playbook 4: Cloud Environment Penetration

```
1. Cloud asset discovery (subdomain → CNAME → cloud provider)
2. Bucket enumeration (S3/OSS/Blob public access)
3. SSRF → Cloud metadata (169.254.169.254)
4. Obtain temporary credentials (AK/SK/Token)
5. Cloud API enumeration (IAM/EC2/Lambda/RDS)
6. Privilege escalation (PassRole/AssumeRole)
7. Lateral movement (cross-account/cross-region)
8. Data exfiltration
```

**Key Toolchain**: subfinder → nuclei(ssrf) → aws-cli → pacu → ScoutSuite

---

## Playbook 5: Bug Bounty / SRC Rapid Scanning

```
1. Asset collection (subdomains + ports + JS files)
2. Fingerprinting → Rapid verification of known vulnerabilities (nuclei)
3. Parameter discovery (arjun/paramspider)
4. Category-by-category testing:
   - IDOR/Breakout (modify ID/modify role)
   - SSRF (internal network probing/cloud metadata)
   - SQL injection (sqlmap)
   - XSS (xsstrike)
   - File upload (bypass detection)
   - Logic flaws (payment/verification code/password reset)
5. Write PoC + Submit report
```

**Key Toolchain**: subfinder → httpx → nuclei → arjun → sqlmap → xsstrike → burpsuite

---

## Playbook 6: AD CS Certificate Attack

```
1. Discover AD CS service (certipy find)
2. Identify vulnerable templates (ESC1-ESC8)
3. Request malicious certificate
4. Use certificate to authenticate as target user
5. Obtain NTLM Hash or TGT
6. DCSync export all credentials
```

**Key Toolchain**: certipy → rubeus → mimikatz → secretsdump

---

## General Decision Matrix

| Current State | Next Priority Step |
|---------------|-------------------|
| Only target domain | Subdomain enumeration → Port scanning → Web fingerprinting |
| Have web vulnerability | Obtain shell → Internal information collection |
| Have low-privilege shell | Privilege escalation → Credential extraction |
| Have one internal machine | Establish tunnel → Internal network scanning → Lateral movement |
| Have domain user credentials | BloodHound → Find attack path |
| Have domain admin Hash | DCSync → Golden Ticket |
| Have cloud AK/SK | Enumerate privileges → Escalate → Data exfiltration |
| Phishing executed | Local privilege escalation → Credentials → Lateral movement |
| Near-source access | Internal network scanning → Same as above |
