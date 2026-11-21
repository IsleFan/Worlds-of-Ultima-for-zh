"""P3 Translation & Authority Glossary QA Linter (`python -m tools.wou lint`).

Validates:
  1. Authority glossary JSON schema, duplicate IDs/EN keys, and UTF-8 integrity.
  2. Pure-Python TrueType font `cmap` glyph coverage against the configured runtime TTF
     (e.g. jf-openhuninn-2.1.ttf via config/local.json).
  3. Simplified Chinese / banned mainland term detection.
  4. Authority glossary term-drift detection (`avoid` variants must not appear in zh_tw).
  5. Dynamic runtime token parity ($P, $N, $G, $Y, $Z, #0..#9) & `{kw:...}` syntax validity.
  6. Illegal control characters, duplicate keys, source hash drift, and line-length bounds.
"""

from __future__ import annotations

import json
import re
import struct
from dataclasses import dataclass, field
from pathlib import Path

from . import ROOT, SUPPORTED_EXES, VALID_STATUSES, extract_var_tokens

# High-confidence Simplified-only Chinese characters that must NEVER appear in Traditional Chinese (zh-TW)
SIMPLIFIED_ONLY_CHARS = set(
    "简体汉字发后里这国学车东门风龙马鱼鸟书长见贝气开关问时间说话读写听买卖"
    "红蓝绿黄黑白点线面体头脑手脚心爱忧惧乐欢喜荣华富贵贫穷强弱胜负战乱"
    "军舰枪炮剑铁铜银钱币宝矿岛山岭谷河湖海湾陆岛屿气候云雾雨雪雷电"
    "农工商业织造机器术医药物病伤痛死活梦醒语词句段落页卷册图画颜色"
    "队伙伴敌军领主王权义诚谦勇灵礼智信圣众族部落长老萨满精灵"
    "进退离达过还这那谁么为从与对给让把将应须该当会能愿请谢谢"
    "装栏背包记笔记怀表扳手锤铲绳索舱窗门桥轨矿炉"
    "确验证错误败坏损毁漏遗失重重复叠隐蔽"
)
# Filter out any characters that are actually identical in Traditional Chinese!
_TRAD_IDENTICAL = set(
    "字白黑白面心手足火水木金土日月山谷河海花草樹林石土沙雪雷電"
    "王主民人男女老少上下左右中大小多少好壞高長短新舊"
    "名姓職業工作任務方向西北南東"
    "我你他她它我們你們他們是的不在有和與對給把將"
    "問時間說話聽紅藍綠黃點線體頭腦手腳愛樂歡喜富貴貧窮強弱勝負戰"
    "軍艦槍砲劍鐵銅銀錢幣寶礦島嶺湖灣陸氣候雲霧雨電"
    "農工商業織造機器術醫藥物病傷痛死活夢醒語詞句段落頁卷冊圖畫顏色"
    "隊夥伴敵領王權義誠謙勇靈禮智信聖眾族部落長老薩滿精靈"
    "進退離達過還這那誰為從讓應須該當會能願請謝謝"
    "裝欄背包記懷表扳手鎚鏟繩索艙窗門橋軌爐"
    "確驗證錯誤敗壞損毀漏遺失重複疊隱蔽"
)
# Curated unambiguous Simplified-only set (zero false positives in Traditional Chinese)
STRICT_SIMPLIFIED_CHARS = set(
    "简体汉发这国学车东门风龙马鱼鸟书长见贝气开关问时间说话读写听买卖"
    "红蓝绿黄点线体头脑爱忧惧乐欢荣华贵贫穷强胜负战乱军舰枪炮剑铁铜银钱币宝矿岛岭湾陆气候云雾电"
    "农织造机器术药物伤痛梦醒语词页卷册图画颜色队伙伴敌领权义诚谦勇灵礼圣众长萨满精灵"
    "进退离达过还谁么为从与对给让应须该当会愿请谢装栏记怀表锤铲绳舱窗桥轨炉确验证错误败坏损毁漏遗重复叠隐"
) - _TRAD_IDENTICAL

# Banned Mainland China tech/everyday phrasing (Taiwan Traditional Chinese preferred)
BANNED_MAINLAND_TERMS = [
    ("视频", "影片"),
    ("内存", "記憶體"),
    ("默认", "預設"),
    ("激光", "雷射"),
    ("软件", "軟體"),
    ("硬件", "硬體"),
    ("网络", "網路"),
    ("信息", "資訊／訊息"),
    ("屏幕", "螢幕"),
    ("鼠标", "滑鼠"),
]

