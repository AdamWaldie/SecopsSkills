# Detailed Analysis of .NET Obfuscator Deobfuscation

Identification, shell removal, and anti-tamper bypass for mainstream .NET obfuscators. Core tools: **de4dot** (automatically identifies most shells) + **dnSpyEx** (manual patching) + **dnlib** (scripted).

## Decision Matrix

| Obfuscator | de4dot type | Typical Characteristics | Auto Shell Removal | Manual Considerations |
|------------|-------------|-------------------------|--------------------|-----------------------|
| ConfuserEx 1.x/2.x | `cfze` | anti-tamper, control flow obfuscation, string encryption, anti-debugging | ✅ Most automatic | New versions require patching anti-tamper first |
| ConfuserEx 3.x / Custom | `cfze` | Same as above + custom protector | ⚠️ Partial | Dump runtime / use dnlib |
| SmartAssembly | `sa` | String encoding, resource compression, method call hiding | ✅ Automatic | Extract resources |
| Babel.NET | `babel` | Method body encryption, control flow, strings | ✅ Automatic | — |
| Eazfuscator.NET | `eaz` | String/resource encryption, expression obfuscation | ⚠️ Partial | String decryptor |
| .NET Reactor | `reactor` | necrobit (code segment encryption) + anti-tamper | ⚠️ Difficult on new versions | Dump + rebuild metadata |
| Themida .NET | — | Shell + virtualization | ❌ de4dot does not work | Dump memory, approach via native code |
| Agile.NET / CliSecure | `agile` | Method body encryption | ✅ Automatic | — |

## Standard de4dot Usage
```powershell
# Automatic recognition (mostly sufficient)）
de4dot target.exe -o target-clean.exe

# Visible Assign type（Auto-identify failed）
de4dot --type cfze target.exe -o target-clean.exe

# First detect shell type
de4dot --detect target.exe

# Batch
de4dot *.exe

# Only unstring, no movement control flow (minimal intervention)）
de4dot --strtyp delegate --strtok METHOD_TOKEN target.exe
```
de4dot's `--strtyp` / `strtok` pattern: Only decrypts the string decoder (specifying the decryption method token), preserving the original control flow. Suitable for scenarios where you only want to view plaintext strings without touching anti-tamper mechanisms.

---

## ConfuserEx (Most Common)

### Feature Identification

- Entry module `<module>` class includes `[MethodImpl(NoInlining)]` anti-tamper checks
- Numerous `Dictionary<string, T>` string decoder invocations
- Control flow flattening (switch dispatch + state variables)
- Embedded `.cmp` compressed resources in the resource section
- dnSpyEx C# view: Garbled class/method names (`\uXXXX` or meaningless characters), method bodies filled with `int num = ...; switch(num)`

### Unpacking Process
```powershell
# 1. Standard Shell Demarches
de4dot target.exe -o target-clean.exe

# 2. If de4dot Report "unknown" Or it won't open when you're detached. → New/Privately. ConfuserEx
#    Confirm first. anti-tamper：
dnSpyEx Open → Find Module .cctor or Main Complete verification in
```
### Bypassing anti-tamper (common in new ConfuserEx versions)

ConfuserEx's `anti tamper` validates method body hashes at runtime, causing a crash if modified. de4dot typically handles older versions; newer ones require manual intervention:
```text
Methodology A — dnSpyEx Direct patch Verify Functions：
  1. Find anti-tamper Validation method (usually in <module> ..to call in the static structure）
  2. IL Edit: change the verification method to ret（Go straight back.）
  3. Save → Feed me again. de4dot

Methodology B — Run-time dump：
  1. Use it. MegaDumper / ExtremeDumper Run! dump RAM assembly
  2. dump It's declassified. Use it again. de4dot Clear the residue.
```
### Control Flow Restoration

de4dot will restore the flattened `switch` dispatch back to normal `if`/`while`. If it is not fully restored (residual state machine remains visible), run de4dot again or manually inspect the IL.

---

## SmartAssembly
```powershell
de4dot --type sa target.exe -o target-clean.exe
```
Features:
- Strings encoded with the `SmartAssembly.Runtime.Strong` series
- Resource compression (`{assembly}.Resources`)
- Method call hiding (`ProcessCaller` / indirect calls)

de4dot offers the best compatibility with SmartAssembly, typically resolving issues with a single click.

---

## .NET Reactor (necrobit)

The `.NET Reactor` **necrobit** obfuscator encrypts real method bodies and stores them in resources; they are decrypted and injected at runtime, leaving the original method bodies as empty shells. de4dot works well with older versions but often fails on newer versions (4.x+).
```text
When? de4dot When failed：
1. Let the program run.（dotnet target.exe Or double-click directly.）
2. MegaDumper / ExtremeDumper dump Process Memory → Exported Decrypt assembly
3. Use it. de4dot Cleaning dump The residue of the product.
4. If metadata Damaged, used dnlib Reconstruction (see common-workflow.md）
```
## Manual Extraction of String Decryption

The obfuscator encrypts strings and calls a decryption method at runtime to restore them. de4dot can usually automatically identify the decryption method; if identification fails, proceed manually:
```text
1. dnSpyEx Decryption method found (usually signed fixed)：static string Decrypt(int) or Decrypt(string, int)）
   - Feature: heavily called, parameter is numerical constant, returns string
2. Write down the method. token（Like 0x06000012）
3. de4dot Specify decryption：
   de4dot --strtyp delegate --strtok 0x06000012 target.exe -o target-clean.exe
```
If the decryption method itself is obfuscated (e.g., control flow flattening), you must first decontrol-flow before locating the decryptor.

## Common anti-debug techniques

| Technique | Location | Bypass |
|---|---|---|
| `Debugger.IsAttached` check | Any method | IL: change `ldc.i4.0; ret` or patch getter |
| `Debugger.IsLogging` | — | Same as above |
| Time detection (`DateTime.Now` delta) | Method entry | Patch the difference comparison |
| `CheckRemoteDebuggerPresent` P/Invoke | — | NOP the call |
| Exception-driven control flow (try/catch path selection) | Main logic | Cannot simply NOP; must analyze the real path of the catch block |

> .NET anti-debug is simpler than native — most are managed API calls, requiring only one line of IL modification with dnSpyEx.

## Fallbacks when de4dot fails

1. Run `de4dot --detect` to view the identification result and cross-reference it with the table above.
2. Dump the runtime (using MegaDumper / ExtremeDumper / Process Hacker to export modules).
3. Use a **dnlib script** for manual decryption (see the dnlib section in common-workflow.md).
4. Prioritize dynamic analysis: set a breakpoint at the decryption point while running; inspect the plaintext directly without needing to deobfuscate, which can still yield intelligence.

Community references: Washi blog post "misconceptions-about-dotnet" (common pitfalls in IL analysis), KANS .NET Reverse Engineering section, Guided Hacking "Top 5 .NET RE Tools".
