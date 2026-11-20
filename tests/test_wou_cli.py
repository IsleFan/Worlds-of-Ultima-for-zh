"""Unit tests for the P3 clean-room extraction, authority glossary, lint, build, and report CLI."""

from __future__ import annotations

import json
import struct
import tempfile
import unittest
from pathlib import Path

from tools.wou import context_text_hash16, extract_var_tokens, normalize_english_for_key
from tools.wou.build import build_input_aliases, run_build
from tools.wou.lint import LintFinding, lint_text_value, load_authority_glossary, run_lint
from tools.wou.lzc import lzw_decompress, parse_talk_member
from tools.wou.report import summarize_game_corpus


def _build_synthetic_lzw(payload: bytes) -> bytes:
    """Minimal 9-bit uncompressed-style LZW stream (clear 0x100, literal bytes, EOF 0x101)."""
    codes = [0x100] + list(payload) + [0x101]
    bits = 9
    bit_buf = 0
    bit_cnt = 0
    out = bytearray()
    next_code = 0x102
    for idx, c in enumerate(codes):
        bit_buf |= (c & ((1 << bits) - 1)) << bit_cnt
        bit_cnt += bits
        while bit_cnt >= 8:
            out.append(bit_buf & 0xFF)
            bit_buf >>= 8
            bit_cnt -= 8
        # Mirror dictionary growth after each emitted symbol beyond the first after clear
        if idx >= 2 and c not in (0x100, 0x101) and next_code < 4096:
            next_code += 1
            if next_code == (1 << bits) and bits < 12:
                bits += 1
    if bit_cnt > 0:
        out.append(bit_buf & 0xFF)
    return struct.pack("<I", len(payload)) + bytes(out)


