#!/usr/bin/env python3
"""Copy selected SecopsSkills folders into a Codex skill discovery directory."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


def skill_names() -> list[str]:
    return sorted(p.name for p in SKILLS.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())


def target_root(args: argparse.Namespace) -> Path:
    if args.project is not None:
        project = Path(args.project).expanduser().resolve()
        if not project.is_dir():
            raise ValueError(f"Project directory does not exist: {project}")
        return project / ".agents" / "skills"
    if args.user:
        return Path.home() / ".agents" / "skills"
    raise ValueError("Choose --project PATH or --user")


def install(names: list[str], destination: Path, dry_run: bool) -> None:
    for name in names:
        target = destination / name
        if target.exists() or target.is_symlink():
            raise ValueError(f"Skill already exists: {target}")
    for name in names:
        source = SKILLS / name
        target = destination / name
        print(f"{source} -> {target}")
        if not dry_run:
            destination.mkdir(parents=True, exist_ok=True)
            shutil.copytree(source, target, symlinks=False)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--project", metavar="PATH", help="Install in PATH/.agents/skills")
    scope.add_argument("--user", action="store_true", help="Install in ~/.agents/skills")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--skill", action="append", metavar="NAME", help="Skill name; repeat for several")
    selection.add_argument("--all", action="store_true", help="Install all skills (may exceed Codex's discovery budget)")
    selection.add_argument("--list", action="store_true", help="Print available skill names")
    parser.add_argument("--dry-run", action="store_true", help="Show copies without writing")
    args = parser.parse_args(argv)
    available = skill_names()
    if args.list:
        print("\n".join(available))
        return 0
    if not args.skill and not args.all:
        parser.error("Choose --skill NAME, --all, or --list")
    names = available if args.all else list(dict.fromkeys(args.skill))
    missing = [name for name in names if name not in available]
    if missing:
        parser.error("Unknown skill(s): " + ", ".join(missing))
    try:
        install(names, target_root(args), args.dry_run)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
