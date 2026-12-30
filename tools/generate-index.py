#!/usr/bin/env python3
"""Generate the flat skills index from SKILL.md frontmatter."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
INDEX = ROOT / "index.json"

def build():
    entries=[]
    for file in sorted(SKILLS.glob("*/SKILL.md")):
        slug=file.parent.name
        text=file.read_text(encoding="utf-8-sig")
        if not text.startswith("---\n"):
            raise ValueError(f"Missing frontmatter in {file}")
        meta=yaml.safe_load(text.split("---",2)[1])
        if meta.get("name")!=slug or meta.get("author")!="Adam Waldie" or not meta.get("description"):
            raise ValueError(f"Invalid metadata in {file}")
        entries.append({
            "name":slug,
            "description":meta["description"].strip(),
            "domain":meta.get("domain","cybersecurity"),
            "subdomain":meta.get("subdomain",""),
            "tags":[str(tag) for tag in meta.get("tags",[])],
            "author":meta["author"],
            "path":file.parent.relative_to(ROOT).as_posix(),
        })
    if len(entries)!=976 or len({item["name"] for item in entries})!=976:
        raise ValueError(f"Expected 976 unique skills, found {len(entries)}")
    return entries

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    entries=build()
    if args.check:
        existing=json.loads(INDEX.read_text(encoding="utf8"))
        if existing["total_skills"]!=len(entries) or existing["skills"]!=entries:
            raise SystemExit("index.json is out of date")
        print(f"Index current for {len(entries)} skills")
        return
    payload={
        "version":"1.0.0",
        "generated_at":datetime.now(timezone.utc).isoformat(),
        "repository":"https://github.com/AdamWaldie/SecopsSkills",
        "domain":"cybersecurity",
        "total_skills":len(entries),
        "skills":entries,
    }
    INDEX.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(f"Indexed {len(entries)} skills")

if __name__=="__main__":
    main()