class TestWouP3Pipeline(unittest.TestCase):
    def test_synthetic_lzw_and_converse_scanner(self) -> None:
        # Synthetic CONVERSE script: 0xFF npc=9 name="TestNPC" 0xF1 desc 0xF2 0xEF "job" text + unknown op 0xDF
        raw_script = (
            b"\xff\x09TestNPC"
            b"\xf1a brave explorer.\n"
            b"\xf2\xefjob\xf3Hello $P!\n\xdf\xff"
        )
        compressed = _build_synthetic_lzw(raw_script)
        decompressed = lzw_decompress(compressed)
        self.assertEqual(decompressed, raw_script)

        parsed = parse_talk_member(0, decompressed)
        self.assertTrue(parsed.is_valid_script)
        self.assertEqual(parsed.npc_id, 9)
        self.assertEqual(parsed.npc_name, "TestNPC")
        kinds = [r.kind for r in parsed.runs]
        self.assertEqual(kinds, ["talk_desc", "talk_keyword", "talk_text"])
        self.assertEqual(parsed.runs[2].text, "Hello $P!\n")
        # Unknown opcode 0xDF must be reported explicitly, NEVER silently skipped!
        self.assertTrue(any(a["opcode"] == "0xDF" for a in parsed.anomalies))

    def test_non_script_member_explicitly_flagged(self) -> None:
        parsed = parse_talk_member(0, b":tryagain\r\nmake > talk.log\r\n")
        self.assertFalse(parsed.is_valid_script)
        self.assertEqual(parsed.anomalies[0]["type"], "non_script_member")

    def test_key_normalization_and_hash_parity_with_cpp(self) -> None:
        self.assertEqual(normalize_english_for_key("  Hello \r\n\t world!  "), "Hello world!")
        h1 = context_text_hash16("se", 33, "Hello\nworld!")
        h2 = context_text_hash16("se", 33, "Hello world!")
        h3 = context_text_hash16("md", 33, "Hello world!")
        self.assertEqual(h1, h2)
        self.assertNotEqual(h1, h3)
        self.assertEqual(extract_var_tokens("Hi $p, I am $N (#0) $G"), ["$P", "$N", "#0", "$G"])

    def test_lint_catches_all_qa_violations(self) -> None:
        avoid = [("阿瓦塔", "聖者"), ("弗洛伊德", "佛洛伊德")]
        font_cps = {ord(c) for c in "繁體中文測試聖者佛洛伊德你好！()$P{kw:}"}

        # 1. Missing dynamic token -> ERROR
        f1: list[LintFinding] = []
        lint_text_value(
            "你好！",
            location="t1",
            game="se",
            avoid_terms=avoid,
            font_cps=font_cps,
            source_tokens=["$P"],
            findings=f1,
        )
        self.assertTrue(any(x.code == "TOKEN_MISMATCH" and x.severity == "ERROR" for x in f1))

        # 2. Authority glossary term drift -> ERROR
        f2: list[LintFinding] = []
        lint_text_value(
            "歡迎阿瓦塔與弗洛伊德",
            location="t2",
            game="md",
            avoid_terms=avoid,
            font_cps=None,
            source_tokens=None,
            findings=f2,
        )
        drift_hits = [x for x in f2 if x.code == "GLOSSARY_TERM_DRIFT"]
        self.assertEqual(len(drift_hits), 2)

        # 3. Simplified-only char -> ERROR
        f3: list[LintFinding] = []
        lint_text_value(
            "这是简体字",
            location="t3",
            game="se",
            avoid_terms=[],
            font_cps=None,
            source_tokens=None,
            findings=f3,
        )
        self.assertTrue(any(x.code == "SIMPLIFIED_CHAR" for x in f3))

        # 4. Malformed {kw:...} -> ERROR
        f4: list[LintFinding] = []
        lint_text_value(
            "請找{kw:精靈 幫忙",
            location="t4",
            game="se",
            avoid_terms=[],
            font_cps=None,
            source_tokens=None,
            findings=f4,
        )
        self.assertTrue(any(x.code == "MALFORMED_KW_TAG" for x in f4))

        # 5. Missing font glyph -> ERROR
        f5: list[LintFinding] = []
        lint_text_value(
            "測試缺字龍",
            location="t5",
            game="se",
            avoid_terms=[],
            font_cps=font_cps,
            source_tokens=None,
            findings=f5,
        )
        self.assertTrue(any(x.code == "MISSING_GLYPH" for x in f5))

    def test_authority_glossary_and_build_aliases_no_english_prose_leak(self) -> None:
        glossary = load_authority_glossary()
        self.assertGreaterEqual(len(glossary["entries"]), 120)
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td)
            se_alias = build_input_aliases("se", glossary, out_dir)
            md_alias = build_input_aliases("md", glossary, out_dir)
            se_data = json.loads(se_alias.read_text(encoding="utf-8"))
            md_data = json.loads(md_alias.read_text(encoding="utf-8"))
            self.assertEqual(se_data["zh_to_en_aliases"]["聖者"], "avatar")
            self.assertEqual(se_data["zh_to_en_aliases"]["精靈"], "spirits")
            self.assertEqual(md_data["zh_to_en_aliases"]["火星"], "mars")
            self.assertEqual(md_data["zh_to_en_aliases"]["佛洛伊德"], "freud")
            # Cross-game isolation: SE tribe alias does not leak into MD
            self.assertNotIn("庫拉克", md_data["zh_to_en_aliases"])
            self.assertNotIn("拉斯普丁", se_data["zh_to_en_aliases"])

    def test_report_denominator_excludes_excluded_and_images(self) -> None:
        fake_corpus = {
            "game": "se",
            "game_exe_sha256": "abc",
            "script_summaries": [{"is_valid_script": True}],
            "anomalies": [],
            "entries": [
                {"id": "1", "kind": "talk_text", "source_sha256": "h1", "status": "VERIFIED_IN_GAME"},
                {"id": "2", "kind": "talk_text", "source_sha256": "h2", "status": "UNTRANSLATED"},
                {"id": "3", "kind": "talk_keyword", "source_sha256": "h3", "status": "EXCLUDED"},
                {"id": "4", "kind": "image_embedded", "source_sha256": "h4", "status": "BLOCKED"},
            ],
        }
        rep = summarize_game_corpus(fake_corpus)
        self.assertEqual(rep["displayable_entries"], 2)
        self.assertEqual(rep["verified_in_game_displayable"], 1)
        self.assertEqual(rep["coverage_pct"], 50.0)

    def test_live_project_lint_passes(self) -> None:
        lres = run_lint(["se", "md"])
        self.assertTrue(lres.ok, msg=f"Lint errors: {[f for f in lres.findings if f.severity == 'ERROR']}")


if __name__ == "__main__":
    unittest.main()
