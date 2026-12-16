#!/usr/bin/env python3
"""Stamp the Vitalis card with what the live service actually reports, and when.

Run at image build. Reads /health and /openapi.json from the serving host, rewrites every
<span class="vitalis-fact"> and <span class="vitalis-stamp"> in index.html, and exits non-zero if
the host cannot be read.

Why the timestamp: a version written by hand goes stale silently, and a page that was stamped once
and never re-checked looks exactly like a page that was checked this morning. The stamp makes the
difference visible, the same way the HTML preview carries the sha256 of the PDF it came from.
"""
import argparse
import datetime
import json
import re
import sys
import urllib.request

DEFAULT_HOST = "https://vitalis.thinkloop.org"


def fetch(url: str, timeout: int = 20) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "thinkloop-site-build"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("html", help="path to index.html")
    ap.add_argument("--host", default=DEFAULT_HOST)
    args = ap.parse_args()

    try:
        health = fetch(args.host + "/health")
        spec = fetch(args.host + "/openapi.json")
    except Exception as e:  # noqa: BLE001 - the point is to fail the build, loudly
        print(f"STAMP FAILED: could not read {args.host}: {type(e).__name__}: {e}", file=sys.stderr)
        return 1

    version = health.get("version") or spec.get("info", {}).get("version")
    env = health.get("environment", "unknown")
    paths = spec.get("paths", {})
    ops = sum(
        1
        for methods in paths.values()
        for m in methods
        if m.lower() in ("get", "post", "put", "patch", "delete")
    )
    if not version or not ops:
        print("STAMP FAILED: host answered but gave no version or no operations", file=sys.stderr)
        return 1

    now = datetime.datetime.now(datetime.timezone.utc)
    stamp = f"(read from the live service {env} on {now:%d %B %Y at %H:%M} UTC)"

    html = open(args.html, encoding="utf-8").read()
    fact = f"version {version}, {paths.__len__()} routes exposing {ops} operations"

    html, n_fact = re.subn(
        r'<span class="vitalis-fact">.*?</span>', f'<span class="vitalis-fact">{fact}</span>', html
    )
    html, n_stamp = re.subn(
        r'<span class="vitalis-stamp">.*?</span>', f'<span class="vitalis-stamp">{stamp}</span>', html
    )
    if not n_fact or not n_stamp:
        print("STAMP FAILED: markers not found in the html", file=sys.stderr)
        return 1

    open(args.html, "w", encoding="utf-8").write(html)
    print(f"stamped {n_fact} fact span(s), {n_stamp} stamp span(s): {fact} {stamp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