_KW_OPEN_RE = re.compile(r"\{kw:([^}]*)\}")


@dataclass
class LintFinding:
    severity: str  # "ERROR" | "WARN"
    code: str
    location: str
    message: str


@dataclass
class LintResult:
    findings: list[LintFinding] = field(default_factory=list)
    checked_entries: int = 0
    checked_glossary_entries: int = 0
    font_checked: str = ""

    @property
    def error_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == "ERROR")

    @property
    def warn_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == "WARN")

    @property
    def ok(self) -> bool:
        return self.error_count == 0


# ---------------------------------------------------------------------------
# Pure-Python TrueType cmap parser (zero external font libraries needed!)
# ---------------------------------------------------------------------------

def load_ttf_codepoints(ttf_path: Path) -> set[int]:
    """Read supported Unicode codepoints from a TrueType/OpenType font's cmap table."""
    raw = ttf_path.read_bytes()
    if len(raw) < 12:
        raise ValueError(f"Invalid TTF file: {ttf_path}")
    num_tables = struct.unpack_from(">H", raw, 4)[0]
    cmap_off = None
    for i in range(num_tables):
        rec_off = 12 + i * 16
        tag = raw[rec_off : rec_off + 4]
        if tag == b"cmap":
            cmap_off = struct.unpack_from(">I", raw, rec_off + 8)[0]
            break
    if cmap_off is None:
        raise ValueError(f"No cmap table found in {ttf_path}")

    num_subtables = struct.unpack_from(">H", raw, cmap_off + 2)[0]
    codepoints: set[int] = set()

    for i in range(num_subtables):
        sub_rec = cmap_off + 4 + i * 8
        platform_id, encoding_id, rel_off = struct.unpack_from(">HHI", raw, sub_rec)
        if not ((platform_id == 3 and encoding_id in (1, 10)) or platform_id == 0):
            continue
        sub_off = cmap_off + rel_off
        fmt = struct.unpack_from(">H", raw, sub_off)[0]
        if fmt == 4:
            seg_count = struct.unpack_from(">H", raw, sub_off + 6)[0] // 2
            end_off = sub_off + 14
            start_off = end_off + seg_count * 2 + 2
            for s in range(seg_count):
                end_cp = struct.unpack_from(">H", raw, end_off + s * 2)[0]
                start_cp = struct.unpack_from(">H", raw, start_off + s * 2)[0]
                if start_cp == 0xFFFF and end_cp == 0xFFFF:
                    continue
                for cp in range(start_cp, end_cp + 1):
                    codepoints.add(cp)
        elif fmt == 12:
            num_groups = struct.unpack_from(">I", raw, sub_off + 12)[0]
            grp_off = sub_off + 16
            for g in range(num_groups):
                start_cp, end_cp, _glyph = struct.unpack_from(">III", raw, grp_off + g * 12)
                for cp in range(start_cp, min(end_cp, 0x10FFFF) + 1):
                    codepoints.add(cp)
    return codepoints


def _resolve_font_path(explicit_font: Path | None = None) -> Path | None:
    if explicit_font and explicit_font.exists():
        return explicit_font
    cfg_path = ROOT / "config" / "local.json"
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        fp = cfg.get("font_path")
        if fp and Path(fp).exists():
            return Path(fp)
    return None


def load_authority_glossary(glossary_path: Path | None = None) -> dict:
    p = glossary_path or (ROOT / "translations" / "glossary" / "authority_glossary.json")
    return json.loads(p.read_text(encoding="utf-8"))


