"""Read-only developer validation and schema export commands."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from packages.idp_core.schema import IntentError, json_schema, parse


def main() -> None:
    """Run a bounded command without echoing untrusted file contents."""
    parser = argparse.ArgumentParser(prog="idp")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate", help="Validate developer intent without provisioning")
    validate.add_argument("path", type=Path, nargs="?", default=Path("platform.yaml"))
    sub.add_parser("schema", help="Export the authoritative JSON Schema")
    args = parser.parse_args()
    if args.command == "schema":
        print(json.dumps(json_schema(), indent=2, sort_keys=True))
        return
    try:
        with args.path.open("rb") as stream:
            intent = parse(stream.read(65537))
        print(json.dumps({"valid": True, "service": intent.service, "ttl_hours": intent.ttl_hours}))
    except (OSError, IntentError):
        parser.exit(1, "Invalid or unreadable platform intent; no action performed.\n")


if __name__ == "__main__":
    main()
