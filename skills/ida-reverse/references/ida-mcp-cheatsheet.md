# IDA Pro MCP Tools Quick Reference

> The `ida-pro-mcp` 2.x tools are categorized by function, including common parameters and typical usage examples.  
> Server name: `idapro`, tool prefix: `idapro_*`, runs in HTTP mode. The number of tools varies by version (approximately 66, including `py_eval`).

---

## Startup and Session Management

### Server Startup
```powershell
# Start MCP HTTP Servers (backstage silence; health rules) OK:<n>:reuse）
powershell -File "scripts/start.ps1"
# Output OK:<Number of tools> Ready (Occupational) 66，Ham py_eval）

# Open Target File (Wide Through) schema Verify）
powershell -File "scripts/open.ps1" -Path "C:\target.exe"
# Output OK:filename:session_id

# Big document/GUI Process proposal timed out.
powershell -File "scripts/open.ps1" -Path "C:\big.exe" -TimeoutSeconds 600

# Skip Autoanalyze (Quick Open)）
powershell -File "scripts/open.ps1" -Path "C:\huge.sys" -NoAutoAnalysis
```
### Session Tools

| Tool | Purpose | Example |
|------|------|---------|
| `idapro_idb_list()` / HTTP `idb_list` | List all sessions | — |
| `idapro_idb_open()` / HTTP `idb_open` | Open a database (prefer using `open.ps1`) | Use scripts for large files |
| `idapro_idb_save(path)` / HTTP `idb_save` | Save the database | Save analysis progress |
| `idapro_idb_current()` | The currently bound session (if available in version) | — |
| `idapro_idb_switch(session_id)` | Switch sessions | When comparing multiple files |
| `idapro_idb_close(session_id)` | Close a session | To release resources |
| `idapro_server_health()` | Check server health | — |
| `idapro_server_warmup()` | Warm up subsystems | Before first use |

---

## Step 1: Global Overview

### survey_binary — Quick Overview
```
idapro_survey_binary(detail_level="minimal")
```
Return:
- Architecture (x86/x64/ARM/MIPS)
- Entry point
- Total function count
- String statistics
- Segment information
- Import classification (encryption/network/file I/O/registry)
- High xref hot functions

**detail_level options**:
- `"minimal"` — Quick overview (recommended default)
- `"standard"` — Includes more details
- `"full"` — Complete information

### Function list
```
# List all functions (page break)）
idapro_list_funcs(queries=[{"offset": 0, "limit": 50}])

# Filter by Name
idapro_list_funcs(queries=[{"filter": "crypt", "offset": 0, "limit": 20}])
idapro_list_funcs(queries=[{"filter": "main", "offset": 0, "limit": 10}])
```
### Unified Query
```
# Query Import Functions
idapro_entity_query(kind="imports", filter="Create")

# Query String
idapro_entity_query(kind="strings", filter="http")

# Query all naming symbols
idapro_entity_query(kind="names", filter="")
```
## Decompilation and Disassembly

### Decompilation (Pseudocode)
```
# By Function Name
idapro_decompile(addr="main")
idapro_decompile(addr="sub_140001000")

# By Address
idapro_decompile(addr="0x140001000")
```
### Disassembly
```
# Default Command Number
idapro_disasm(addr="main")

# Specify the number of commands
idapro_disasm(addr="0x401000", max_instructions=100)
```
### Comprehensive Analysis (Recommended)
```
# One-time acquisition: pseudocode + String + Constant + Caller + Callee + Basic blocks
idapro_analyze_function(addr="main", include_asm=false)

# Include compilation
idapro_analyze_function(addr="sub_401000", include_asm=true)
```
### Function Overview
```
# Batch-Acquiring Function Indicators (size, blocks)、xref Number）
idapro_func_profile(queries=["main", "sub_401000", "sub_402000"])
```
## Cross-References and Call Graphs

### Who References the Target
```
# See who called a function
idapro_xrefs_to(addrs=["sub_401000"])

# See who quoted a string/Data
idapro_xrefs_to(addrs=["0x404000"])

# Batch queries
idapro_xrefs_to(addrs=["CreateFileW", "ReadFile", "WriteFile"])
```
### Advanced xref queries
```
# Specify direction and type
idapro_xref_query(addr="0x401000", direction="to")    # Who quoted me?
idapro_xref_query(addr="0x401000", direction="from")  # Who am I quoting?
```
### List of Called Functions
```
idapro_callees(addrs=["main"])
```
### Call Graph
```
# From main Start, depth. 3
idapro_callgraph(roots=["main"], max_depth=3)

# Multiple Starts
idapro_callgraph(roots=["sub_401000", "sub_402000"], max_depth=2)
```
### Data Flow Tracking
```
# Backtracking: Where does this value come from?
idapro_trace_data_flow(addr="0x401050", direction="backward", max_depth=5)

# Following forward: where does this value go?
idapro_trace_data_flow(addr="0x401050", direction="forward", max_depth=5)
```
## Search

