#!/usr/bin/env python3
"""Minimal read-only SentinelOne data lake (SDL) PowerQuery client.

Standard library only. No third-party dependencies.

READ-ONLY BY CONSTRUCTION. This client can only POST a PowerQuery to the
search endpoint. It has no code path that calls an agent-action API, and it
must not be extended to have one.

Wire contract, all five parts of which fail silently if wrong:
  POST {console}/api/powerQuery
  Authorization: Bearer {token}          not "ApiToken", that is the mgmt API
  body.accountIds MUST be present        omitting it returns zero rows, not an error
  body.startTime/endTime are integer ms  an ISO string silently falls back
  results live under "values"            not "data"

Usage:
    export S1_CONSOLE=https://xdr.eu1.sentinelone.net
    export S1_TOKEN=...          # never echo this
    export S1_ACCOUNT_ID=...     # the customer you intend to query

    # human-readable
    python3 sdl_client.py "dataSource.name = 'SentinelOne' | group n = count()" 1

    # JSON to stdout, for aggregating locally
    python3 sdl_client.py "<query>" 7 --json > out.json
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request

DEFAULT_TIMEOUT = 290
PREVIEW_ROWS = 60


def _require(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        sys.exit(f"error: environment variable {name} is not set")
    return value


def run_query(query: str, days: float = 1.0, timeout: int = DEFAULT_TIMEOUT) -> dict | None:
    """Execute one PowerQuery. Returns the parsed response envelope, or None."""
    console = os.environ.get("S1_CONSOLE", "https://xdr.eu1.sentinelone.net").rstrip("/")
    token = _require("S1_TOKEN")
    account_id = _require("S1_ACCOUNT_ID")

    now_ms = int(time.time() * 1000)
    body = {
        "query": query,
        "startTime": now_ms - int(days * 86400 * 1000),
        "endTime": now_ms,
        "priority": "low",
        # Scope is mandatory. The console is multi-tenant; without this you may
        # query another customer's data, and the API will not warn you.
        "accountIds": [account_id],
        "tenant": False,
    }

    request = urllib.request.Request(
        f"{console}/api/powerQuery",
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as exc:
        detail = exc.read()[:400].decode(errors="replace")
        sys.stderr.write(f"HTTP {exc.code}: {detail}\n")
    except Exception as exc:                      # noqa: BLE001 - surface anything
        sys.stderr.write(f"request failed: {exc}\n")
    return None


def summarise(envelope: dict) -> None:
    """Print status, row count and omittedEvents to stderr, then a row preview."""
    columns = [c.get("name") for c in envelope.get("columns", [])]
    rows = envelope.get("values", envelope.get("data", []))
    omitted = envelope.get("omittedEvents")

    sys.stderr.write(
        f"status={envelope.get('status')} rows={len(rows)} "
        f"omitted={omitted} matching={envelope.get('matchingEvents')}\n"
    )
    if omitted:
        sys.stderr.write(
            "WARNING: omittedEvents is non-zero. The platform dropped events "
            "from this answer and the result is incomplete.\n"
        )

    print(f"cols={columns}")
    for row in rows[:PREVIEW_ROWS]:
        print("   ", row)
    if len(rows) > PREVIEW_ROWS:
        print(f"    ... {len(rows) - PREVIEW_ROWS} more (use --json for all rows)")


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)

    query = sys.argv[1]
    days = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    as_json = "--json" in sys.argv

    envelope = run_query(query, days)
    if envelope is None:
        sys.exit(1)

    if as_json:
        columns = [c.get("name") for c in envelope.get("columns", [])]
        rows = envelope.get("values", envelope.get("data", []))
        sys.stderr.write(
            f"status={envelope.get('status')} rows={len(rows)} "
            f"omitted={envelope.get('omittedEvents')}\n"
        )
        json.dump({"cols": columns, "rows": rows}, sys.stdout)
    else:
        summarise(envelope)


if __name__ == "__main__":
    main()