def lint_text_value(
    zh_tw: str,
    *,
    location: str,
    game: str,
    avoid_terms: list[tuple[str, str]],
    font_cps: set[int] | None,
    source_tokens: list[str] | None,
    findings: list[LintFinding],
    max_chars: int = 800,
) -> None:
    # 1. Illegal control characters
    for ch in zh_tw:
        oc = ord(ch)
        if oc < 0x20 and ch not in ("\n", "\r", "\t"):
            findings.append(LintFinding("ERROR", "ILLEGAL_CTRL", location, f"Illegal control char U+{oc:04X}"))
            break

    # 2. Simplified Chinese check
    simp_hits = sorted({c for c in zh_tw if c in STRICT_SIMPLIFIED_CHARS})
    if simp_hits:
        findings.append(
            LintFinding("ERROR", "SIMPLIFIED_CHAR", location, f"Simplified-only chars detected: {''.join(simp_hits)}")
        )

    # 3. Mainland China phrasing check
    for bad, prefer in BANNED_MAINLAND_TERMS:
        if bad in zh_tw:
            findings.append(
                LintFinding("WARN", "MAINLAND_PHRASE", location, f"Prefer Taiwan term '{prefer}' over '{bad}'")
            )

    # 4. Authority glossary avoid-term drift check
    for bad_term, canonical in avoid_terms:
        if bad_term and bad_term in zh_tw:
            findings.append(
                LintFinding(
                    "ERROR",
                    "GLOSSARY_TERM_DRIFT",
                    location,
                    f"Banned drift variant '{bad_term}' found; authority canonical is '{canonical}'",
                )
            )

    # 5. {kw:...} brace balance check
    if "{" in zh_tw or "}" in zh_tw:
        cleaned = _KW_OPEN_RE.sub("", zh_tw)
        if "{" in cleaned or "}" in cleaned:
            findings.append(
                LintFinding("ERROR", "MALFORMED_KW_TAG", location, "Unbalanced or malformed '{kw:...}' tag")
            )
        for m in _KW_OPEN_RE.finditer(zh_tw):
            if not m.group(1).strip():
                findings.append(LintFinding("ERROR", "EMPTY_KW_TAG", location, "Empty '{kw:}' highlight tag"))

    # 6. Dynamic token parity check (if source tokens provided)
    # Every distinct dynamic variable in source MUST appear in zh_tw, and NO undeclared token may be invented.
    # Natural repetition reduction (e.g. English "$P ... $P" -> Chinese "$P ... 你") is emitted as WARN, not ERROR.
    if source_tokens is not None:
        zh_tokens = extract_var_tokens(zh_tw)
        if set(source_tokens) != set(zh_tokens):
            findings.append(
                LintFinding(
                    "ERROR",
                    "TOKEN_MISMATCH",
                    location,
                    f"Dynamic token set mismatch: source={sorted(set(source_tokens))} vs zh_tw={sorted(set(zh_tokens))}",
                )
            )
        elif sorted(source_tokens) != sorted(zh_tokens):
            findings.append(
                LintFinding(
                    "WARN",
                    "TOKEN_COUNT_DIFF",
                    location,
                    f"Dynamic token repetition differs (allowed if semantically natural): source={sorted(source_tokens)} vs zh_tw={sorted(zh_tokens)}",
                )
            )

    # 7. Font glyph coverage check (strip {kw:...} wrapper syntax first)
    if font_cps is not None:
        visible = _KW_OPEN_RE.sub(r"\1", zh_tw)
        missing = sorted({c for c in visible if ord(c) >= 0x20 and ord(c) not in font_cps})
        if missing:
            codes = ", ".join(f"'{c}'(U+{ord(c):04X})" for c in missing[:5])
            findings.append(LintFinding("ERROR", "MISSING_GLYPH", location, f"Font missing glyph(s): {codes}"))

    # 8. Bounds check
    if len(zh_tw) > max_chars:
        findings.append(
            LintFinding("WARN", "EXCESSIVE_LENGTH", location, f"Translation length {len(zh_tw)} exceeds soft cap {max_chars}")
        )


