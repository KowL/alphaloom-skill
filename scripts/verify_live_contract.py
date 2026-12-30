#!/usr/bin/env python3
"""Compare the dated contract snapshot to anonymous public HTTPS discovery."""
import argparse
import json
import sys
from pathlib import Path

from alphaloom_client import DEFAULT_MCP_URL, PROFILES, _endpoint_url, fetch_manifest, mcp_rpc


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url", default=DEFAULT_MCP_URL, help="explicit HTTPS MCP endpoint")
    args = p.parse_args()
    path = Path(__file__).resolve().parents[1] / "configs" / "mcp-contract-v2.json"
    expected = json.loads(path.read_text())
    catalog = {t["name"]: t for t in expected["tools"]}
    for profile in PROFILES:
        url = _endpoint_url(args.url, profile)
        manifest = fetch_manifest(_endpoint_url(url, manifest=True))
        resp = mcp_rpc("tools/list", {}, api_key="", mcp_url=url)
        expected_names = set(expected["profiles"][profile])
        docs = {t["name"]: t for t in manifest["tools"]}
        schemas = {t["name"]: t for t in resp["result"]["tools"]}
        if manifest["toolCount"] != len(expected_names) or set(docs) != expected_names or set(schemas) != expected_names:
            raise ValueError(profile + ": tool names or counts changed")
        for n in expected_names:
            for field in ("category", "profiles", "annotations"):
                if docs[n][field] != catalog[n][field]:
                    raise ValueError(f"{profile}/{n}: manifest {field} changed")
            if schemas[n]["inputSchema"] != catalog[n]["inputSchema"]:
                raise ValueError(f"{profile}/{n}: live schema changed")
        print(f"{profile}: {len(expected_names)} tools, manifest/list/snapshot match")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, RuntimeError) as e:
        print("Contract verification failed:", e, file=sys.stderr)
        sys.exit(1)
