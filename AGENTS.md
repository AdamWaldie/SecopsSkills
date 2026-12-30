# SecopsSkills use in Codex

This repository holds a catalog of cybersecurity skills in `skills/`. For a security request, search `index.json` by name, description, or tag and choose the narrowest relevant skill. `python tools/local_models.py list --query "terms"` prints matching entries when run from the repository root.

Read the chosen `skills/<name>/SKILL.md` in full before using it. Preserve its scope limits and safeguards. Read referenced files only as needed, resolving their paths from the selected skill folder. Do not load all 976 skill files into context.

Check that required tools and permissions are available before live actions. Never claim to have executed a command, accessed a system, or verified a result unless you did. If no skill fits, handle the request normally.
