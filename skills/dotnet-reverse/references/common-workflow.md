# .NET Reverse Engineering General Workflow

Complete workflow details, IL patch reliability, string decryptor extraction, state machine identification, and dnlib scripting.

## Complete Workflow (End-to-End)

```text
1. Identify  → Confirm it is a .NET managed program (not native)
2. Detect    → DIE / de4dot --detect to identify obfuscators
3. Deobf     → de4dot to de-obfuscate (keep original sample)
4. Static    → dnSpyEx to browse C# view for location, IL view for key logic
5. Dynamic   → dnSpyEx debugger to set breakpoint on key method, inspect runtime plaintext
6. Patch     → IL editor to modify, Save Module
```

The output of each step must be saved to disk: original sample `target.exe` → de-obfuscated `target-clean.exe` → patched `target-patched.exe`.

## IL patch vs C# patch Reliability

**Core Conclusion: Use an IL editor for critical modifications; do not use a C# editor.**

| Dimension | C# Editor (Edit Method C#) | IL Editor (Edit IL) |
| :--- | :--- | :--- |
| Compilation Failure Risk | High (missing references, syntax errors, lambda rewrite failures) | Nearly zero |
| Fidelity of Information | Compiler regenerates IL, which may differ from original | Replaces in-place, instruction by instruction |
| Applicability | Changing a string, constant, or simple logic | Changing conditions, removing checks, modifying control flow |
| async/await/State Machines | Often fails to compile or distorts structure | Directly modifies state machine fields; reliable |

dnSpyEx's C# decompiler is based on read-only decompilation followed by an attempt to recompile. Recompiling compiler-generated code (state machines, closures, `yield`) often fails easily. The IL editor edits instructions directly, offering a "what you see is what you get" experience.

### Typical IL Patch Patterns

```text
Modify condition (if (check) → always true):
  Original: call bool Foo::Check()
            brfalse.s SKIP
  Modified: ldc.i4.1            ; push true
            brfalse.s SKIP      ; now never jumps, SKIP is skipped
  Or more directly:
            ldc.i4.1
            ret                 ; method returns true immediately

Modify condition (if (check) → always false):
  ldc.i4.0
  ret

Remove entire validation block:
  Fill with nop instructions, or replace with ret + correct return value

Modify string constant:
  C# editor usually works fine for strings (ldstr token swap), but if the string is in resources/encrypted, modify the decryption logic instead

Modify numeric constant:
  Directly change operands of ldarg / ldc instructions
```

## State Machine Identification (async/await / yield)

C#'s `async/await` and `IEnumerator` `yield` compile into **state machines**: the compiler generates a nested class where `MoveNext()` uses a `state` field for switch dispatch. dnSpyEx's C# view restores this to `async`, but decompilation may be distorted; the IL view of `MoveNext` is most accurate.

```text
Structure of MoveNext for async/await:
  switch(this.<>1__state) {
    case 0: ... logic before await; this.<>1__state = 1; await MoveNext;
    case 1: ... logic after await;
  }

To patch async logic: modify state transitions in MoveNext or specific conditions within cases.
Modifying async with C# editor almost always fails → must use IL.
```

## String Decryptor Extraction

See `obfuscators.md`. Here is a dnlib script for batch decryption of strings:

```csharp
// dnlib script: scan all string decryptor calls, restore at runtime, and write back
// Usage: dotnet script decrypt.csproj target.exe 0x06000012
using System;
using System.Reflection;
using dnlib.DotNet;
using dnlib.DotNet.Writer;
using dnlib.DotNet.Emit;

var module = ModuleDefMD.Load(args[0]);
var decryptorToken = uint.Parse(args[1], System.Globalization.NumberStyles.HexNumber);
```

// Find the decryption method and invoke it via reflection (requires loading the assembly into an AppDomain)
// Iterate through all methods, replacing `call Decryptor(token)` with `ldstr "decrypted result"`
foreach (var type in module.GetTypes())
    foreach (var method in type.Methods)
    {
        if (!method.HasBody) continue;
        var instrs = method.Body.Instructions;
        for (int i = 0; i < instrs.Count; i++)
        {
            // Identify the call decryption pattern: invoke decryptor to get plaintext, replace with ldstr
            // (The boilerplate for reflection-based decryption invocation is omitted here; the approach is: load original assembly →
            //   MethodInfo.Invoke to retrieve plaintext → set instrs[i] = OpCodes.Ldstr + operand=plaintext)
        }
    }

var opts = new ModuleWriterOptions(module);
module.Write("target-decrypted.exe", opts);

dnlib is the de facto standard for .NET metadata programming; de4dot internally uses it. It is the preferred choice when writing custom deobfuscation scripts.

## Key Points for Dynamic Debugging

The dnSpy debugger is significantly more friendly to .NET programs than native tools:

- **Breakpoints at method entry**: Right-click a method → Add Breakpoint
- **Inspect object values**: After breaking, view object fields and string contents directly in the Locals / Watch window
- **Memory writes**: You can modify runtime variable values directly (Edit Value)
- **Exception breakpoints**: Go to Debug → Exceptions, check the exception types you want to break on — obfuscators often use exceptions to drive control flow; breaking on exceptions reveals the actual execution path

### Exception-Driven Control Flow

Some obfuscators hide normal logic inside `try` blocks and use `throw` + `catch` for branching. Static inspection of IL may look like exception handling, but it is actually control flow:

```text
try { throw new CustomException(0x42); }
catch (CustomException e) {
    switch(e.Code) {
        case 0x42: Real Logic A; break;
        case 0x43: Real Logic B; break;
    }
}
```

Set a breakpoint on the exception (break on `CustomException`), trace the flow of the `Code` value. This is faster than manually parsing IL.

## Module Initializers (.cctor)

The static constructor (`<module>`'s `.cctor`) in a .NET module executes first upon assembly loading. Obfuscators often place anti-tamper / decryption initialization here. Analysis order:

```text
1. Examine <module>.cctor (Module .cctor) — decryption/anti-debugging initialization
2. Then examine Program.Main / Startup
3. If anti-tamper is in .cctor → patch .cctor before deobfuscating the shell
```

## Common Patterns for Extracting Configs / C2 / Keys

Red team tools and loaders often embed encrypted configurations, URLs/IPs, or keys in resources or fields, decrypting them at runtime:

```text
Locate the flow:
1. Check strings for plaintext URLs/IPs (usually obfuscated)
2. Find byte[] fields + decryption methods (AES/XOR)
3. Set a dynamic breakpoint at the return point of the decryption method and dump the resulting plaintext
4. Common pattern: AES-256-CBC with Key==IV (Codegate 2013 pattern; see reverse-engineering/tools.md .NET section)
```

Refer to `references/sharp-tools.md` for specific configuration structures used by red team tools.

## Boundaries with Reverse Engineering

- **IL2CPP / NativeAOT** → Compiled to native code, no CLR metadata → Use `reverse-engineering/` (IDA/r2); this skill only handles identification
- **Managed .NET** (standard C# exe/dll, Mono/Unity managed layers, Xamarin) → This skill
- **Hybrid (native loader + .NET payload)** → The loader part goes to `reverse-engineering/`; after dumping the .NET payload, switch to this skill

## Artifact Checklist for Landing

For each .NET reverse engineering task, it is recommended to produce:
- `target-original.exe` (original sample, untouched)
- `target-clean.exe` (deobfuscated by de4dot)
- `notes.md` (identified obfuscator, decryption token, key method addresses, configs/C2/keys)
- `target-patched.exe` (patched version, if needed)
- `il-diff.txt` (IL comparison before and after patching, if performing a patch)
