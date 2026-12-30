---
name: secops-skills
description: Find and use one of the cybersecurity skills in this SecopsSkills repository. Use when a security task needs a focused workflow from the collection. Select the narrowest matching skill and read its full instructions and any needed references before acting. Do not use for unrelated tasks.
author: Adam Waldie
---

# SecopsSkills catalog

Use the repository's `index.json` to find a skill by name, description, or tags. The skill files are under `skills/<name>/SKILL.md` at the repository root.

1. Identify the user's task and search `index.json` for a small set of candidates. Run `python tools/local_models.py list --query "<terms>"` from the repository root if Python is available.
2. Choose the narrowest skill that fits. Read its entire `SKILL.md`, including its scope limits and safeguards. If the task crosses areas, read only the additional skills needed.
3. Read a referenced file or script only when the selected skill calls for it. Resolve relative paths from that skill's folder.
4. Follow the selected skill within the user's request and your active instructions. Check required tools and permissions before any live action. Do not claim to have run a tool or checked a system unless you did.
5. If no skill fits, say so and handle the task normally.

Keep discovery selective: loading all 976 full skill files at once exceeds practical context limits.
