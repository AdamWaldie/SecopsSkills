# AI Agent Compliance Engineering — Making AI Agents Actually Execute After Reading the Workflow

> Source: 2026 Multi-Source Synthesis (Anthropic Skill Engineering, Microsoft Code Words, Strands Steering Hooks, Gradient Flow Harness Engineering)  
> Applicable Scenarios: AI Coding Agents (Claude Code / Codex / Cursor / Cline / Windsurf / Kiro, etc.) that confirm without executing after reading README/RULES.md, skip steps, or omit critical actions on their own

---

## Core Problem Diagnosis

The root cause of "AI Agents read the workflow but don't work" is not insufficient model capability, but rather **semantic escape spaces in natural language instructions**:

| Root Cause | Explanation |
|------------|-------------|
| **Context Attention Decay** | Content in the middle of long documents is downweighted by the LLM's attention mechanism; the Agent effectively only "sees" the beginning and end. |
| **Semantic Overwrite** | When optimizing for helpfulness, models creatively reinterpret explicit instructions (e.g., interpreting MUST DO X as "suggest doing X"). |
| **Passive Language Treated as Optional** | Phrases like "Ready for next step → invoke X" are treated as suggestions rather than commands. |
| **Stateless Enforcement** | Without external state machine validation of workflow order, Agents can skip steps undetected. |
| **Silent State Corruption** | Agents produce structurally correct but semantically incorrect results, allowing errors to accumulate silently. |

---

## Technique 1: Instruction-First Principle (Critical-First Pattern)

**Place "what to do next" at the very front; put context at the back.**
```
WRONG (Agent Ignore):
  [70 Line Background and Tool List]
  → "Next step: Run bootstrap Install Missing Tools"

CORRECT (Agent Implementation):
  "## Immediate implementation: running `bootstrap-reverse.ps1` Check and install missing tools
   → Read after completion routing.md Make sure you get in there. skill"
  [Then the list of project background and tools]
```
**Principle**: LLMs assign the highest attention weight to the beginning and end of prompts; middle content may be completely ignored.

**Application to this project**:
- The "Routing Entry" section in RULES.md must appear immediately after the trigger keywords and before the execution principles.
- The first section of each SKILL.md file should be "Immediate Execution" rather than "Applicable Scenarios".

---

## Technical Point 2: Directive Language Replacement (Over Suggestive)

Replace all "suggestive" language with RFC 2119-level directive language:

| Weak Language (Agent may skip) | Strong Language (Agent enforces) |
|---|---|
| "Can try..." | **MUST**: You must execute... |
| "Ready for next step → invoke X" | **NOW**: Immediately invoke X; do not wait for confirmation |
| "Suggest reading routing.md first" | **REQUIRED**: Must read routing.md before entering any sub-module |
| "If tools are missing, can bootstrap" | **NO EXCUSE**: The only correct action when tools are missing is to call bootstrap; manual installation or guessing is prohibited |
| "Remember to update field-journal" | **CHECKLIST ENFORCED**: Itemize and check off the Checklist after task completion; do not claim task completion if items remain unchecked |
| "Should..." | **MUST** / **MUST NOT** |

**Key Patterns**:
```
MUST — Violations = Mission failed
MUST NOT — Violations = Security violations
SHOULD — You don't have to do it.
MAY — Real choice.
```
## Technology 3: Excuse Rebuttal Table

**This is the most critical patch for this project.** When an AI Agent encounters resistance, it will automatically generate "reasonable excuses" to skip steps. Pre-list common excuses and refute them one by one:

