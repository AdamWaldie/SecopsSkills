# SecopsSkills

This repository contains **976 English-language cybersecurity skills**. Browse the [skills](skills/) directory or search [index.json](index.json) by name, description, or tag.

Each skill has a `SKILL.md` file. Supporting scripts, references, and assets remain in their skill folders. The [ZIP archive](Adam-Waldie-SecopsSkills-Repo-Ready-English.zip) contains the same `skills/` tree for download.

## Tooling

Some skills require external products, packages, credentials, or connected data sources. Review their prerequisites and scripts before use. Some references point to companion files that were absent from the supplied archives.

To regenerate the index, install [requirements.txt](requirements.txt) and run `python tools/generate-index.py`. Use `python tools/generate-index.py --check` to verify it.

The archive SHA-256 hash is recorded in [SHA256SUMS.txt](SHA256SUMS.txt).

## Codex

Open Codex from this repository to use the instructions in `AGENTS.md` and the `secops-skills` catalog skill in `.agents/skills/`. Ask for `$secops-skills` and describe the security task, or ask Codex to find a matching skill through `index.json`. The catalog loads a relevant skill's full `SKILL.md` only when needed. This avoids putting all 976 skills in Codex's initial skill list.

To use specific skills in another Codex project, copy them into that project's `.agents/skills/` folder:

```text
python tools/install_codex.py --project PATH_TO_PROJECT --skill agent-security-hardening
python tools/install_codex.py --project PATH_TO_PROJECT --skill agent-security-hardening --skill triaging-security-incident
```

Use `--user` instead of `--project PATH_TO_PROJECT` to install to your personal `~/.agents/skills/` folder. `--list` prints available names and `--dry-run` previews copies. Existing skill folders are never overwritten. Installing all 976 at once can exceed Codex's [skill discovery budget](https://developers.openai.com/codex/skills); select the skills you need. If a newly installed skill does not appear, restart Codex.

To run **Codex itself with a local model**, start Ollama or LM Studio, open a terminal in this repository, and use Codex's [local provider mode](https://learn.chatgpt.com/docs/config-file/config-advanced):

```text
codex --oss --local-provider ollama -m YOUR_MODEL
codex --oss --local-provider lmstudio -m YOUR_MODEL
```

Then invoke `$secops-skills` in Codex or ask it to follow `AGENTS.md`. Use a model with enough context for the selected skill and reliable tool calling.

## Local models

`tools/local_models.py` selects one skill and sends its complete instructions to a local chat server. It supports Ollama and OpenAI-compatible servers such as LM Studio. No model download or cloud account is needed by the script. Start your own server and ensure its model fits the selected skill's context size.

```text
python tools/local_models.py list --query "incident response"
python tools/local_models.py chat --backend ollama --model YOUR_MODEL --skill agent-security-hardening --request "Review this agent design"
python tools/local_models.py chat --backend openai --model YOUR_MODEL --skill agent-security-hardening --request "Review this agent design"
```

Ollama defaults to `http://127.0.0.1:11434`; the OpenAI-compatible backend defaults to `http://127.0.0.1:1234/v1`. Use `--url` for a different local port. To use a model app without an API, `render` prints the system and user messages as JSON for manual input. `--include references/FILE.md` adds a specific file from the chosen skill. The runner loads the full skill without silently shortening it, and it does not run skill scripts or grant the model filesystem or network tools. Use `--allow-remote` only when connecting to a server you control on another machine.