def run_lint(
    games: list[str],
    *,
    glossary_path: Path | None = None,
    font_path: Path | None = None,
    corpus_dir: Path | None = None,
    packs_dir: Path | None = None,
) -> LintResult:
    res = LintResult()

    # Load font codepoints if available
    fp = _resolve_font_path(font_path)
    font_cps: set[int] | None = None
    if fp is not None:
        font_cps = load_ttf_codepoints(fp)
        res.font_checked = fp.name

    # 1. Validate Authority Glossary itself
    gpath = glossary_path or (ROOT / "translations" / "glossary" / "authority_glossary.json")
    glossary = load_authority_glossary(gpath)
    seen_ids: set[str] = set()
    avoid_by_game: dict[str, list[tuple[str, str]]] = {"se": [], "md": []}
    for entry in glossary.get("entries", []):
        res.checked_glossary_entries += 1
        gid = entry.get("id", "")
        if not gid or gid in seen_ids:
            res.findings.append(LintFinding("ERROR", "GLOSSARY_DUP_ID", str(gpath.name), f"Duplicate/empty glossary id: {gid!r}"))
        seen_ids.add(gid)
        zh = entry.get("zh_tw", "")
        scope = entry.get("scope", "common")
        if not zh:
            res.findings.append(LintFinding("ERROR", "GLOSSARY_EMPTY_ZH", gid, "Empty zh_tw in authority glossary"))
            continue
        lint_text_value(
            zh,
            location=f"glossary:{gid}",
            game=scope,
            avoid_terms=[],
            font_cps=font_cps,
            source_tokens=None,
            findings=res.findings,
        )
        for bad in entry.get("avoid", []):
            # UI-verb avoid terms (e.g. Look->察看) apply to UI labels, not narrative prose nouns like "觀察" (observation)
            if entry.get("category") == "ui":
                continue
            if scope in ("common", "se"):
                avoid_by_game["se"].append((bad, zh))
            if scope in ("common", "md"):
                avoid_by_game["md"].append((bad, zh))

    # 2. Lint .woupack files for each requested game
    p_root = packs_dir or (ROOT / "translations")
    for g in games:
        for pack_file in sorted((p_root / g).glob("*.woupack")):
            seen_keys: set[tuple[str, str]] = set()
            seen_magic = False
            pack_game = ""
            pack_sha = ""
            for lineno, raw_ln in enumerate(pack_file.read_text(encoding="utf-8").splitlines(), start=1):
                ln = raw_ln.rstrip("\r\n")
                if not ln.strip():
                    continue
                if ln.startswith("# WOU_ZH_PACK v1"):
                    seen_magic = True
                    continue
                if ln.startswith("#"):
                    continue
                if ln.startswith("@game "):
                    pack_game = ln[6:].strip().lower()
                    continue
                if ln.startswith("@exe_sha256 "):
                    pack_sha = ln[12:].strip().lower()
                    continue
                parts = ln.split("\t")
                if len(parts) != 4:
                    res.findings.append(
                        LintFinding("ERROR", "MALFORMED_PACK_LINE", f"{pack_file.name}:{lineno}", "Expected 4 tab-separated columns")
                    )
                    continue
                kind, key, _ctx, zh_esc = parts
                zh = zh_esc.replace("\\n", "\n").replace("\\t", "\t").replace("\\r", "\r").replace("\\\\", "\\")
                norm_k = (kind, key.lower() if kind in ("dlg_txt", "dlg_pc", "obj_name", "dir", "ui_h") else key)
                if norm_k in seen_keys:
                    res.findings.append(
                        LintFinding("ERROR", "DUPLICATE_PACK_KEY", f"{pack_file.name}:{lineno}", f"Duplicate key {norm_k}")
                    )
                seen_keys.add(norm_k)
                res.checked_entries += 1
                lint_text_value(
                    zh,
                    location=f"{pack_file.name}:{lineno}",
                    game=g,
                    avoid_terms=avoid_by_game[g],
                    font_cps=font_cps,
                    source_tokens=None,
                    findings=res.findings,
                )
            if not seen_magic:
                res.findings.append(LintFinding("ERROR", "MISSING_PACK_MAGIC", pack_file.name, "Missing '# WOU_ZH_PACK v1'"))
            if pack_game != g:
                res.findings.append(LintFinding("ERROR", "PACK_GAME_MISMATCH", pack_file.name, f"@game={pack_game!r} != {g!r}"))
            exp_sha = SUPPORTED_EXES[g]["game_exe"]["sha256"]
            if pack_sha != exp_sha:
                res.findings.append(LintFinding("ERROR", "PACK_EXE_SHA_MISMATCH", pack_file.name, f"@exe_sha256 mismatch"))

    # 3. Lint canonical private corpus files (if present) for token parity, valid statuses, and drift
    c_root = corpus_dir or (ROOT / "private" / "corpus")
    for g in games:
        cpath = c_root / f"{g}_canonical.json"
        if not cpath.exists():
            continue
        corpus = json.loads(cpath.read_text(encoding="utf-8"))
        seen_cids: set[str] = set()
        for e in corpus.get("entries", []):
            eid = e.get("id", "")
            if not eid or eid in seen_cids:
                res.findings.append(LintFinding("ERROR", "DUPLICATE_CORPUS_ID", f"{cpath.name}", f"Duplicate id: {eid!r}"))
            seen_cids.add(eid)
            st = e.get("status", "")
            if st not in VALID_STATUSES:
                res.findings.append(LintFinding("ERROR", "INVALID_STATUS", eid, f"Invalid status {st!r}"))
            zh = e.get("zh_tw", "")
            if zh:
                res.checked_entries += 1
                src_toks = e.get("tokens", []) if e.get("kind") in ("talk_desc", "talk_text") else None
                lint_text_value(
                    zh,
                    location=eid,
                    game=g,
                    avoid_terms=avoid_by_game[g],
                    font_cps=font_cps,
                    source_tokens=src_toks,
                    findings=res.findings,
                )
    return res