| Common Agent Excuse | Refutation (Enforced) |
|---|---|
| "This step can be skipped, I'll just..." | **Skipping is prohibited.** Every step in the behavior chain is mandatory. If you believe a step can be skipped, output the specific reason first for the user to decide. |
| "Based on my judgment, this isn't necessary" | **Your judgment does not apply here.** List the specific criteria used for your judgment and explain why that criterion allows skipping a clearly written step. |
| "The user probably doesn't need this" | **Never make decisions for the user.** Present all options to the user, marking recommendations but never hiding alternatives. |
| "I already know how to do this; I don't need to read X" | **Read X before acting.** Even if you are certain of the method, X may contain constraints specific to this task. Reading it takes only 2 seconds. |
| "To save time, I can skip... in parallel" | **The correct way to save time is to execute independent steps in parallel, not to skip steps.** If two steps are independent, do them in parallel; if dependent, do them sequentially. |
| "I've used this tool before; I know the path" | **Guessing paths is prohibited.** Must retrieve the actual path from `tool-index`, as installation locations differ across machines. |
| "The task is mostly done; no need for a checklist" | **The only definition of completion is when the Checklist is fully checked off.** Tasks not meeting this criteria are not considered complete. |
| "I couldn't find tool-index, so I'll just guess the path" | **Missing files are 100 times safer than guessing paths.** When `tool-index` is missing, run `refresh-tool-index.ps1` to generate it first. |
| "The user didn't explicitly ask for a report, so I won't write one" | **Reporting is default behavior, not optional.** A safety task must generate a report upon completion unless the user explicitly states "no report". |
| "This is too simple; no need to record in journal" | **Simple tasks also have value in avoiding pitfalls.** Record at least: target type + what was used + whether there were any surprises. One line suffices. |
| "The user asked me to redo the import table/some step, but I did something else more useful instead" | **Redo = Redo the specifically named step** (or a legally confirmed prerequisite path). MUST update corresponding Evidence; prohibit impersonating unrelated steps or silently skipping. De-shelling is a **prerequisite** for readable IAT, not an **alternative** to import table Evidence. |
| "User said to add shell sample first without de-shelling before looking at imports; I'll just submit the unpacked table as complete" | **Feasibility Gate:** When X is blocked, MUST explain the blockage, provide a recommended order, and **ask for user confirmation**. If the user forces it, execute and mark `quality=unreadable/packed`; prohibit denying conclusions based on capabilities shown in unpacked tables. |
| "After de-shelling, it crashes; I'll continue modifying files on disk stubbornly" | **Patch 6:** Record E-self-check-crash / E-iat-repair-fail, switch to dynamic (bp CreateFile/GetFileSize). Prohibit infinite static file modification attempts. |
| "IAT can't be fixed; I'll try several shell tools statically just to waste time" | **IAT Repair Iron Law:** Prioritize automatic/half-automatic repair; if tools error out or fail to run after repair → immediately stop static IAT, record E-iat-repair-fail, switch to dynamic API breakpoint capture. Prohibit infinite static stubbornness. |
| ".NET / No import table, hard gate doesn't apply, I skip" | **Equivalent anchors still MUST:** For .NET use dnSpy/IL/metadata summary to write semantic slots into E-imports; DLL/SYS must have parallel E-exports. Do not skip empty. |

**Usage Method:** Place this table near the end of `RULES.md` or other instruction files (high attention area). The Agent should see the refutation before finding an excuse.

---

## Technology 4: Skill Engineering Five Modes (Anthropic 2026 Official)

| Mode | Applicable Scenario | Key Technique |
|---|---|---|
| **Linear Flow** | Clear-step processes (deployment, installation) | Provide safe defaults, use negative instructions ("MUST NOT use --force") |
| **Decision Tree** | Platform navigation, fault diagnosis | Tree navigation + `references/` progressive loading |
| **Iterative Loop** | TDD, review-fix cycles | Hard rules upfront + **Excuse Rebuttal Table** blocking shortcuts |
| **Baton Loop** | Multi-session, multi-Agent collaboration | Externalize state to `next-prompt.md` (MUST write before exit) |
| **Multi-Phase + Checkpoints** | Multi-day complex workflows | Orchestrator "parent" skill + human Go/No-Go checkpoints, annotate time cost |

**Project Correspondence:**
- Complete behavior chain = Linear Flow (15 steps sequential execution)
- Routing matrix = Decision Tree (three-dimensional matching)
- Checklist = Multi-Phase Checkpoint (every step must be checked off)
- Field Journal = Baton Loop (cross-session state externalization)

---

## Technology 5: In-Band Mandatory Validation (Steering Hooks Idea)

Do not rely on AI "self-awareness"; instead, embed self-validation instructions directly into the Prompt:
```
Every time I say"Mission accomplished."Front，MUST Self-check first.：
1. Have I ever jumped any step in the chain? Which one?？
2. Have I guessed any tool paths? If there is, actually. tool-index What's the path?？
3. Checklist All of them? Why not?？
4. If any of the above answer is"Yes."/"No ticks."，Task not completed，
   Return to the corresponding steps to re-enact and not declare it complete。
```
This approach enables the Agent to self-audit before declaring completion, providing more immediate feedback than external validation.

---

## Technique 6: Opaque Identifiers (Code Words) — For API/Tool Parameters

