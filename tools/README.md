# Skill tools

Install `requirements.txt` from the repository root, then run these commands from that root.

- `python tools/validate-skill.py --all` checks every skill's frontmatter and requires `author: Adam Waldie`.
- `python tools/validate-agentskills.py --strict` checks Agent Skills format.
- `python tools/generate-index.py` regenerates `index.json`; add `--check` to verify it.
- `python tools/lint-descriptions.py --all --stats` checks description quality.
- `python tools/detect-collisions.py` reports overlapping skill descriptions and names.
- `python tools/update-contributors.py` updates the optional README contributor section when its markers are present.

The shared frontmatter loader and schema support the validators. The JSON files hold lint and collision baselines.

## Codex and local models

- `python tools/install_codex.py --project PATH --skill NAME` copies a selected skill to `PATH/.agents/skills/` for Codex discovery. `--user` targets the personal skills folder.
- `python tools/local_models.py list --query "terms"` searches the catalog.
- `python tools/local_models.py render --skill NAME --request "task"` prints the complete model messages.
- `python tools/local_models.py chat --backend ollama --model MODEL --skill NAME --request "task"` calls a local Ollama server. Use `--backend openai` for an OpenAI-compatible local server.
- `python tools/test_portability.py` checks the installer and both local API formats with a mock server.
