"""Synthetic unit tests for runtime.common.text_event (P1)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from runtime.common.text_event import (  # noqa: E402
    LogicalRect,
    TextEventRecorder,
    VersionGuard,
    make_text_event,
    parse_tokens,
)


class TestTextEvent(unittest.TestCase):
    def test_parse_tokens_se_and_md_escapes(self) -> None:
        sample = "Greetings, $P! Bring #0 @gem\\s to $G and wait.*`%s"
        toks = parse_tokens(sample)
        kinds_raw = [(t.kind, t.raw) for t in toks]
        self.assertIn(("var_str", "$P"), kinds_raw)
        self.assertIn(("var_int", "#0"), kinds_raw)
        self.assertIn(("keyword", "@gem"), kinds_raw)
        self.assertIn(("plural_slash", "\\"), kinds_raw)
        self.assertIn(("var_str", "$G"), kinds_raw)
        self.assertIn(("wait", "*"), kinds_raw)
        self.assertIn(("cap", "`"), kinds_raw)
        self.assertIn(("fmt", "%s"), kinds_raw)

    def test_context_aware_fingerprint_distinguishes_same_text(self) -> None:
        common = dict(
            game_id="se",
            build_id="synthetic-se",
            executable_role="game",
            screen_epoch=1,
            surface_id="window_2",
            source_bytes=b"Hello, @friend.",
            logical_rect=LogicalRect(16, 24, 144, 128),
            style={"fg": 0, "bg": 72},
            lifecycle="append",
            seq=1,
        )
        ev1 = make_text_event(context={"npc": 2, "script_offset": "0x0040"}, **common)
        ev2 = make_text_event(context={"npc": 5, "script_offset": "0x0040"}, **common)
        self.assertNotEqual(ev1.source_fingerprint, ev2.source_fingerprint)

    def test_version_guard_rejects_unknown_hash(self) -> None:
        guard = VersionGuard({"19d1b76efdd14b70122d99b74243e37456602a34f8123644a37c2f0ef0ff2122": "se-gog-1.6"})
        self.assertEqual(
            guard.check("19D1B76EFDD14B70122D99B74243E37456602A34F8123644A37C2F0EF0FF2122"),
            "se-gog-1.6",
        )
        self.assertIsNone(guard.check("0" * 64))

    def test_recorder_writes_valid_jsonl(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "events.jsonl"
            rec = TextEventRecorder(out)
            ev = rec.record(
                game_id="md",
                build_id="synthetic-md",
                executable_role="game",
                screen_epoch=1,
                surface_id="window_3",
                context={"overlay_id": "2F88", "npc": 16},
                source_bytes=b"You see a @panel.",
                logical_rect=LogicalRect(184, 128, 128, 64),
                style={"fg": 0, "bg": 220},
                lifecycle="append",
            )
            self.assertIsNotNone(ev)
            rec.flush()
            lines = out.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 1)
            parsed = json.loads(lines[0])
            self.assertEqual(parsed["game_id"], "md")
            self.assertEqual(parsed["seq"], 1)


if __name__ == "__main__":
    unittest.main()
