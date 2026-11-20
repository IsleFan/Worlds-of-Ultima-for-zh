"""CLI entrypoint: `python -m tools.wou {extract,lint,build,report} --game {se,md,all}`."""

from __future__ import annotations

import argparse
import json
import sys

from .build import run_build
from .extract import extract_md, extract_se
from .lint import run_lint
from .report import run_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m tools.wou",
        description="Worlds of Ultima (SE/MD) Traditional Chinese Localization Pipeline CLI",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    for name, help_txt in [
        ("extract", "Extract canonical per-game corpora into gitignored private/corpus/"),
        ("lint", "Run authority-glossary, token, UTF-8, Simplified-char, and TTF glyph QA"),
        ("build", "Build public ID/hash-only packs, Chinese input alias tables, and manifest.json"),
        ("report", "Generate transparent corpus inventory, coverage, and anomaly baseline report"),
    ]:
        sp = sub.add_parser(name, help=help_txt)
        sp.add_argument("--game", choices=["se", "md", "all"], default="all")

    args = parser.parse_args(argv)
    games = ["se", "md"] if args.game == "all" else [args.game]

    if args.cmd == "extract":
        summary = {}
        for g in games:
            c = extract_se() if g == "se" else extract_md()
            summary[g] = {
                "entries": len(c["entries"]),
                "scripts": len(c["script_summaries"]),
                "anomalies": len(c["anomalies"]),
            }
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "lint":
        lres = run_lint(games)
        payload = {
            "ok": lres.ok,
            "font_checked": lres.font_checked,
            "checked_glossary_entries": lres.checked_glossary_entries,
            "checked_entries": lres.checked_entries,
            "errors": lres.error_count,
            "warnings": lres.warn_count,
            "findings": [f.__dict__ for f in lres.findings],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0 if lres.ok else 2

    if args.cmd == "build":
        manifest = run_build(games)
        print(json.dumps(manifest, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "report":
        rep = run_report(games)
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
