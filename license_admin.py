#!/usr/bin/env python3
"""Alat admin lokal untuk mengelola lisensi GitHub Trading with Logic.

File JSON publik hanya menyimpan hash aktivasi SHA-256, tidak pernah
menyimpan License Key asli atau identitas akun/server MT5.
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
    """Mengambil waktu saat ini dalam zona UTC."""
    return datetime.now(timezone.utc).replace(microsecond=0)


def iso_utc(value: datetime) -> str:
    """Mengubah waktu menjadi teks ISO-8601 UTC dengan akhiran Z."""
    return value.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def normalize_identity(login: str, server: str) -> tuple[str, str]:
    """Membersihkan dan memeriksa Login serta Server MT5."""
    login = login.strip()
    server = server.strip()
    if not login.isdigit():
        raise ValueError("Login MT5 harus berisi angka saja.")
    if not server:
        raise ValueError("Nama Server MT5 tidak boleh kosong.")
    return login, server


def activation_hash(key: str, login: str, server: str) -> str:
    """Membuat hash SHA-256 dari key, Login MT5, dan nama Server MT5."""
    login, server = normalize_identity(login, server)
    payload = f"{key.strip().upper()}|{login}|{server}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def load_registry() -> dict[str, Any]:
    """Membaca registry lisensi dari file licenses.json."""
    if not REGISTRY.exists():
        return {"schema_version": 1, "product": PRODUCT, "records": []}
    try:
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Tidak bisa membaca {REGISTRY.name}: {exc}") from exc
    if (
        data.get("schema_version") != 1
        or data.get("product") != PRODUCT
        or not isinstance(data.get("records"), list)
    ):
        raise RuntimeError("Format registry tidak sesuai. Cadangkan file sebelum mengeditnya.")
    return data


def save_registry(data: dict[str, Any]) -> None:
    """Menyimpan registry secara aman melalui file sementara."""
    temp = REGISTRY.with_suffix(".json.tmp")
    temp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    temp.replace(REGISTRY)


def find_record(data: dict[str, Any], key: str, login: str, server: str) -> dict[str, Any]:
    """Mencari lisensi berdasarkan key, Login MT5, dan Server MT5."""
    digest = activation_hash(key, login, server)
    for record in data["records"]:
        if secrets.compare_digest(str(record.get("activation_hash", "")), digest):
            return record
    raise ValueError("Lisensi dengan kombinasi License Key, Login MT5, dan Server MT5 tersebut tidak ditemukan.")


def cmd_add(args: argparse.Namespace) -> None:
    """Membuat lisensi baru."""
    login, server = normalize_identity(args.login, args.server)
    if args.days <= 0:
        raise ValueError("Nilai --days harus lebih dari nol.")
    key = "TWL-" + secrets.token_hex(32).upper()
    digest = activation_hash(key, login, server)
    data = load_registry()
    if any(r.get("activation_hash") == digest for r in data["records"]):
        raise RuntimeError("Hash aktivasi duplikat terdeteksi.")
    expiry = iso_utc(now_utc() + timedelta(days=args.days))
    data["records"].append({
        "activation_hash": digest,
        "status": "active",
        "expires_utc": expiry,
    })
    save_registry(data)
    print("LISENSI BERHASIL DIBUAT")
    print("Salin dan simpan License Key ini sekarang. Key asli tidak disimpan di registry publik:")
    print(key)
    print(f"Login MT5: {login}")
    print(f"Server MT5: {server}")
    print(f"Kedaluwarsa (UTC): {expiry}")
    print("Berikutnya: unggah/commit file licenses.json yang sudah diperbarui ke GitHub.")


def cmd_extend(args: argparse.Namespace) -> None:
    """Memperpanjang masa aktif lisensi."""
    if args.days <= 0:
        raise ValueError("Nilai --days harus lebih dari nol.")
    data = load_registry()
    record = find_record(data, args.key, args.login, args.server)
    current = datetime.fromisoformat(str(record["expires_utc"]).replace("Z", "+00:00"))
    record["expires_utc"] = iso_utc(max(current, now_utc()) + timedelta(days=args.days))
    record["status"] = "active"
    save_registry(data)
    print(f"Masa aktif lisensi berhasil diperpanjang. Kedaluwarsa baru (UTC): {record['expires_utc']}")
    print("Unggah/commit file licenses.json yang sudah diperbarui ke GitHub.")


def cmd_revoke(args: argparse.Namespace) -> None:
    """Mencabut lisensi."""
    data = load_registry()
    record = find_record(data, args.key, args.login, args.server)
    record["status"] = "revoked"
    save_registry(data)
    print("Lisensi berhasil dicabut.")
    print("Unggah/commit file licenses.json yang sudah diperbarui ke GitHub.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Alat untuk mengelola lisensi TWL_PRO di GitHub.")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Membuat lisensi baru untuk satu akun dan server MT5.")
    add.add_argument("--login", required=True, help="Nomor Login akun MT5 client.")
    add.add_argument("--server", required=True, help="Nama Server MT5 yang persis sama.")
    add.add_argument("--days", type=int, required=True, help="Masa aktif lisensi dalam jumlah hari.")
    add.set_defaults(func=cmd_add)

    extend = sub.add_parser("extend", help="Memperpanjang masa aktif lisensi yang sudah ada.")
    extend.add_argument("--key", required=True, help="License Key yang akan diperpanjang.")
    extend.add_argument("--login", required=True, help="Nomor Login akun MT5 client.")
    extend.add_argument("--server", required=True, help="Nama Server MT5 yang terikat pada lisensi.")
    extend.add_argument("--days", type=int, required=True, help="Tambahan masa aktif dalam jumlah hari.")
    extend.set_defaults(func=cmd_extend)

    revoke = sub.add_parser("revoke", help="Mencabut atau menonaktifkan lisensi.")
    revoke.add_argument("--key", required=True, help="License Key yang akan dicabut.")
    revoke.add_argument("--login", required=True, help="Nomor Login akun MT5 client.")
    revoke.add_argument("--server", required=True, help="Nama Server MT5 yang terikat pada lisensi.")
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
