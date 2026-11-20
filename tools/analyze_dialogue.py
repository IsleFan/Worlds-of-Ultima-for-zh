#!/usr/bin/env python3
"""Analyze locally exported SE and MD TALK.LZC JSON files (metadata & statistics only)."""

from __future__ import annotations

import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ESCAPE_RE = re.compile(r"(\$[0-9A-Za-z]|#[0-9A-Za-z]|@[A-Za-z0-9_'\-]+|\^.|`|\*|/|\\)")


def walk_nodes(node, texts: list[str], ops: collections.Counter, anomalies: list[dict], script_idx: int) -> None:
    if isinstance(node, dict):
        op = node.get("op") or node.get("type")
        if op:
            ops[op] += 1
            if "bad" in str(op).lower() or "unknown" in str(op).lower() or "error" in str(op).lower():
                anomalies.append({"script_index": script_idx, "op": op})
        t = node.get("text")
        if isinstance(t, str):
            texts.append(t)
        for v in node.values():
            walk_nodes(v, texts, ops, anomalies, script_idx)
    elif isinstance(node, list):
        for item in node:
            walk_nodes(item, texts, ops, anomalies, script_idx)


def analyze_file(game: str, path: Path) -> dict:
    scripts = json.loads(path.read_text(encoding="utf-8"))
    all_texts: list[str] = []
    ops: collections.Counter = collections.Counter()
    escapes: collections.Counter = collections.Counter()
    anomalies: list[dict] = []
    shared_scripts = []
    npc_map_sample = []

    for s in scripts:
        idx = s.get("index")
        npc = s.get("npc")
        name = s.get("name")
        if isinstance(npc, list) and len(npc) > 1:
            shared_scripts.append({"index": idx, "npc_count": len(npc), "name": name})
        if len(npc_map_sample) < 10:
            npc_map_sample.append({"index": idx, "npc": npc, "name": name})
        desc = s.get("description")
        if isinstance(desc, str) and desc:
            all_texts.append(desc)
        walk_nodes(s.get("code", []), all_texts, ops, anomalies, idx)

    for t in all_texts:
        for m in ESCAPE_RE.finditer(t):
            tok = m.group(0)
            if tok.startswith("@"):
                escapes["@keyword"] += 1
            elif tok.startswith("$"):
                escapes[tok[:2].upper()] += 1
            elif tok.startswith("#"):
                escapes[tok[:2].upper()] += 1
            elif tok.startswith("^"):
                escapes["^ctrl"] += 1
            else:
                escapes[tok] += 1

    non_empty = [t for t in all_texts if t.strip()]
    unique_texts = set(non_empty)

    return {
        "game": game,
        "script_count": len(scripts),
        "shared_script_count": len(shared_scripts),
        "shared_scripts": shared_scripts,
        "total_text_segments": len(non_empty),
        "unique_text_segments": len(unique_texts),
        "total_chars": sum(len(t) for t in non_empty),
        "max_segment_len": max((len(t) for t in non_empty), default=0),
        "opcode_counts": dict(ops.most_common()),
        "escape_counts": dict(escapes.most_common()),
        "anomalies": anomalies,
        "sample_scripts": npc_map_sample,
    }


def main() -> int:
    results = {}
    for game, rel in [("se", "private/se_dialogue.json"), ("md", "private/md_dialogue.json")]:
        p = ROOT / rel
        if p.exists():
            results[game] = analyze_file(game, p)
    out = ROOT / "private" / "dialogue_stats.json"
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(results, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
