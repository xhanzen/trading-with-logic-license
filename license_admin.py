#!/usr/bin/env python3
"""Local admin tool for the Trading with Logic GitHub-only license registry.

The public JSON stores only SHA-256 activation hashes, never raw license keys
or MT5 account/server identifiers.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import secrets
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

REGISTRY = Path(__file__).with_name("licenses.json")
PRODUCT = "TWL_PRO"


def now_utc() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def iso_utc(value: datetime) -> str:
    return value.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def normalize_identity(login: str, server: str) -> tuple[str, str]:
    login = login.strip()
    server = server.strip()
    if not login.isdigit():
        raise ValueError("MT5 login must contain digits only.")
    if not server:
        raise ValueError("MT5 server cannot be empty.")
    return login, server


def activation_hash(key: str, login: str, server: str) -> str:
    login, server = normalize_identity(login, server)
    payload = f"{key.strip().upper()}|{login}|{server}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def load_registry() -> dict[str, Any]:
    if not REGISTRY.exists():
        return {"schema_version": 1, "product": PRODUCT, "records": []}
    try:
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Cannot read {REGISTRY.name}: {exc}") from exc
    if (
        data.get("schema_version") != 1
        or data.get("product") != PRODUCT
        or not isinstance(data.get("records"), list)
    ):
        raise RuntimeError("Invalid registry schema; back up the file before editing.")
    return data


def save_registry(data: dict[str, Any]) -> None:
    temp = REGISTRY.with_suffix(".json.tmp")
    temp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    temp.replace(REGISTRY)


def find_record(data: dict[str, Any], key: str, login: str, server: str) -> dict[str, Any]:
    digest = activation_hash(key, login, server)
    for record in data["records"]:
        if secrets.compare_digest(str(record.get("activation_hash", "")), digest):
            return record
    raise ValueError("No matching license key + MT5 login + server found.")


def cmd_add(args: argparse.Namespace) -> None:
    login, server = normalize_identity(args.login, args.server)
    if args.days <= 0:
        raise ValueError("--days must be greater than zero.")
    key = "TWL-" + secrets.token_hex(32).upper()
    digest = activation_hash(key, login, server)
    data = load_registry()
    if any(r.get("activation_hash") == digest for r in data["records"]):
        raise RuntimeError("Duplicate activation hash detected.")
    expiry = iso_utc(now_utc() + timedelta(days=args.days))
    data["records"].append({
        "activation_hash": digest,
        "status": "active",
        "expires_utc": expiry,
    })
    save_registry(data)
    print("LICENSE CREATED")
    print("Copy this key now; it is not stored in the public registry:")
    print(key)
    print(f"MT5 login: {login}")
    print(f"MT5 server: {server}")
    print(f"Expires UTC: {expiry}")
    print("Next: commit and push the updated licenses.json to GitHub.")


def cmd_extend(args: argparse.Namespace) -> None:
    if args.days <= 0:
        raise ValueError("--days must be greater than zero.")
    data = load_registry()
    record = find_record(data, args.key, args.login, args.server)
    current = datetime.fromisoformat(str(record["expires_utc"]).replace("Z", "+00:00"))
    record["expires_utc"] = iso_utc(max(current, now_utc()) + timedelta(days=args.days))
    record["status"] = "active"
    save_registry(data)
    print(f"License extended. New expiry UTC: {record['expires_utc']}")
    print("Commit and push the updated licenses.json to GitHub.")


def cmd_revoke(args: argparse.Namespace) -> None:
    data = load_registry()
    record = find_record(data, args.key, args.login, args.server)
    record["status"] = "revoked"
    save_registry(data)
    print("License revoked. Commit and push the updated licenses.json to GitHub.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage TWL_PRO GitHub license records.")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Create a license bound to one MT5 login and server.")
    add.add_argument("--login", required=True)
    add.add_argument("--server", required=True)
    add.add_argument("--days", type=int, required=True)
    add.set_defaults(func=cmd_add)

    extend = sub.add_parser("extend", help="Extend an existing license.")
    extend.add_argument("--key", required=True)
    extend.add_argument("--login", required=True)
    extend.add_argument("--server", required=True)
    extend.add_argument("--days", type=int, required=True)
    extend.set_defaults(func=cmd_extend)

    revoke = sub.add_parser("revoke", help="Revoke an existing license.")
    revoke.add_argument("--key", required=True)
    revoke.add_argument("--login", required=True)
    revoke.add_argument("--server", required=True)
    revoke.set_defaults(func=cmd_revoke)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.func(args)
        return 0
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