### String Search (Regex)
```
# Search URL
idapro_find_regex(pattern="https?://", limit=20)

# Search File Path
idapro_find_regex(pattern="C:\\\\", limit=20)

# Search for error information
idapro_find_regex(pattern="error|fail|invalid", limit=30)

# Search Key/Passwords Related
idapro_find_regex(pattern="key|password|secret|token", limit=20)
```
### Disassembled Text Search
```
# Search in Anti-Compilation List
idapro_search_text(pattern="call    sub_")
idapro_search_text(pattern="xor     eax, eax")
```
### Byte Pattern Search
```
# Precision bytes
idapro_find_bytes(patterns=["48 8B 05"], limit=10)

# With wildcards
idapro_find_bytes(patterns=["48 89 ?? 24 ??"], limit=10)

# Multiple Modes
idapro_find_bytes(patterns=["CC CC CC CC", "90 90 90 90"], limit=5)
```
### Advanced Search
```
# Search for immediate count
idapro_find(type="immediate", targets=["0xDEADBEEF"])

# Search String Reference
idapro_find(type="string", targets=["password"])
```
## Memory and Data Reading

### Read Raw Bytes
```
idapro_get_bytes(addrs=[{"addr": "0x401000", "size": 64}])
```
### Read String
```
idapro_get_string(addrs=["0x404000", "0x404100"])
```
### Read Integer
```
idapro_get_int(queries=[{"addr": "0x405000", "size": 4}])
```
### Read Global Variables
```
idapro_get_global_value(queries=["g_flag", "g_key_size"])
```
### Read Structs
```
idapro_read_struct(queries=[{"addr": "0x405000", "type": "HEADER"}])
```
### Search Structs
```
idapro_search_structs(filter="FILE")
```
## Modify Operation

### Add Comments
```
# Single Comment
idapro_set_comments(items=[{"addr": "0x401000", "comment": "Decrypt Function Entry"}])

# Batch Comment
idapro_set_comments(items=[
    {"addr": "0x401000", "comment": "XOR Decrypt Cycle"},
    {"addr": "0x401050", "comment": "Key Initialization"},
    {"addr": "0x4010A0", "comment": "Results validation"}
])

# Append Comment (do not overwrite already existing)）
idapro_append_comments(items=[{"addr": "0x401000", "comment": "Supplement: Key length 16"}])
```
### Rename
```
# Rename function
idapro_rename(batch={"func": [
    {"addr": "sub_401000", "name": "decrypt_payload"},
    {"addr": "sub_402000", "name": "verify_license"}
]})

# Rename Global Variables
idapro_rename(batch={"global": [
    {"addr": "0x405000", "name": "g_encryption_key"}
]})

# Rename Local Variables
idapro_rename(batch={"local": [
    {"func": "decrypt_payload", "old": "v1", "name": "plaintext_buf"}
]})
```
### Assembly Patching
```
# NOP Drop the test code.
idapro_patch_asm(items=[{"addr": "0x401050", "asm": "nop"}])

# Modify Jump
idapro_patch_asm(items=[{"addr": "0x401060", "asm": "jmp 0x401080"}])

# Force Return true
idapro_patch_asm(items=[
    {"addr": "0x401000", "asm": "mov eax, 1"},
    {"addr": "0x401005", "asm": "ret"}
])
```
### Patch Byte
```
# Bytes Direct
idapro_patch(patches=[{"addr": "0x401050", "bytes": "9090909090"}])
```
## Type System

