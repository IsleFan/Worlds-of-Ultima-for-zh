"""P3 Public Translation Pack, Input Alias Table & Manifest Builder (`python -m tools.wou build`).

Strictly respects docs/ASSET_POLICY.md:
  - Emits ONLY IDs, hashes, zh_tw translations, and input alias mappings.
  - NEVER embeds original copyrighted English prose into public artifacts.
  - Modifying translations never requires rebuilding DOSBox-X.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import EXTRACTOR_VERSION, ROOT, SUPPORTED_EXES, sha256_bytes
from .lint import load_authority_glossary, run_lint

_KW_TAG_RE = re.compile(r"\{kw:([^{}()]+?)\(([A-Za-z][A-Za-z0-9'\- ]{1,24})\)\}")

_COMMON_TOPIC_ZH: dict[str, str] = {
    "join": "加入",
    "leave": "離隊",
    "wait": "等待",
    "heal": "治療",
    "cure": "解毒",
    "help": "協助",
    "buy": "購買",
    "sell": "出售",
    "trade": "交易",
    "rest": "休息",
    "gear": "裝備",
    "tools": "工具",
    "utensil": "工具",
    "door": "艙門",
    "hatch": "艙蓋",
    "capsule": "太空艙",
    "ship": "太空艙",
    "prybar": "撬棍",
    "sextant": "六分儀",
    "coord": "座標",
    "oxygen": "氧氣",
    "dream": "夢境",
    "mirror": "反射鏡",
    "cannon": "巨砲",
    "canal": "運河",
    "tower": "高塔",
    "lens": "透鏡",
    "ruby": "紅寶石",
    "tribe": "部族",
    "unite": "結盟",
    "ally": "結盟",
    "alliance": "結盟",
    "shaman": "薩滿",
    "valley": "山谷",
    "chief": "酋長",
    "malone": "馬龍",
    "professor": "教授",
    "doctor": "博士",
    "daughter": "女兒",
    "gem": "寶石",
    "diamond": "鑽石",
    "emerald": "翡翠",
    "energy": "能量",
    "iron": "鐵",
    "sulfur": "硫磺",
    "charcoal": "木炭",
    "saltpeter": "硝石",
    "gunpowder": "火藥",
    "tar": "瀝青",
    "totem": "圖騰",
    "spell": "法術",
    "magic": "魔法",
    "crystal": "水晶",
    "queen": "女王",
    "lava": "熔岩",
    "peace": "和平",
    "grenade": "手榴彈",
    "torch": "火把",
    "ammo": "彈藥",
    "rifle": "步槍",
    "spear": "長矛",
    "drum": "鼓",
    "book": "書籍",
    "wire": "鐵絲",
}


def build_input_aliases(
    game: str,
    glossary: dict,
    out_dir: Path,
    pack_root: Path | None = None,
) -> Path:
    """Generate bidirectional Chinese->English keyword alias table from authority_glossary.json
    plus clean single-word {kw:中文(english)} display labels from our own zh-TW packs."""
    aliases_zh_to_en: dict[str, str] = {}
    en_to_display_zh: dict[str, str] = {}
    quick_keywords: list[dict[str, str]] = []

    for entry in glossary.get("entries", []):
        scope = entry.get("scope", "common")
        if scope not in ("common", game):
            continue
        en_raw = entry.get("en", "").strip()
        zh_tw = entry.get("zh_tw", "").strip()
        if not en_raw or not zh_tw:
            continue
        # Only dialogue-relevant categories feed keyword input matching
        cat = entry.get("category", "")
        if cat not in ("keyword", "character", "tribe", "place", "item", "concept", "creature"):
            continue
        en_kw = en_raw.split()[0].lower()
        en_to_display_zh[en_kw] = zh_tw
        for alias in entry.get("aliases_zh", []):
            a = alias.strip()
            if a and a not in aliases_zh_to_en:
                aliases_zh_to_en[a] = en_kw
        if cat == "keyword" and en_kw in ("name", "job", "bye", "yes", "no"):
            quick_keywords.append({"en": en_kw, "zh_tw": zh_tw})

    # Harvest clean {kw:中文(english)} labels from our own zh-TW dialogue packs (lowest priority vs glossary)
    if pack_root is not None:
        gdir = pack_root / game
        if gdir.exists():
            pack_files: list[Path] = []
            poc = gdir / "p2_poc.woupack"
            if poc.exists():
                pack_files.append(poc)
            pack_files.extend(sorted(gdir.glob("batch_*.woupack")))
            for pf in pack_files:
                for raw_ln in pf.read_text(encoding="utf-8").splitlines():
                    if "{kw:" not in raw_ln:
                        continue
                    for zh_lbl, en_raw in _KW_TAG_RE.findall(raw_ln):
                        zh_clean = zh_lbl.strip()
                        en_tok = en_raw.strip().split()[0].lower()
                        if (
                            not zh_clean
                            or len(zh_clean) > 8
                            or len(en_tok) < 2
                            or en_tok.isdigit()
                            or en_tok in ("cheat", "other")
                        ):
                            continue
                        if en_tok not in en_to_display_zh:
                            en_to_display_zh[en_tok] = zh_clean

    for en_tok, zh_lbl in _COMMON_TOPIC_ZH.items():
        if en_tok not in en_to_display_zh:
            en_to_display_zh[en_tok] = zh_lbl

    payload = {
        "schema_version": "1.0.0",
        "game": game,
        "glossary_revision": glossary.get("revision", ""),
        "quick_keywords": quick_keywords,
        "en_to_display_zh": en_to_display_zh,
        "zh_to_en_aliases": aliases_zh_to_en,
    }
    out_path = out_dir / game / "input_aliases.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_path


def build_merged_pack(game: str, t_root: Path) -> tuple[Path, int, str]:
    """Merge p2_poc.woupack + all batch_*.woupack into unified translations/{game}/wou_zhtw.woupack."""
    gdir = t_root / game
    sources: list[Path] = []
    poc = gdir / "p2_poc.woupack"
    if poc.exists():
        sources.append(poc)
    for bf in sorted(gdir.glob("batch_*.woupack")):
        sources.append(bf)

    merged: dict[tuple[str, str], tuple[str, str, str, str]] = {}
    order: list[tuple[str, str]] = []
    for sp in sources:
        for raw_ln in sp.read_text(encoding="utf-8").splitlines():
            ln = raw_ln.rstrip("\r\n")
            if not ln.strip() or ln.startswith("#") or ln.startswith("@"):
                continue
            parts = ln.split("\t")
            if len(parts) != 4:
                continue
            kind, key, ctx, zh = parts
            norm_k = (kind, key.lower() if kind in ("dlg_txt", "dlg_pc", "obj_name", "dir", "ui_h") else key)
            if norm_k not in merged:
                order.append(norm_k)
            merged[norm_k] = (kind, key, ctx, zh)

    exp_sha = SUPPORTED_EXES[game]["game_exe"]["sha256"]
    lines = [
        "# WOU_ZH_PACK v1",
        f"@game {game}",
        f"@exe_sha256 {exp_sha}",
        f"# Merged unified runtime pack built by {EXTRACTOR_VERSION}",
    ]
    for nk in order:
        kind, key, ctx, zh = merged[nk]
        lines.append(f"{kind}\t{key}\t{ctx}\t{zh}")

    out_path = gdir / "wou_zhtw.woupack"
    out_text = "\n".join(lines) + "\n"
    out_path.write_text(out_text, encoding="utf-8")
    return out_path, len(order), sha256_bytes(out_path.read_bytes())


def run_build(
    games: list[str],
    *,
    out_root: Path | None = None,
    glossary_path: Path | None = None,
    skip_lint: bool = False,
) -> dict:
    """Build unified runtime packs, public alias tables & versioned manifest after passing QA lint."""
    t_root = out_root or (ROOT / "translations")
    if not skip_lint:
        lres = run_lint(games, glossary_path=glossary_path, packs_dir=t_root)
        if not lres.ok:
            errs = "; ".join(f"{f.code}@{f.location}: {f.message}" for f in lres.findings if f.severity == "ERROR")
            raise RuntimeError(f"Refusing to build: lint failed with {lres.error_count} error(s): {errs}")

    glossary = load_authority_glossary(glossary_path)
    manifest: dict = {
        "schema_version": "1.0.0",
        "builder_version": EXTRACTOR_VERSION,
        "glossary_revision": glossary.get("revision", ""),
        "games": {},
    }

    for g in games:
        alias_path = build_input_aliases(g, glossary, t_root, pack_root=t_root)
        pack_path, pack_entries, pack_sha = build_merged_pack(g, t_root)
        manifest["games"][g] = {
            "profile_id": SUPPORTED_EXES[g]["game_exe"]["profile_id"],
            "expected_game_exe_sha256": SUPPORTED_EXES[g]["game_exe"]["sha256"],
            "active_pack": f"{g}/{pack_path.name}",
            "active_pack_sha256": pack_sha,
            "active_pack_entries": pack_entries,
            "input_aliases": f"{g}/input_aliases.json",
            "input_aliases_sha256": sha256_bytes(alias_path.read_bytes()),
            "input_alias_count": len(json.loads(alias_path.read_text(encoding="utf-8"))["zh_to_en_aliases"]),
        }

    manifest_path = t_root / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest
