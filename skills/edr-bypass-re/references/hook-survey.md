# EDR Hook Research Cheat Sheet

> Authorized Red Teaming / Penetration Testing / Proprietary Product Testing Only. Unauthorized use is prohibited.

This document summarizes the monitoring points of mainstream EDR/AV solutions in user mode and kernel mode to assist red teams during reconnaissance in quickly identifying "what this handles."

## 1. Quick Reference for Mainstream EDR Fingerprints and Hook Patterns

| Vendor / Product | User-Mode Components | Kernel Driver | Primary Monitoring Surface |
|------------------|----------------------|---------------|----------------------------|
| CrowdStrike Falcon | `CSFalconService.exe`, `CSAgent.sys` injected into target process | `CSAgent.sys`, `CSBoot.sys` | Heavy kernel callback + ETW-TI; few user-mode hooks (cloud-based) |
| Microsoft Defender for Endpoint (MDE) | `MsMpEng.exe`, `MpClient.dll` | `WdFilter.sys`, `WdBoot.sys`, `WdNisDrv.sys` | Comprehensive: AMSI + ETW-TI + ntdll inline hook + kernel callback |
| SentinelOne | `SentinelAgent.exe`, `SentinelHelperService.exe` | `SentinelMonitor.sys`, `SentinelDeviceControl.sys` | Heavy user-mode ntdll hook + kernel callback + proprietary ETW provider |
| Elastic Defend (formerly Endpoint Security) | `elastic-endpoint.exe` | `elastic-endpoint-driver.sys` | Primarily ETW + limited ntdll hooks, paired with Elastic Agent upload |
| ESET | `ekrn.exe`, `eamsi.dll` | `eamonm.sys`, `epfwwfp.sys` | Very heavy user-mode hooking (NtCreateFile / NtOpenProcess, etc.) |
| Sophos Intercept X | `SophosFileScanner.exe`, `SophosNtpService.exe` | `SophosED.sys`, `hmpalert.sys` | ntdll hook + HMPA memory protection + kernel callback |
| Kaspersky | `avp.exe`, `klif.sys` | `klif.sys`, `klhk.sys` | Heavy user-mode hooking + KLIF proprietary micro-filter + network filter driver |
| Trend Micro Apex One | `TmListen.exe`, `TmCCSF.dll` | `tmcomm.sys`, `tmactmon.sys` | User-mode hooking + behavior monitoring driver |
| Carbon Black | `RepMgr.exe`, `RepWAV.exe` | `ParityDriver.sys` | Kernel callback + ETW focused |

### Quick Fingerprint Script
```powershell
$edrSigs = @{
    'CSAgent'           = 'CrowdStrike Falcon'
    'SentinelAgent'     = 'SentinelOne'
    'elastic-endpoint'  = 'Elastic Defend'
    'ekrn'              = 'ESET'
    'MsMpEng'           = 'Microsoft Defender'
    'SophosFileScanner' = 'Sophos Intercept X'
    'avp'               = 'Kaspersky'
    'TmListen'          = 'Trend Micro Apex One'
    'cb'                = 'Carbon Black'
}

Get-Process | ForEach-Object {
    foreach ($k in $edrSigs.Keys) {
        if ($_.ProcessName -match $k) {
            "[+] $($edrSigs[$k]) detected: $($_.ProcessName) (PID $($_.Id))"
        }
    }
}

Get-ChildItem 'C:\Windows\System32\drivers\*.sys' |
    Where-Object { $_.Name -match 'CSAgent|Sentinel|elastic|eam|WdFilter|Sophos|klif|tmcomm|Parity' } |
    Select-Object Name, VersionInfo
```
## 2. Key Functions for User-Mode ntdll Hooking

EDR solutions almost certainly hook the following `ntdll.dll` exports (categorized by ATT&CK behaviors):

