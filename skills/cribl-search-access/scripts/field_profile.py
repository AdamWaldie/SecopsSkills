#!/usr/bin/env python3
"""Field population profile for NDJSON search results.

Reads NDJSON on stdin (the output of cribl_search.py) and prints, per field,
how many rows carry a non-empty value, plus a few example values. Nested
objects are flattened with dots. Use it on a sample of a dataset before
trusting any field: a field that exists in the schema but is empty in the
data reads exactly like "no activity".

  cribl_search.py 'dataset="CloudTrail" | limit 500' --earliest=-24h | field_profile.py
"""
import json, sys
from collections import Counter, defaultdict


def flat(d, p=""):
    for k, v in d.items():
        key = f"{p}{k}"
        if isinstance(v, dict) and v:
            yield from flat(v, key + ".")
        else:
            yield key, v


def empty(v):
    return v is None or v == "" or v == [] or v == {}


rows = 0
filled = Counter()
seen = Counter()
examples = defaultdict(list)
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        r = json.loads(line)
    except ValueError:
        continue
    rows += 1
    for k, v in flat(r):
        seen[k] += 1
        if not empty(v):
            filled[k] += 1
            s = json.dumps(v)[:60] if not isinstance(v, str) else v[:60]
            if len(examples[k]) < 3 and s not in examples[k]:
                examples[k].append(s)

print(f"rows {rows}")
for k in sorted(seen, key=lambda k: (-filled[k], k)):
    pct = 100 * filled[k] / rows if rows else 0
    print(f"{pct:6.1f}%  {k:<45} {' | '.join(examples[k])}")
