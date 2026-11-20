"""Core TextEvent schema, escape-token parser, and log-only event recorder (P1 prototype).

Independently authored for Worlds-of-Ultima-for-zh. Contains no third-party game data.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1

# Escape tokens used by WOU console (CON_putch) and printf (CON_printf)
TOKEN_RE = re.compile(
    r"(?P<var_str>\$[0-9A-Za-z])"
    r"|(?P<var_int>#[0-9A-Za-z])"
    r"|(?P<keyword>@[A-Za-z0-9_'\-]+)"
    r"|(?P<fmt>%[-0]?[0-9]*[doxucsDOXUCS])"
    r"|(?P<raw_pct>%[^%])"
    r"|(?P<ctrl>\^.)"
    r"|(?P<wait>\*)"
    r"|(?P<cap>`)"
    r"|(?P<plural_slash>[/\\])"
)


@dataclass(frozen=True)
class LogicalRect:
    x: int
    y: int
    w: int
    h: int


@dataclass(frozen=True)
class TextToken:
    kind: str
    raw: str
    start: int
    end: int


@dataclass
class TextEvent:
    schema_version: int = SCHEMA_VERSION
    game_id: str = ""                 # "se" | "md"
    build_id: str = ""                # e.g. "gog-se-game-8d6c103d"
    executable_role: str = ""         # "game" | "launcher"
    screen_epoch: int = 0
    surface_id: str = ""              # "window_0" | "window_1" | "window_2" | "window_3"
    context: dict[str, Any] = field(default_factory=dict)
    source_text: str = ""
    source_raw_hex: str = ""
    tokens: list[dict[str, Any]] = field(default_factory=list)
    logical_rect: dict[str, int] = field(default_factory=dict)
    style: dict[str, Any] = field(default_factory=dict)
    lifecycle: str = "append"         # "append" | "scroll" | "clear" | "page_wait" | "input_echo"
    seq: int = 0
    source_fingerprint: str = ""

    def compute_fingerprint(self) -> str:
        """Stable context-aware SHA-256 fingerprint (never conflating different contexts)."""
        h = hashlib.sha256()
        ctx_key = json.dumps(
            {
                "game_id": self.game_id,
                "executable_role": self.executable_role,
                "surface_id": self.surface_id,
                "npc": self.context.get("npc"),
                "script_offset": self.context.get("script_offset"),
                "fmt_rel": self.context.get("fmt_rel"),
                "overlay_id": self.context.get("overlay_id"),
            },
            sort_keys=True,
        )
        h.update(ctx_key.encode("utf-8"))
        h.update(b"\x00")
        h.update(self.source_text.encode("utf-8"))
        return h.hexdigest()[:16]


def parse_tokens(text: str) -> list[TextToken]:
    """Extract all WOU console/printf control tokens in order without mutating text."""
    out: list[TextToken] = []
    for m in TOKEN_RE.finditer(text):
        kind = m.lastgroup or "unknown"
        out.append(TextToken(kind=kind, raw=m.group(0), start=m.start(), end=m.end()))
    return out


def make_text_event(
    *,
    game_id: str,
    build_id: str,
    executable_role: str,
    screen_epoch: int,
    surface_id: str,
    context: dict[str, Any],
    source_bytes: bytes,
    logical_rect: LogicalRect,
    style: dict[str, Any],
    lifecycle: str,
    seq: int,
) -> TextEvent:
    source_text = source_bytes.decode("latin-1")
    toks = [asdict(t) for t in parse_tokens(source_text)]
    ev = TextEvent(
        schema_version=SCHEMA_VERSION,
        game_id=game_id,
        build_id=build_id,
        executable_role=executable_role,
        screen_epoch=screen_epoch,
        surface_id=surface_id,
        context=context,
        source_text=source_text,
        source_raw_hex=source_bytes.hex(),
        tokens=toks,
        logical_rect=asdict(logical_rect),
        style=style,
        lifecycle=lifecycle,
        seq=seq,
    )
    ev.source_fingerprint = ev.compute_fingerprint()
    return ev


class VersionGuard:
    """Reject unknown EXE builds cleanly instead of guessing hook addresses."""

    def __init__(self, allowed_sha256: dict[str, str]) -> None:
        self._allowed = {k.lower(): v for k, v in allowed_sha256.items()}

    def check(self, exe_sha256: str) -> str | None:
        return self._allowed.get(exe_sha256.lower())


class TextEventRecorder:
    """Non-recursive JSONL logger for P1 read-only semantic text capture."""

    def __init__(self, out_path: Path) -> None:
        self.out_path = out_path
        self._seq = 0
        self._in_emit = False
        self.events: list[TextEvent] = []

    def record(self, **kwargs) -> TextEvent | None:
        if self._in_emit:
            return None
        self._in_emit = True
        try:
            self._seq += 1
            ev = make_text_event(seq=self._seq, **kwargs)
            self.events.append(ev)
            return ev
        finally:
            self._in_emit = False

    def flush(self) -> None:
        self.out_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [json.dumps(asdict(e), ensure_ascii=False) for e in self.events]
        self.out_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