| Function | Monitored Behavior | ATT&CK |
|----------|-------------------|--------|
| `NtCreateThreadEx` | Remote thread injection, QueueUserAPC injection | T1055.002 / T1055.004 |
| `NtAllocateVirtualMemory` | Shellcode allocation of RWX memory | T1055 |
| `NtAllocateVirtualMemoryEx` | Cross-process memory allocation (Win10+ new API) | T1055 |
| `NtProtectVirtualMemory` | Changing page permissions from RW to RX | T1055 |
| `NtWriteVirtualMemory` | Cross-process shellcode writing | T1055.012 |
| `NtMapViewOfSection` | Section-based injection (Process Doppelganging / Ghosting) | T1055.013 |
| `NtCreateSection` | Used in conjunction with MapViewOfSection | T1055.013 |
| `NtOpenProcess` | Opening target process to obtain a handle | T1057 |
| `NtQueueApcThread` / `NtQueueApcThreadEx` | APC injection | T1055.004 |
| `NtCreateProcess` / `NtCreateProcessEx` / `NtCreateUserProcess` | Creating child processes (including PPID spoofing) | T1106 |
| `NtSetContextThread` | Modifying thread context (thread hijacking injection) | T1055.003 |
| `NtResumeThread` | Resuming the thread after injection | T1055 |
| `NtQuerySystemInformation` | Enumerating processes, drivers, and handles | T1057 / T1082 |
| `NtAdjustPrivilegesToken` | Privilege escalation to obtain SeDebugPrivilege and others | T1134 |
| `NtLoadDriver` | Loading a kernel driver (BYOVD) | T1543.003 |

### Verifying the Presence of Hooks
```powershell
# Simple: Put the disk on. ntdll and current processes ntdll Invert diff
# 1. Get the disk. ntdll
copy C:\Windows\System32\ntdll.dll C:\temp\ntdll_clean.dll

# 2. Yes. windbg Medium attach Any process, export the current ntdll It's... .text Paragraph
# .writemem c:\temp\ntdll_live.bin ntdll!.text L?<size>

# 3. Use it. IDA / radare2 Invert NtAllocateVirtualMemory，It's normal.：
#    mov r10, rcx
#    mov eax, <SSN>
#    test byte ptr [...]
#    jne ...
#    syscall
#    ret
# If the first one becomes jmp <Address>，That's... hook
```
## 3. Kernel Callback Monitoring Points

Common kernel callbacks registered by EDR (all can be unregistered by the BYOVD path in `attack-chain`, but at a high cost):

| API | Registration Timing | Defender Use Case |
|-----|--------------|------------------|
| `PsSetCreateProcessNotifyRoutineEx` | Process creation / exit | Intercept suspicious child processes |
| `PsSetCreateThreadNotifyRoutine` | Thread creation / exit | Detect remote thread injection |
| `PsSetLoadImageNotifyRoutine` | DLL / EXE loading into any process | Module integrity / unsigned code interception |
| `CmRegisterCallback` / `CmRegisterCallbackEx` | Registry operations | Persistence detection |
| `ObRegisterCallbacks` | `OpenProcess` / `OpenThread` handle requests | Prevent LSASS handle acquisition (T1003.001) |
| `MmRegisterPhysicalMemoryCallback` | Physical memory mapping | Prevent DMA / Memory forensics |
| `IoRegisterFsRegistrationChange` | File system registration | Minifilter coordination |
| `KeRegisterNmiCallback` | NMI (rarely used by EDR) | Exception monitoring |
| `EtwRegister` (kernel side) | Kernel ETW reporting | Coexist with ETW-TI |

### Enumerating registered callbacks using windbg
```text
0: kd> dx -r1 nt!PspCreateProcessNotifyRoutine
0: kd> dx -r1 nt!PspCreateThreadNotifyRoutine
0: kd> dx -r1 nt!PspLoadImageNotifyRoutine

0: kd> !object \Callback
0: kd> !object \Callback\ProcessObject
```
Alternatively, use tools like PChunter or DRVHV for regular users to visually inspect the callback list.

## 4. Static dump of the hook table (IDA + windbg workflow)

### Workflow A: Single-process comparison
```text
1. Find one who's been EDR Process of injection of user-state components (anytime alive process)）
2. windbg attach (-pn target.exe)
3. lm m ntdll  → Get the module base
4. .writemem c:\temp\ntdll_live.bin ntdll+0x0 L?<image size>
5. - Put it on. C:\Windows\System32\ntdll.dll Copy As c:\temp\ntdll_disk.dll
6. Yes. IDA Load two files, jump to NtAllocateVirtualMemory：
     - disk：Standard prologue
     - live：Article I jmp <0x7FFE000000xx>
7. Follow me. jmp Destination Address → That's... EDR It's... trampoline，dump Come out.
8. In trampoline Look where it's headed. DLL，Confirm. EDR Module Name
```
### Process B: Batch Hook Table Generation

