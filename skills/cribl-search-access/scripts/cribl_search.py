#!/usr/bin/env python3
"""Read-only Cribl Search client.

Mints a bearer token from CRIBL_CLIENT_ID / CRIBL_CLIENT_SECRET (cached in
CRIBL_BEARER if set), submits a Search job, polls it, pages the results and
prints them as NDJSON on stdout. Job status goes to stderr.

Usage:
  cribl_search.py 'dataset="Okta_Logs_Lake" | limit 10' --earliest=-24h --latest=now
  cribl_search.py '<query>' --earliest=1792596681 --latest=1792600281   # epoch seconds

Relative times must use the --earliest=-24h form; "--earliest -24h" is read
as a new flag by argparse. Prefer absolute epoch seconds for anything you will
cite: a relative window moves between runs, so counts will not reproduce.

Env: CRIBL_BASE (https://<workspace>-<org>.cribl.cloud), CRIBL_CLIENT_ID,
CRIBL_CLIENT_SECRET, optional CRIBL_BEARER, optional CRIBL_SEARCH_GROUP.
Only POSTs a search job and GETs its status/results. Never changes config.
"""
import argparse, json, os, sys, time, urllib.request, urllib.error

BASE = os.environ["CRIBL_BASE"].rstrip("/")
GROUP = os.environ.get("CRIBL_SEARCH_GROUP", "default_search")


def token():
    t = os.environ.get("CRIBL_BEARER")
    if t:
        return t
    body = json.dumps({
        "grant_type": "client_credentials",
        "client_id": os.environ["CRIBL_CLIENT_ID"],
        "client_secret": os.environ["CRIBL_CLIENT_SECRET"],
        "audience": "https://api.cribl.cloud",
    }).encode()
    r = urllib.request.Request("https://login.cribl.cloud/oauth/token", body,
                               {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=30) as x:
        return json.load(x)["access_token"]


TOK = None


def call(method, path, body=None, raw=False):
    global TOK
    TOK = TOK or token()
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(f"{BASE}/api/v1/m/{GROUP}{path}", data, method=method,
                               headers={"Authorization": f"Bearer {TOK}",
                                        "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=120) as x:
            txt = x.read().decode()
    except urllib.error.HTTPError as e:
        msg = e.read().decode()[:500]
        if "disallowed by permissions" in msg:
            sys.exit(f"HTTP {e.code}: credential cannot read this dataset. This is an "
                     f"access problem, not a query error and not an empty result. {msg}")
        if e.code == 401:
            sys.exit("HTTP 401: token missing or expired (24h lifetime). Unset "
                     "CRIBL_BEARER and rerun to mint a new one.")
        sys.exit(f"HTTP {e.code} {method} {path}: {msg}")
    return txt if raw else json.loads(txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--earliest", default="-1h")
    ap.add_argument("--latest", default="now")
    ap.add_argument("--max", type=int, default=50000, help="max rows to page back")
    ap.add_argument("--page", type=int, default=1000)
    ap.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()

    job = call("POST", "/search/jobs", {"query": a.query, "earliest": a.earliest,
                                         "latest": a.latest})
    jid = job["items"][0]["id"]
    print(f"job {jid}", file=sys.stderr)
    t0 = time.time()
    while True:
        st = call("GET", f"/search/jobs/{jid}/status")["items"][0]
        if st.get("status") in ("completed", "failed", "canceled"):
            break
        if time.time() - t0 > a.timeout:
            call("PATCH", f"/search/jobs/{jid}/cancel")
            sys.exit(f"timeout after {a.timeout}s, job cancelled")
        time.sleep(2)
    print("status " + json.dumps({k: st.get(k) for k in
          ("status", "timeCreated", "timeCompleted", "error", "cpuMetrics", "stages")
          if k in st}, default=str)[:800], file=sys.stderr)
    if st.get("status") != "completed":
        sys.exit(1)

    off = n = 0
    while off < a.max:
        txt = call("GET", f"/search/jobs/{jid}/results?offset={off}&limit={a.page}", raw=True)
        lines = [l for l in txt.splitlines() if l.strip()]
        if not lines:
            break
        head = json.loads(lines[0])
        rows = lines[1:] if "totalEventCount" in head or "isFinished" in head else lines
        if off == 0 and rows is not lines:
            print("meta " + json.dumps(head)[:500], file=sys.stderr)
        for l in rows:
            print(l)
        n += len(rows)
        off += a.page
        if len(rows) < a.page:
            break
    print(f"rows {n}", file=sys.stderr)


if __name__ == "__main__":
    main()