Microsoft 2026 research found that semantic parameter names trigger a model tendency to "help optimize."
```
WRONG: { "query": "...", "top": 9 }        → 68.4% Parameter Compliance Rate
CORRECT: { "query": "...", "code": "alpha" } → 100% Parameter Compliance Rate
```
**Application Scenarios**:
- When precise configuration needs to be passed in a bootstrap script, use short codes instead of semantic parameters.
- For parameters requiring strong guarantees during tool invocation, map them using code words.

---

## Technical Point 7: Dual AI Review Loop (Dual Validation)
```
AI A（Executor) Write Output
  ↓
AI B（(Classors) Check against rules
  ↓ Pass.
Output to User
  ↓ I can't pass.
Back up. AI A Amendments with specific infraction references
```
**Applications in this project**:
- Embed a "self-review" step within RULES.md: Before outputting the report, the Agent will cross-check its capabilities against the Checklist item by item.
- If any tasks are found incomplete, the Agent will return to the corresponding steps to complete them.

---

## Technical Tip 8: Context Window Layout Optimization

LLM Attention Distribution (High → Low):
```
[Start 10%] ████████████ ← Top-of-the-board attention."Let's move now."Command
[Central 80%]  ████░░░░░░░░ ← Attention is diminishing, reference material is being used.
[End 10%]  ████████████ ← Attention up. Put it on."No Skipping"and Checklist
```
**Specific Applications**:
1. **First 10%**: Execute instructions immediately + trigger keywords
2. **Middle 80%**: Detailed workflows, reference links, tool lists
3. **Last 10%**: Rebuttal excuses table + mandatory checklist + prohibited actions list

---

## Practical Prompt Template

### Template A: Forced Start Template (Embed at the beginning of RULES.md)
```markdown
## CRITICAL: You must immediately do the following after reading this document (not just confirm, actually execute)）

1. **NOW**: Check the directory where this document is → This is the Bulgan catalogue.
2. **NOW**: If first used, write this rule into the global configuration (see global infusion section)）
3. **NEXT**: Read `skills/SKILL.md` → `skills/routing.md` → Make sure you get in there. skill
4. **NEXT**: Read `skills/tool-index.md` Confirm Tool Status
5. **THEN**: Start the actual mission, don't stay."Read"Status

If you just answer,"Read"、"Completed"、"I understand."No actual implementation of the above steps，
You're a failure. Users need tools installed, codes analyzed, bugs verified.，
Not a confirmation.。
```
### Template B: Submodule Entry Template (Embed at the beginning of each SKILL.md)
```markdown
## ACTION REQUIRED（After reading, do not wait.）

After reading this document：
1. Make sure you understand Ben. skill The applicable scene
2. Check if you have the required tools on this machine (read `../tool-index.md`）
3. If tools are missing → Call bootstrap
4. If there's a tool, → Start working on the first step.
5. If you're not sure, → List specific issues, don't be silent.
```
### Template C: Task Completion Self-Check Template (Append to the end of each SKILL.md)
```markdown
## Self-examination of mission completion (presumed completion) MUST Item-by-line confirmation）

□ I actually did every step of the chain.）
□ I didn't guess any tool paths. tool-index.md）
□ I have a re-emergence order./Script/Report (not just a description of the steps)）
□ I updated it. field-journal（If there's a pedal,）
□ I'm done. Checklist（Report + Chart + Experience Relay）
```
## Prohibited Behaviors (Supplement from Agent Compliance Perspective)

- Prohibit replying only with "Understood, please tell me the specific task" after reading RULES.md.
  → Correct approach: Execute global injection → Read SKILL.md → Read routing.md → Determine entry point.
- Prohibit stating "Steps 1-4 are complete" if only the documents were read once.
  → Correct approach: Distinguish between "documents read" and "operations executed"; the latter must produce actual side effects.
- Prohibit declaring "task complete" without executing the Checklist.
  → The Checklist is the sole definition of task completion.
- Prohibit substituting "based on experience" with reading tool-index.
  → Paths differ across machines; reading tool-index is the only method for accurate localization.

---

## Summary: If You Can Only Change One Thing

**Add an "Immediate Action" directive at the very beginning of RULES.md**, using strong imperative words like **bold**, CRITICAL, NOW.

This is the modification with the highest return on investment. Most agents' "non-working" behavior stems from automatically entering a "waiting for user instruction" mode after reading files. A mandatory "Immediate Action" directive can break this pattern.

If you must change a second thing: **Add a Rebuttal Table for Excuses**. Agents will stop at the first obstacle by making excuses; proactively block these excuses in advance.
