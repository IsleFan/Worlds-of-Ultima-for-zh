"""P3 Coverage, Inventory & Exception Reporter (`python -m tools.wou report`)."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from . import ROOT
from .lint import load_authority_glossary


def summarize_game_corpus(corpus: dict) -> dict:
    entries = corpus.get("entries", [])
    by_kind = Counter(e["kind"] for e in entries)
    by_status = Counter(e["status"] for e in entries)

    # Denominator per Master Plan P3: confirmed displayable unique entries (excludes EXCLUDED & image_embedded)
    displayable = [e for e in entries if e["status"] != "EXCLUDED" and e["kind"] != "image_embedded"]
    unique_disp_hashes = {e["source_sha256"] for e in displayable}
    translated_disp = [e for e in displayable if e["status"] in ("DRAFT", "REVIEWED", "VERIFIED_IN_GAME")]
    verified_disp = [e for e in displayable if e["status"] == "VERIFIED_IN_GAME"]

    # Per-category breakdown
    cat_breakdown: dict[str, dict[str, int]] = {}
    for kind in sorted(by_kind):
        subset = [e for e in entries if e["kind"] == kind]
        st_c = Counter(e["status"] for e in subset)
        cat_breakdown[kind] = {
            "total": len(subset),
            "unique_texts": len({e["source_sha256"] for e in subset}),
            "verified_in_game": st_c["VERIFIED_IN_GAME"],
            "reviewed": st_c["REVIEWED"],
            "draft": st_c["DRAFT"],
            "untranslated": st_c["UNTRANSLATED"],
            "blocked": st_c["BLOCKED"],
            "excluded": st_c["EXCLUDED"],
        }

    return {
        "game": corpus["game"],
        "game_exe_sha256": corpus["game_exe_sha256"],
        "launcher_exe_sha256": corpus.get("launcher_exe_sha256", ""),
        "valid_talk_scripts": sum(1 for s in corpus.get("script_summaries", []) if s["is_valid_script"]),
        "total_entries": len(entries),
        "displayable_entries": len(displayable),
        "displayable_unique_texts": len(unique_disp_hashes),
        "translated_displayable": len(translated_disp),
        "verified_in_game_displayable": len(verified_disp),
        "coverage_pct": round((100.0 * len(translated_disp) / len(displayable)), 2) if displayable else 0.0,
        "by_status": dict(by_status),
        "by_kind": cat_breakdown,
        "anomaly_count": len(corpus.get("anomalies", [])),
        "anomalies": corpus.get("anomalies", []),
    }


def run_report(games: list[str], *, corpus_dir: Path | None = None, glossary_path: Path | None = None) -> dict:
    c_root = corpus_dir or (ROOT / "private" / "corpus")
    glossary = load_authority_glossary(glossary_path)
    g_entries = glossary.get("entries", [])
    glossary_summary = {
        "revision": glossary.get("revision", ""),
        "total_terms": len(g_entries),
        "by_scope": dict(Counter(e.get("scope", "common") for e in g_entries)),
        "by_tier": dict(Counter(e.get("tier", "T4") for e in g_entries)),
        "by_category": dict(Counter(e.get("category", "other") for e in g_entries)),
    }

    report: dict = {"authority_glossary": glossary_summary, "games": {}}
    for g in games:
        cpath = c_root / f"{g}_canonical.json"
        if not cpath.exists():
            raise FileNotFoundError(f"Canonical corpus missing ({cpath}); run `python -m tools.wou extract --game {g}` first.")
        corpus = json.loads(cpath.read_text(encoding="utf-8"))
        report["games"][g] = summarize_game_corpus(corpus)

    out_path = c_root / "p3_coverage_report.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report
