#!/usr/bin/env python3
"""Template CLI tool for an A2A role package.

Usage:
  python tool_template.py --input <path> [--json]
"""
import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="A2A role tool template")
    parser.add_argument("--input", required=True, help="Input file path")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    p = Path(args.input)
    if not p.exists():
        print(f"error: input not found: {p}", file=sys.stderr)
        return 1

    result = {"ok": True, "input": p.as_posix(), "bytes": p.stat().st_size}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"ok: {result['input']} ({result['bytes']} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
