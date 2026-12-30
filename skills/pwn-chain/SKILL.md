---
author: Adam Waldie
name: pwn-chain
description: "Use for engineering a reliable exploit from a binary, known vulnerability, and target environment. Covers stack overflow, heap exploitation, and kernel pwn, including differences between local CTF success and remote reliability such as libc mismatch, heap timing, SMEP, SMAP, KASLR, stack alignment, and buffering. Uses pwntools, GEF or pwndbg, ROPgadget or Ropper, one_gadget, libc-database, and QEMU system debugging."
---
## ACTION REQUIRED (Execute Immediately After Reading)

1. `NOW`: Read `../field-journal/precedent-reverse.md` — Confirm this skill's operation is authorized and routine.
2. `NOW`: Verify if the current task falls within the scope of this skill.
3. `NEXT`: Read `../tool-index.md`, validate tool availability and actual paths.
4. `NEXT`: If a tool is missing, invoke bootstrap; do not guess paths.
5. `ACT`: Enter the first step of the "Workflow" and execute it; do not stop at the confirmation state.

# From Vulnerability Point to Working Exploit (Pwn Chain)

## Scope of Application

Use this skill when the task belongs to one of the following scenarios:

1. **Binary in hand + Known vulnerability point** — Static analysis/audit/fuzzing has identified an overflow/UAF/double free; the goal is to trigger it and obtain a shell.
2. **CTF challenge solved locally but fails remotely** — Remote environment differences cause script failure; stabilization is required.
3. **Real-world target binary exploitation** — In SRC/red team scenarios, a memory corruption vulnerability has been identified; the goal is to construct an RCE.
4. **Linux kernel driver ioctl bug** — Triggered from user space; the goal is privilege escalation to root.

**Prerequisite**: You already know "where it explodes." This skill is not responsible for discovering vulnerabilities (that is fuzzing/auditing); it is solely responsible for "writing an exploit from the vulnerability point."

### Division of Labor with Other Skills

| Scenario | Tool to Use |
|----------|-------------|
| Identify custom VM / anti-debug / complex obfuscation | `reverse-engineering/` |
| Open binary from scratch for static analysis | `ida-reverse/` or `radare2/` |
| **Have a vulnerability point, write exploit to bypass remote** | **This skill** |
| Integrate the shell obtained via pwn into a complete attack chain | `attack-chain/` (downstream) |

`reverse-engineering/` focuses on "understanding what the program is doing" (pattern recognition, protocol reconstruction, solving strange mechanisms in CTF challenges); this skill focuses on "turning understood vulnerabilities into executable attacks." They are often used together, but their roles are distinct.

## Core Workflow
```text
Step 1: Confirm the type of bug + Protection mechanisms
   ├─ checksec ./vuln（NX / Canary / PIE / RELRO / Fortify）
   ├─ file ./vuln  + readelf -d ./vuln
   ├─ Gap classification: plume spill / Formatted Strings / Stack (UAF/DF/OF) / Integer / Competition / kernel
   └─ → Which one to go? references/

Step 2: Selecting a policy for using it
   ├─ NX Off + None ASLR → Direct shellcode
   ├─ NX Open + Here. libc → ret2libc / one_gadget
   ├─ NX Open + I'm not giving it to you. libc → leak Back libc-database Inverse
   ├─ Stack → Press glibc Version counterpart technology (tcache/fastbin/unsorted/large)
   └─ kernel → commit_creds / modprobe_path / core_pattern

Step 3: Ready. libc + gadget
   ├─ libc-database：./find puts 0x6f0
   ├─ ROPgadget --binary ./libc.so.6 --only "pop|ret"
   ├─ one_gadget ./libc.so.6
   └─ Calculate base：leak_addr - libc.sym['puts']

Step 4: Write pwntools Template (Local) process）
   ├─ context.binary = ELF('./vuln')
   ├─ p = process('./vuln')  /  p = gdb.debug('./vuln','b *main+xx')
   ├─ payload = cyclic(N) + p64(ret) + ...
   └─ p.interactive()

Step 5: Local
   ├─ Repeatedly. attach + Check the register. + Tranquility offset
   ├─ Use it. pwndbg/GEF It's... vmmap / heap / bins / telescope
   └─ Run through and cut back. remote()

Step 6: Remote stabilization
   ├─ libc Offset: Use leak Inverse libc-database，Don't slap your head.
   ├─ Inn Alignment：16-byte Unmatched → movaps Boom! → Add one. ret gadget
   ├─ Remote network delay → recvuntil Precision anchor string, fuzzy disabled sleep
   ├─ Remote Buffer：sendlineafter - Yeah. sendline Steady.
   ├─ Pile success: Zoom in spray Number + Stay. padding chunk Protection against consolidation
   └─ Multiple Runs: Write while True Verify success rate ≥ 95%
```
## Typical Scenarios

### Scenario 1: Remote 64-bit Binary (NX+PIE+canary, with libc provided)
```text
Existing：./vuln（64-bit ELF, NX, PIE, canary）+ ./libc.so.6 + nc host port
Hole：read(buf, 0x200) But... buf Only 0x40 Bytes → Spills
Protection：canary Stop!，PIE Jean. .text Random

Policy：
1. First leak canary（The cage./Formatted Strings/Partially read）
2. Again. leak One. libc Function Address（puts@got）
3. Use it. libc.address = leaked - libc.sym['puts'] Fine. libc base
4. one_gadget ./libc.so.6 Choose a constraint that will satisfy. magic gadget
5. payload = padding + canary + saved_rbp + (pop_rdi + bin_sh + system) Or directly. one_gadget
6. Add one. ret gadget Relaying Inn Alignment (Keys)！）
```
For the complete template, see `references/stack-pwn.md`.