Use `HookHunter` or a custom script:
```powershell
# pseudo workflow，For more details. references Scripts mentioned
$disk = Get-Content C:\Windows\System32\ntdll.dll -Encoding Byte
$live = # Pass. OpenProcess + ReadProcessMemory Take it.
# Comparison .text Each segment export Before 16 Bytes
```
## 5. Automatic Detection with `pe-sieve`

`pe-sieve` is the preferred tool for reconnaissance of EDR hooks and implant self-tests:
```powershell
# Basic scan
pe-sieve64.exe /pid 1234

# Recommended combinations (inclusive) shellcode and hook Test）
pe-sieve64.exe /pid 1234 /shellc 3 /modules 3 /imp 3 /data 3 /dir hooks_dump

# Key parameters：
#   /shellc N    shellcode Scan Level (0-3)
#   /modules N   Module completeness check (0-3)
#   /imp N       IAT hook Inspection
#   /data N      Data segment scanning
#   /dir <path>  dump Output Directory
```
Output will generate `*.tag` files under `hooks_dump/<pid>.<name>/`, listing hook addresses:
```text
modified_modules.tag Example:：
71f10000;ntdll.dll
71f1a3b0;hook;jmp_far
71f1c020;hook;jmp_near
```
Can be directly fed to IDA to jump to the corresponding RVA for further analysis.

### Embedding `pe-sieve` (self-check) in the implant

In practice, `pe-sieve` is often compiled as a library (`libpe-sieve`) so that the implant performs a self-check at startup: if `ntdll` has been hooked, it triggers the unhooking process; however, if you find yourself hooked, be cautious, as this may indicate execution within a sandbox.

## 6. API Monitor v2 Dynamic Observation

API Monitor v2 (Rohitab) is suitable for observing in a lab environment when and where EDR inserts hooks:
```text
1. Start API Monitor v2（Administrator）
2. API Filter Check：
     - NT Native API → Memory Management
     - NT Native API → Process and Thread
     - Windows Defender / AMSI（If visible）
3. Monitor New Process → Selection implant Test sample
4. Observation：
     - NtAllocateVirtualMemory Call Order
     - Was it... EDR DLL Turn
5. Yes. Modules tab What are you looking at? EDR DLL By LoadLibrary Injection
```
## 7. Common EDR DLLs (Userland) Quick Reference

| DLL | Vendor | Notes |
|-----|--------|-------|
| `umppc*.dll` | Microsoft Defender | MpClient userland |
| `mpoav.dll` | Microsoft Defender | AMSI provider |
| `aswAMSI.dll` | Avast | AMSI provider |
| `eamsi.dll` | ESET | AMSI provider |
| `IDPMServiceClient.dll` | Sophos | HMPA injection |
| `klsihk64.dll` | Kaspersky | Inject into target process |
| `CrowdStrike.Sensor.dll` | CrowdStrike | Legacy version; new versions rely primarily on kernel |
| `SentinelInjection64.dll` | SentinelOne | Userland injection |
| `TmUmEvt64.dll` | Trend Micro | Behavior monitoring |

Once the target EDR is confirmed, decide which DLL to reverse for retrieving the hook table.

## Reference Links

- pe-sieve: <https://github.com/hasherezade/pe-sieve>
- HollowsHunter: <https://github.com/hasherezade/hollows_hunter>
- API Monitor v2: <http://www.rohitab.com/apimonitor>
- MITRE ATT&CK T1562: <https://attack.mitre.org/techniques/T1562/>
- MITRE ATT&CK T1055: <https://attack.mitre.org/techniques/T1055/>
- ired.team EDR notes: <https://www.ired.team/offensive-security/defense-evasion>

## Route Callbacks

After completing the hook research, return to Step 3 in `SKILL.md` to select a bypass technique combination, then execute according to `references/unhook-techniques.md` and `references/telemetry-blinding.md`.
