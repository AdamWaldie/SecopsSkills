#!/usr/bin/env python3
"""Discover skills and use them with Ollama or local OpenAI-compatible chat APIs."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
INDEX = ROOT / "index.json"


def entries() -> list[dict]:
    data = json.loads(INDEX.read_text(encoding="utf-8"))
    return data["skills"]


def search(query: str, limit: int) -> list[dict]:
    terms = [word.casefold() for word in query.split() if word]
    results = []
    for item in entries():
        name = item["name"].casefold()
        description = item["description"].casefold()
        tags = " ".join(str(tag) for tag in (item.get("tags") or [])).casefold()
        score = sum(5 * (term in name) + 2 * (term in tags) + (term in description) for term in terms)
        if not terms or score:
            results.append((score, item))
    results.sort(key=lambda pair: (-pair[0], pair[1]["name"]))
    return [item for _, item in results[:limit]]


def skill_folder(name: str) -> Path:
    if name not in {item["name"] for item in entries()}:
        raise ValueError(f"Unknown skill: {name}")
    folder = (SKILLS / name).resolve()
    if not folder.is_relative_to(SKILLS.resolve()) or not (folder / "SKILL.md").is_file():
        raise ValueError(f"Skill files unavailable: {name}")
    return folder


def skill_text(name: str, includes: list[str]) -> str:
    folder = skill_folder(name)
    parts = [(folder / "SKILL.md").read_text(encoding="utf-8-sig")]
    for relative in includes:
        file = (folder / relative).resolve()
        if not file.is_relative_to(folder) or not file.is_file():
            raise ValueError(f"Reference must be a file inside {name}: {relative}")
        parts.append(f"\n\n# Included file: {relative}\n\n" + file.read_text(encoding="utf-8-sig"))
    return "".join(parts)


def messages(name: str, request: str, includes: list[str]) -> list[dict[str, str]]:
    text = skill_text(name, includes)
    system = (
        "You are using the selected SecopsSkills skill. Follow its complete instructions, "
        "scope limits, and safeguards. Tool and file actions require actual available tools; "
        "never claim to have performed an action you could not perform.\n\n"
        + text
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": request}]


def checked_url(base_url: str, backend: str, allow_remote: bool) -> str:
    parsed = urlsplit(base_url)
    if parsed.scheme != "http" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("Use an http:// chat server URL without credentials or query parameters")
    if not allow_remote and parsed.hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("Only loopback servers are allowed by default; use --allow-remote for your own network server")
    path = parsed.path.rstrip("/")
    if backend == "ollama":
        if path and path != "/api":
            raise ValueError("Ollama URL must end at the host or /api")
        suffix = "/chat" if path == "/api" else "/api/chat"
    else:
        if path and path != "/v1":
            raise ValueError("OpenAI-compatible URL must end at the host or /v1")
        suffix = "/chat/completions" if path == "/v1" else "/v1/chat/completions"
    return base_url.rstrip("/") + suffix


def run_chat(backend: str, base_url: str, model: str, msgs: list[dict[str, str]], allow_remote: bool) -> str:
    url = checked_url(base_url, backend, allow_remote)
    payload = {"model": model, "messages": msgs, "stream": False}
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=180) as response:
            result = json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read(500).decode("utf-8", errors="replace")
        raise RuntimeError(f"Server returned HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Cannot reach local chat server at {url}: {exc.reason}") from exc
    try:
        if backend == "ollama":
            answer = result["message"]["content"]
        else:
            answer = result["choices"][0]["message"]["content"]
        if not isinstance(answer, str):
            raise ValueError("Non-text answer")
        return answer
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise RuntimeError("Chat server returned an unexpected response format") from exc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    listing = sub.add_parser("list", help="Find skills by name, tag, or description")
    listing.add_argument("--query", default="")
    listing.add_argument("--limit", type=int, default=12)
    for command in ("render", "chat"):
        action = sub.add_parser(command, help="Print a prompt" if command == "render" else "Send a prompt to a local model")
        action.add_argument("--skill", required=True)
        action.add_argument("--request", help="User request; reads standard input if omitted")
        action.add_argument("--include", action="append", default=[], metavar="RELATIVE_PATH", help="Include a file from the selected skill folder")
        if command == "chat":
            action.add_argument("--backend", choices=("ollama", "openai"), required=True)
            action.add_argument("--model", required=True)
            action.add_argument("--url", help="Base URL; defaults to Ollama or LM Studio on loopback")
            action.add_argument("--allow-remote", action="store_true", help="Permit a server outside this computer")
    args = parser.parse_args(argv)
    try:
        if args.command == "list":
            if args.limit < 1:
                raise ValueError("--limit must be positive")
            for item in search(args.query, args.limit):
                print(f"{item['name']}: {item['description']}")
            return 0
        user_request = args.request if args.request is not None else sys.stdin.read().strip()
        if not user_request:
            raise ValueError("Provide --request or nonempty standard input")
        msgs = messages(args.skill, user_request, args.include)
        if args.command == "render":
            print(json.dumps(msgs, ensure_ascii=False, indent=2))
            return 0
        base_url = args.url or ("http://127.0.0.1:11434" if args.backend == "ollama" else "http://127.0.0.1:1234/v1")
        print(run_chat(args.backend, base_url, args.model, msgs, args.allow_remote))
        return 0
    except (OSError, UnicodeError, ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
