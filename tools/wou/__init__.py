"""Worlds of Ultima (SE / MD) Traditional Chinese Localization Pipeline CLI (P3+).

Clean-room independent tooling for:
  - extract: Per-game corpus inventory & canonical JSON export (to gitignored private/)
  - lint:    Authority glossary term-drift, token parity, Simplified-char, TTF glyph & schema QA
  - build:   Public ID/hash-only .woupack + bidirectional input_aliases.json + manifest.json
  - report:  Transparent coverage, status, anomaly & authority-glossary baseline reports
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

EXTRACTOR_VERSION = "wou-p3-1.0.0"
ROOT = Path(__file__).resolve().parent.parent.parent

SUPPORTED_EXES = {
    "se": {
        "game_exe": {
            "rel": "SAVAGE/GAME.EXE",
            "sha256": "19d1b76efdd14b70122d99b74243e37456602a34f8123644a37c2f0ef0ff2122",
            "profile_id": "se-gog-game-1.6",
        },
        "launcher_exe": {
            "rel": "SAVAGE/SAVAGE.EXE",
            "sha256": "764e75a02eb904b5a954706e6fb02c61f29d7f248e8f6dfcc6cbce3be3d5a90e",
            "profile_id": "se-gog-savage-launcher",
        },
    },
    "md": {
        "game_exe": {
            "rel": "MARTIAN/GAME.EXE",
            "sha256": "c96758de1fb64ed223ca818762c82039d9420adca1a9d6a06a95ee9c515df8f3",
            "profile_id": "md-gog-game",
        },
        "launcher_exe": {
            "rel": "MARTIAN/MARTIAN.EXE",
            "sha256": "15e781a05d2db61cfc72e6ae5c8d84e16767efd6c0300b2bded69d444828c38c",
            "profile_id": "md-gog-martian-launcher",
        },
    },
}

VALID_STATUSES = {
    "UNTRANSLATED",
    "DRAFT",
    "REVIEWED",
    "VERIFIED_IN_GAME",
    "BLOCKED",
    "EXCLUDED",
}

# Dynamic runtime placeholders that MUST be preserved identically in zh_tw
RUNTIME_VAR_TOKEN_RE = re.compile(r"(\$[PNGYZpngyz]|#[0-9])")
# Full WOU dialogue escape inventory (for metadata & reporting)
ALL_ESCAPE_RE = re.compile(r"(\$[0-9A-Za-z]|#[0-9A-Za-z]|@[A-Za-z0-9_'\-]+|\^.|`|\*|/|\\)")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalize_english_for_key(raw: str) -> str:
    """Exact mirror of wou_zh::NormalizeEnglishForKey() in runtime/dosboxx/wou_zh_core.cpp."""
    out: list[str] = []
    prev_ws = False
    for ch in raw:
        if ch == "\r":
            continue
        if ch in ("\n", "\t", " "):
            if out and not prev_ws:
                out.append(" ")
            prev_ws = True
        else:
            out.append(ch)
            prev_ws = False
    while out and out[-1] == " ":
        out.pop()
    return "".join(out)


def context_text_hash16(game_id: str, npc_id: int, raw: str) -> str:
    """Exact mirror of wou_zh::ContextTextHash16() in runtime/dosboxx/wou_zh_core.cpp."""
    material = f"{game_id}|{npc_id}|{normalize_english_for_key(raw)}"
    return sha256_text(material)[:16]


def extract_var_tokens(text: str) -> list[str]:
    """Extract normalized dynamic variable tokens ($P, $N, $G, $Y, $Z, #0..#9)."""
    toks = []
    for m in RUNTIME_VAR_TOKEN_RE.finditer(text):
        tok = m.group(1)
        toks.append(tok.upper() if tok.startswith("$") else tok)
    return toks


def extract_all_escapes(text: str) -> list[str]:
    return [m.group(0) for m in ALL_ESCAPE_RE.finditer(text)]