### Declaring Structs
```
idapro_declare_type(decls=[{
    "name": "PacketHeader",
    "decl": "struct PacketHeader { uint32_t magic; uint16_t type; uint16_t length; uint8_t data[0]; };"
}])
```
### Application Types
```
# Set a prototype for the function
idapro_set_type(edits=[{
    "addr": "sub_401000",
    "type": "int __fastcall decrypt(void *buf, int size, const char *key)"
}])

# Set Type for Global Variables
idapro_set_type(edits=[{
    "addr": "0x405000",
    "type": "PacketHeader"
}])
```
### Inference Type
```
idapro_infer_types(addrs=["sub_401000", "sub_402000"])
```
### Query/View Types
```
idapro_type_query(queries=["Packet"])
idapro_type_inspect(queries=["PacketHeader"])
```
## Stack Frame Analysis
```
# Inspect the function stack frame
idapro_stack_frame(addrs=["main", "sub_401000"])

# Declaring the stack variable
idapro_declare_stack(items=[{
    "func": "sub_401000",
    "offset": -0x20,
    "name": "local_buf",
    "type": "char [32]"
}])
```
## Signature Generation
```
# Generate unique bytes for addresses
idapro_make_signature(addrs=["0x401000"])

# Generate signature for the whole function
idapro_make_signature_for_function(addrs=["decrypt_payload"])

# Generate signature for a reference to an address code
idapro_find_xref_signatures(addrs=["0x405000"])
```
## Base Conversion
```
# Hexadecimal → Decimal
idapro_int_convert(inputs=["0x401000"])

# Decimal → Hexadecimal
idapro_int_convert(inputs=["4198400"])

# Batch conversion
idapro_int_convert(inputs=["0xDEAD", "0xBEEF", "12345"])
```
> ⚠️ **Always use this tool for base conversions; do not calculate manually!**

---

## Export and Scripts

### Export Functions
```
# JSON Format
idapro_export_funcs(addrs=["main", "sub_401000"], format="json")

# C Header File
idapro_export_funcs(addrs=["main", "sub_401000"], format="c_header")

# Function prototype
idapro_export_funcs(addrs=["main", "sub_401000"], format="prototypes")
```
### Execute Python Scripts
```
# Yes. IDA Implemented in Context Python
idapro_py_eval(code="import idautils; print(list(idautils.Functions())[:10])")

# Can not open message
idapro_py_eval(code="import idc; print(idc.get_segm_name(0x401000))")

# Batch Operations
idapro_py_eval(code="import ida_funcs; f=ida_funcs.get_func(0x401000); print(f.size())")
```
## Typical Analysis Workflow

### Malware Analysis
```text
1. survey_binary → See Import (Network)API? Encryption? Registration form?）
2. find_regex("http|socket|connect") → Find Network Related Strings
3. xrefs_to(Network string address) → Find Reference Functions
4. decompile(Reference Functions) → Look at the logic of communication.
5. trace_data_flow(Encryption Parameters, "backward") → Trace Key Source
6. set_comments + rename → Mark Discovery
```
### Registration Verification Bypass
```text
1. find_regex("serial|license|register|valid") → Find a relevant string
2. xrefs_to(Authentication string) → Position Verification Functions
3. analyze_function(Authentication Functions) → Understand logic
4. callgraph(Authentication Functions, 2) → Watch the call chain.
5. patch_asm(Conditional Jumping Address, "jmp always_pass") → patch
```
### CTF Reverse Engineering
```text
1. survey_binary → Confirm the structure and entrance.
2. decompile("main") → Look at the logic of the Lord.
3. find_regex("flag|correct|wrong") → Let's see.
4. trace_data_flow(Let's see., "backward") → Track input changes
5. Use it. Python Supporting calculations/Decrypt → Got it. flag
```
### Vulnerability Analysis
```text
1. entity_query(kind="imports", filter="strcpy|sprintf|gets") → Find dangerous functions
2. xrefs_to(Hazardous function) → Call point.
3. analyze_function(Function where the call point is called) → Look at the context.
4. stack_frame(Functions) → Resize buffer
5. trace_data_flow(Hazard Parameters, "backward") → Confirm user-controlled
```
## Common Errors and Solutions

| Error | Cause | Solution |
|------|------|----------|
| "No database bound" | File not opened | Run `open.ps1` |
| "Failed to open database" | Old database locked | `open.ps1` automatically downgrades to Temp |
| Schema validation failure | MCP client bug | Use `open.ps1` instead of `idb_open` |
| Tool timeout | Large file analysis in progress | Add `-TimeoutSeconds 600` |
| "ERR:timeout" (start.ps1) | Server startup failure | Check Python/idalib-mcp installation |
| Base conversion error | Manual calculation mistake | Use `idapro_int_convert` |
| Function name not found | Inexact name | Search first using `list_funcs` + filter |