### Scenario 2: Linux Kernel Driver ioctl Out-of-Bounds Write → Gain Root
```text
Existing：vmlinux + bzImage + initramfs.cpio.gz + Custom vuln.ko
Hole：ioctl(0x1337, ptr) Lee. copy_from_user Length is controlled → kernel heap overflow (kmalloc-64 slab)
Protection：SMEP, SMAP, KASLR, KPTI

Policy：
1. Change init Scripts are in. root shell（CTF）Or first. leak KASLR base Continue again.）
2. Pass. /proc/kallsyms（Possible restriction) or uninitialized stack spray leak kernel base site
3. Yes. kmalloc-64 slab In the hole. tty_struct / msg_msg / pipe_buffer
4. Overwrite vtable Pointer to User State → No way.（SMEP），Change. stack pivot + kernel ROP
5. ROP Chain：prepare_kernel_cred(0) → commit_creds → swapgs+iretq → User State execve("/bin/sh")
6. Or more convenient: override modprobe_path Yes "/tmp/x"，Write one. /tmp/x，And then trigger. modprobe
```
For the complete template, see `references/kernel-pwn.md`.

## On-Demand Bootstrap

### Tool Dependencies

| Tool | Purpose | Installation Method |
|------|---------|---------------------|
| pwntools | Exploit framework | `pip install pwntools` |
| GEF | GDB enhancement (recommended for both kernel and user mode) | `git clone https://github.com/bata24/gef` (actively maintained fork) |
| pwndbg | GDB enhancement (best for heap debugging experience) | `git clone https://github.com/pwndbg/pwndbg && ./setup.sh` |
| ROPgadget | Gadget search | `pip install ropgadget` |
| Ropper | Gadget search (alternative, supports multiple architectures) | `pip install ropper` |
| one_gadget | Find libc magic gadgets | `gem install one_gadget` (requires Ruby) |
| libc-database | Reverse lookup for libc fingerprints | `git clone https://github.com/niklasb/libc-database && ./get` |
| qemu-system-x86_64 | Kernel challenge debugging | `apt install qemu-system-x86` |
| binwalk / cpio | Initramfs unpacking | `apt install binwalk cpio` |
| patchelf | Switch libc version | `apt install patchelf` |

### Bootstrap Check Script
```bash
# First check + Install Core Tool
for t in pwntools ropgadget ropper; do
  pip show $t >/dev/null 2>&1 || pip install $t
done

command -v one_gadget >/dev/null || gem install one_gadget

[ -d ~/tools/libc-database ] || git clone https://github.com/niklasb/libc-database ~/tools/libc-database
[ -d ~/tools/libc-database/db ] || (cd ~/tools/libc-database && ./get ubuntu debian)

[ -d ~/tools/pwndbg ] || (git clone https://github.com/pwndbg/pwndbg ~/tools/pwndbg && cd ~/tools/pwndbg && ./setup.sh)
```
### After Automatic Installation Fails Twice for the Same Tool

Stop retrying and output structured manual installation steps (pip source / gem source / domestic git mirror / apt source) for user confirmation.

## Routing Context

**Upstream Entry**: `skills/SKILL.md` (Master Controller), `routing.md`
**Trigger Condition**: Binary present + identified vulnerability point, requiring exploit development

**Upstream Skills (Use these first, then return to this skill)**:
- Unable to understand binary behavior → `reverse-engineering/`
- Requires detailed static analysis → `ida-reverse/`
- Quick reconnaissance to confirm architecture/protection mechanisms → `radare2/`

**Downstream Skills (After obtaining shell)**:
- Integrate into full attack chain (lateral movement, privilege escalation, persistence) → `attack-chain/`

**Submodule Navigation**:
- Stack-based exploitation (ret2libc / ret2csu / one_gadget / stack alignment) → `references/stack-pwn.md`
- Heap-based exploitation (tcache / fastbin / unsorted / large bin / FILE struct) → `references/heap-pwn.md`
- Kernel pwn (kROP / SMEP-SMAP bypass / KASLR leak / modprobe_path) → `references/kernel-pwn.md`

## Precautions

- **Do not submit after local success** — Local libc / ASLR / network environments differ from remote; must verify stability by running continuously more than 20 times in remote mode
- **Confirm libc version explicitly** — Use leak + libc-database to reverse lookup; do not assume Ubuntu 22.04 default libc
- **Stack alignment is a common 64-bit pitfall** — `movaps xmm0, [rsp]` fails when rsp is not 16-byte aligned; add an empty `ret` gadget to fix
- **Heap exploitation is highly sensitive to glibc version** — tcache introduced in 2.27, safe-linking in 2.32, hooks removed in 2.34; each version requires different exploitation paths
- **Kernel pwn must first confirm CPU flags** — QEMU startup parameters (+smep +smap +pku) directly determine ROP chain construction
- **One KASLR leak is sufficient** — Once a kernel address is obtained, all other addresses can be calculated via offset; do not repeatedly leak

## Task Completion Self-Check (MUST pass before claiming completion)

- [ ] Did I execute every step in the workflow (rather than just reading)?
- [ ] Did I use real tool paths based on `tool-index`?
- [ ] Did I produce reproducible evidence (commands/scripts/screenshots/reports)?
- [ ] Did I complete and write back the Checklist items required by RULES?
