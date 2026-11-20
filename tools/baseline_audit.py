#!/usr/bin/env python3
"""Baseline manifest generator and git tracked-file asset auditor for Worlds-of-Ultima-for-zh."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_TRACKED_PREFIXES = (
    "upstream/",
    "local/",
    "private/",
    "evidence/",
    "build/",
    "dist/",
)

FORBIDDEN_TRACKED_EXTENSIONS = {
    ".exe", ".com", ".dll", ".lzc", ".lzj", ".sav", ".ovl", ".pdf",
}

FORBIDDEN_TRACKED_EXACT = {
    "config/local.json",
}

UPSTREAM_REF_SHA1 = {
    "se": {
        "SAVAGE/GAME.EXE": "8d6c103d12fbe93d4fc4f4f74ccecbe571bca1a9",
    },
    "md": {
        "MARTIAN/MARTIAN.EXE": "5e0e77776cdfe1222254ae4663c9f252a2271780",
        "MARTIAN/GAME.EXE": "6b6b91fd6291d6d4d7b91615e5b6333c3e2b68a8",
    },
}


def load_local_config() -> dict:
    cfg_path = ROOT / "config" / "local.json"
    if not cfg_path.exists():
        raise FileNotFoundError(
            f"Missing {cfg_path}. Copy config/local.example.json to config/local.json and set paths."
        )
    return json.loads(cfg_path.read_text(encoding="utf-8"))


def hash_file(path: Path) -> dict:
    sha1 = hashlib.sha1()
    sha256 = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            size += len(chunk)
            sha1.update(chunk)
            sha256.update(chunk)
    return {
        "size": size,
        "sha1": sha1.hexdigest(),
        "sha256": sha256.hexdigest(),
    }


def scan_game(game_id: str, gog_dir: Path, subdir: str) -> dict:
    game_dir = gog_dir / subdir
    if not game_dir.exists():
        raise FileNotFoundError(f"Game subdir not found: {game_dir}")

    entries: list[dict] = []
    for p in sorted(game_dir.rglob("*")):
        if p.is_file():
            rel = p.relative_to(gog_dir).as_posix()
            info = hash_file(p)
            info["rel_path"] = rel
            entries.append(info)

    for conf in sorted(gog_dir.glob("dosbox*.conf")):
        if conf.is_file():
            rel = conf.relative_to(gog_dir).as_posix()
            info = hash_file(conf)
            info["rel_path"] = rel
            entries.append(info)

    ref_checks = {}
    for rel_key, expected_sha1 in UPSTREAM_REF_SHA1.get(game_id, {}).items():
        match = next((e for e in entries if e["rel_path"].upper() == rel_key.upper()), None)
        ref_checks[rel_key] = {
            "expected_sha1": expected_sha1,
            "actual_sha1": match["sha1"] if match else None,
            "actual_sha256": match["sha256"] if match else None,
            "size": match["size"] if match else None,
            "matched": (match is not None and match["sha1"] == expected_sha1),
        }

    return {
        "game_id": game_id,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "file_count": len(entries),
        "reference_checks": ref_checks,
        "files": entries,
    }


def cmd_baseline(_args: argparse.Namespace) -> int:
    cfg = load_local_config()
    private_dir = ROOT / "private"
    private_dir.mkdir(parents=True, exist_ok=True)

    summary = {}
    for game_id, cfg_key, subdir in [
        ("se", "gog_se_dir", "SAVAGE"),
        ("md", "gog_md_dir", "MARTIAN"),
    ]:
        manifest = scan_game(game_id, Path(cfg[cfg_key]), subdir)
        out_path = private_dir / f"baseline_{game_id}.json"
        out_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        key_files = {}
        for e in manifest["files"]:
            name = Path(e["rel_path"]).name.upper()
            if name.endswith(".EXE") or name in {"TALK.LZC", "CHUNKS", "OBJLIST", "CONFIG.SE", "CONFIG.MD", "LOOK.LZC", "BOOK.DAT"} or name.endswith(".LZC"):
                key_files[e["rel_path"]] = {
                    "size": e["size"],
                    "sha1": e["sha1"],
                    "sha256": e["sha256"],
                }
        summary[game_id] = {
            "file_count": manifest["file_count"],
            "reference_checks": manifest["reference_checks"],
            "key_files": key_files,
        }

    print(json.dumps(summary, indent=2))
    return 0


def cmd_audit_tracked(_args: argparse.Namespace) -> int:
    proc = subprocess.run(
        ["git", "ls-files"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    tracked = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    violations: list[str] = []

    for rel in tracked:
        norm = rel.replace("\\", "/")
        if norm in FORBIDDEN_TRACKED_EXACT:
            violations.append(f"forbidden exact file: {norm}")
        for pref in FORBIDDEN_TRACKED_PREFIXES:
            if norm.startswith(pref):
                violations.append(f"forbidden directory: {norm}")
        ext = Path(norm).suffix.lower()
        if ext in FORBIDDEN_TRACKED_EXTENSIONS:
            violations.append(f"forbidden extension ({ext}): {norm}")

    if violations:
        print("TRACKED FILE AUDIT FAILED:", file=sys.stderr)
        for v in violations:
            print(f"  - {v}", file=sys.stderr)
        return 1

    print(f"TRACKED FILE AUDIT PASSED ({len(tracked)} tracked files checked).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Baseline manifest & git asset auditor")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("baseline", help="Generate private SHA-1/SHA-256 baseline manifests for SE & MD")
    sub.add_parser("audit-tracked", help="Verify git tracked files do not violate asset policy")
    args = parser.parse_args()
    if args.cmd == "baseline":
        return cmd_baseline(args)
    if args.cmd == "audit-tracked":
        return cmd_audit_tracked(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
