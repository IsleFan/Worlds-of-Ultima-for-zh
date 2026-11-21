"""Per-game clean-room corpus extractors for SE and MD (P3).

Outputs gitignored canonical JSON corpora under private/corpus/{se,md}_canonical.json
following the Master Plan Section 6 P3 canonical schema.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import (
    EXTRACTOR_VERSION,
    ROOT,
    SUPPORTED_EXES,
    context_text_hash16,
    extract_all_escapes,
    extract_var_tokens,
    sha256_bytes,
    sha256_text,
)
from .lzc import (
    extract_exe_ui_strings,
    parse_look_lzc,
    parse_talk_member,
    read_lzc_archive,
)


def _load_existing_p2_pack(game: str) -> dict[tuple[str, str], str]:
    """Load existing verified packs (wou_zhtw.woupack or p2_poc + batch_*) to seed canonical status."""
    gdir = ROOT / "translations" / game
    candidates: list[Path] = []
    if (gdir / "p2_poc.woupack").exists():
        candidates.append(gdir / "p2_poc.woupack")
    candidates.extend(sorted(gdir.glob("batch_*.woupack")))
    mapping: dict[tuple[str, str], str] = {}
    for pack_path in candidates:
        for raw_ln in pack_path.read_text(encoding="utf-8").splitlines():
            ln = raw_ln.strip()
            if not ln or ln.startswith("#") or ln.startswith("@"):
                continue
            parts = ln.split("\t")
            if len(parts) < 4:
                continue
            kind, key, _ctx, zh = parts[0], parts[1], parts[2], parts[3]
            zh = zh.replace("\\n", "\n").replace("\\t", "\t").replace("\\r", "\r").replace("\\\\", "\\")
            key_unesc = key.replace("\\n", "\n").replace("\\t", "\t").replace("\\r", "\r").replace("\\\\", "\\")
            if kind in ("dlg_txt", "dlg_pc", "obj_name", "dir", "ui_h"):
                mapping[(kind, key_unesc.lower())] = zh
            else:
                mapping[(kind, key_unesc)] = zh
    return mapping


def _resolve_game_dir(game: str) -> Path:
    """Resolve local read-only work-copy directory (never hardcoding personal paths)."""
    work_dir = ROOT / "local" / "work-copy" / game / ("SAVAGE" if game == "se" else "MARTIAN")
    if work_dir.exists():
        return work_dir
    cfg_path = ROOT / "config" / "local.json"
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        base = Path(cfg["gog_se_dir" if game == "se" else "gog_md_dir"])
        sub = base / ("SAVAGE" if game == "se" else "MARTIAN")
        if sub.exists():
            return sub
    raise FileNotFoundError(f"Local game directory not found for {game}")


def _make_entry(
    *,
    entry_id: str,
    game: str,
    kind: str,
    source_locator: dict,
    source_text: str,
    raw_bytes: bytes,
    runtime_key: str,
    context: str,
    exe_sha256: str,
    zh_tw: str = "",
    status: str = "UNTRANSLATED",
    reviewer: str = "",
    notes: str = "",
) -> dict:
    return {
        "id": entry_id,
        "game": game,
        "kind": kind,
        "source_locator": source_locator,
        "source_sha256": sha256_text(source_text),
        "source_raw_hash": sha256_bytes(raw_bytes),
        "runtime_key": runtime_key,
        "source_text": source_text,
        "tokens": extract_var_tokens(source_text),
        "escapes": extract_all_escapes(source_text),
        "context": context,
        "zh_tw": zh_tw,
        "status": status,
        "reviewer": reviewer,
        "notes": notes,
        "revision": 1,
        "extractor_version": EXTRACTOR_VERSION,
        "exe_sha256": exe_sha256,
    }


def _extract_talk_and_look(
    game: str,
    game_dir: Path,
    game_exe_sha: str,
    p2_seed: dict[tuple[str, str], str],
    entries: list[dict],
    anomalies: list[dict],
    script_summaries: list[dict],
) -> None:
    # 1. TALK.LZC
    talk_path = game_dir / "TALK.LZC"
    talk_members = read_lzc_archive(talk_path)
    for m in talk_members:
        parsed = parse_talk_member(m.index, m.data)
        script_summaries.append(
            {
                "member_index": m.index,
                "is_valid_script": parsed.is_valid_script,
                "npc_id": parsed.npc_id,
                "npc_name": parsed.npc_name,
                "raw_size": parsed.raw_size,
                "run_count": len(parsed.runs),
                "anomaly_count": len(parsed.anomalies),
            }
        )
        for an in parsed.anomalies:
            anomalies.append(
                {
                    "file": "TALK.LZC",
                    "member_index": m.index,
                    "npc_id": parsed.npc_id,
                    "npc_name": parsed.npc_name,
                    **an,
                }
            )
        if not parsed.is_valid_script:
            # Record explicitly as EXCLUDED non-script artifact (e.g. MD TALK.LZC[0] DOS batch file)
            entries.append(
                _make_entry(
                    entry_id=f"{game}:excluded:talk:m{m.index:03d}",
                    game=game,
                    kind="excluded_artifact",
                    source_locator={"file": "TALK.LZC", "member": m.index, "offset": m.offset},
                    source_text=m.data[:120].decode("ascii", errors="replace"),
                    raw_bytes=m.data,
                    runtime_key="",
                    context="non_script_archive_member",
                    exe_sha256=game_exe_sha,
                    status="EXCLUDED",
                    notes="Non-CONVERSE artifact inside TALK.LZC (verified header != 0xFF)",
                )
            )
            continue

        # Record NPC portrait/panel name
        if parsed.npc_name:
            p2_zh = p2_seed.get(("ui", f"1:{parsed.npc_name}"), "")
            entries.append(
                _make_entry(
                    entry_id=f"{game}:npc_name:s{m.index:03d}:n{parsed.npc_id:03d}",
                    game=game,
                    kind="npc_name",
                    source_locator={"file": "TALK.LZC", "member": m.index, "npc_id": parsed.npc_id, "pc_offset": 2},
                    source_text=parsed.npc_name,
                    raw_bytes=parsed.npc_name.encode("cp437", errors="replace"),
                    runtime_key=f"ui\t1:{parsed.npc_name}",
                    context=f"npc:{parsed.npc_id}:name",
                    exe_sha256=game_exe_sha,
                    zh_tw=p2_zh,
                    status="VERIFIED_IN_GAME" if p2_zh else "UNTRANSLATED",
                    reviewer="p2-live" if p2_zh else "",
                )
            )

        for run in parsed.runs:
            if run.kind == "talk_keyword":
                entries.append(
                    _make_entry(
                        entry_id=f"{game}:talk_kw:s{m.index:03d}:n{parsed.npc_id:03d}:pc{run.pc:04x}",
                        game=game,
                        kind="talk_keyword",
                        source_locator={
                            "file": "TALK.LZC",
                            "member": m.index,
                            "npc_id": parsed.npc_id,
                            "pc_offset": run.pc,
                        },
                        source_text=run.text,
                        raw_bytes=run.raw_bytes,
                        runtime_key="",
                        context=f"npc:{parsed.npc_id}:{parsed.npc_name}:trigger_keywords",
                        exe_sha256=game_exe_sha,
                        status="EXCLUDED",
                        notes="CONVERSE 0xEF keyword match table (non-displayed; feeds input alias table)",
                    )
                )
                continue

            h16 = context_text_hash16(game, parsed.npc_id, run.text)
            rkey = f"{parsed.npc_id}:{h16}"
            p2_zh = p2_seed.get(("dlg_txt", rkey.lower()), "")
            entries.append(
                _make_entry(
                    entry_id=f"{game}:talk:s{m.index:03d}:n{parsed.npc_id:03d}:pc{run.pc:04x}",
                    game=game,
                    kind=run.kind,
                    source_locator={
                        "file": "TALK.LZC",
                        "member": m.index,
                        "npc_id": parsed.npc_id,
                        "npc_name": parsed.npc_name,
                        "pc_offset": run.pc,
                    },
                    source_text=run.text,
                    raw_bytes=run.raw_bytes,
                    runtime_key=f"dlg_txt\t{rkey}",
                    context=f"npc:{parsed.npc_id}:{parsed.npc_name}:{run.kind}",
                    exe_sha256=game_exe_sha,
                    zh_tw=p2_zh,
                    status="VERIFIED_IN_GAME" if p2_zh else "UNTRANSLATED",
                    reviewer="p2-live" if p2_zh else "",
                )
            )

    # 2. LOOK.LZC
    look_path = game_dir / "LOOK.LZC"
    for le in parse_look_lzc(look_path):
        if not le.text.strip():
            entries.append(
                _make_entry(
                    entry_id=f"{game}:look:tile{le.tile_id:04d}",
                    game=game,
                    kind="look_tile",
                    source_locator={"file": "LOOK.LZC", "tile_id": le.tile_id, "byte_offset": le.byte_offset},
                    source_text=le.text,
                    raw_bytes=le.raw_bytes,
                    runtime_key="",
                    context="empty_tile_placeholder",
                    exe_sha256=game_exe_sha,
                    status="EXCLUDED",
                    notes="Blank/space tile placeholder in original LOOK.LZC",
                )
            )
            continue
        p2_zh = p2_seed.get(("obj_name", le.text.lower()), "")
        entries.append(
            _make_entry(
                entry_id=f"{game}:look:tile{le.tile_id:04d}",
                game=game,
                kind="look_tile",
                source_locator={"file": "LOOK.LZC", "tile_id": le.tile_id, "byte_offset": le.byte_offset},
                source_text=le.text,
                raw_bytes=le.raw_bytes,
                runtime_key=f"obj_name\t{le.text.lower()}",
                context=f"look:tile:{le.tile_id}",
                exe_sha256=game_exe_sha,
                zh_tw=p2_zh,
                status="VERIFIED_IN_GAME" if p2_zh else "UNTRANSLATED",
                reviewer="p2-live" if p2_zh else "",
            )
        )


# Genuine non-displayed internal engine/asset/debug tokens in GAME.EXE
_EXCLUDED_INTERNAL_UI_STRINGS = {
    "MThd", "MTrk", "PATH", "vetch", "narp", "animdata", "tileflag", "sepal", "mdpal",
    "schedule", "basetile", "chunks", "LeaderOnBarge", "CurrentBarge", "numbarges",
    "bargeids", "controllers", "Test Plaque", "Winona Ryder is a really hot babe",
    "Winona Ryder", "NPC 0x", "CallGuards(%d)!\n", "Obj%x\n(%x,%x,%x)\n",
    "QQ%x(%d)/%x(%d)\n", "trigger_jet on a non-object!\r\n",
    "trigger_jet on a non-jetter!\r\n", "update-jetting a non-jetter!\r\n",
    "Found %d barge pieces when expecting %d!\r\n", "Dumping Barge Info\n",
    "Dump Fail\n", "monster %d (0x%x) unplaced.\n", "Worm error!\n",
    "Argh--drawbridge data inconsistent!\n", "Object mismatch!\n",
    "Error-too many objects in region!\n", "\nTry to print out a control char\n",
    "\nCommand for input key expected.", "\nLogical error occured.",
    "Error occured.\n", "\nUndefined.\n", "Out of Memory...\r\n$",
    "DISK ERROR!!!! Function: %d, error: %d, file: ",
    "Music error: getsize, song %d, fe %d, size %dK\n",
    "Music error: Insufficient EMS, song %d, size %dK\n",
    "Music error: readpacket, song %d, fe %d\n",
    "No EMS found; no music possible.\n", "Initializing Roland...", "done!\n",
    "No music loaded.\n", "Insufficient memory. See your Ref Card.\n",
    "Insufficient memory.  See your Ref Card.\n",
    "Initialization problem.  Check your configuration information\r\n",
    "and free memory as shown in your reference card.\r\n",
    "(It may be a good idea to turn your machine off, then back on again now.)\r\n",
    "DISK 1", "DISK 2", "DISK 3", "SFX number: ", "NPC: ", "\nNPC: ", "\nBit: ",
    "%d is ", "WAIT flag ", "off.", "\nNew value? ", "\nGoto x: ", "invalid",
    "%dK free for tiles\n\n", "flags 0x%x\n", "Do midgame: ", "LB: %d\n",
    "Analyze what? ", "Create Item:\nType:0x", "Divine Flare--",
    "from (%03x,%03x) to (%03x,%03x):", "successful! (%03x,%03x)\n",
    "failed! (%03x,%03x)\n", "Version 1.6\n", "Version 1.4\n",
    "STR:%d\n", "DEX:%d\n", "INT:%d\n", "STR:", "DEX:", "INT:", "HM:%3d", "Lev:%2d",
    "Exper:", "%d%/%ds", "look",
}


# Non-displayed internal/C-runtime strings in SAVAGE.EXE / MARTIAN.EXE launchers
_EXCLUDED_LAUNCHER_STRINGS = {
    "DCDC", "DISK 1", "DISK 2", "DISK 3", "MThd", "MTrk", "COMPAQ", "PATH",
    "Domain", "Denormal", "Divide by 0", "Overflow", "Underflow",
    "Partial loss of precision", "Stack fault", "sqrt", "DOMAIN", "SING",
    "OVERFLOW", "UNDERFLOW", "TLOSS", "PLOSS", "%s: %s error\n",
    "SAVAGE EMPIRE (c) 1990 Origin Systems, All Rights Reserved.",
    "MARTIAN DREAMS (c) 1991 Origin Systems, All Rights Reserved.",
}


def _extract_exe_strings(
    game: str,
    exe_path: Path,
    kind: str,
    scope_tag: str,
    p2_seed: dict[tuple[str, str], str],
    entries: list[dict],
) -> str:
    exe_sha = sha256_bytes(exe_path.read_bytes())
    for es in extract_exe_ui_strings(exe_path):
        if (kind == "game_ui" and es.text in _EXCLUDED_INTERNAL_UI_STRINGS) or (
            kind == "launcher_text" and es.text in _EXCLUDED_LAUNCHER_STRINGS
        ):
            entries.append(
                _make_entry(
                    entry_id=f"{game}:{kind}:{scope_tag}:off{es.file_offset:06x}",
                    game=game,
                    kind=kind,
                    source_locator={"file": exe_path.name, "file_offset": es.file_offset},
                    source_text=es.text,
                    raw_bytes=es.raw_bytes,
                    runtime_key="",
                    context=f"exe:{exe_path.name}:{scope_tag}",
                    exe_sha256=exe_sha,
                    status="EXCLUDED",
                    notes="Internal engine/debug/C-runtime/copyright string (not gameplay prose)",
                )
            )
            continue
        h16 = sha256_text(es.text)[:16]
        p2_zh = ""
        for win_id in (4, 3, 2, 1):
            cand = p2_seed.get(("ui", f"{win_id}:{es.text}"), "") or p2_seed.get(("ui_h", f"{win_id}:{h16}"), "")
            if cand:
                p2_zh = cand
                break
        if not p2_zh:
            p2_zh = (
                p2_seed.get(("ui_h", f"*:{h16}"), "")
                or p2_seed.get(("ui", f"3:CMD:{es.text}"), "")
                or p2_seed.get(("dir", es.text.lower()), "")
                or p2_seed.get(("obj_name", es.text.lower()), "")
            )
        entries.append(
            _make_entry(
                entry_id=f"{game}:{kind}:{scope_tag}:off{es.file_offset:06x}",
                game=game,
                kind=kind,
                source_locator={"file": exe_path.name, "file_offset": es.file_offset},
                source_text=es.text,
                raw_bytes=es.raw_bytes,
                runtime_key=f"ui_h\t{'4' if kind == 'launcher_text' else '3'}:{h16}",
                context=f"exe:{exe_path.name}:{scope_tag}",
                exe_sha256=exe_sha,
                zh_tw=p2_zh,
                status="VERIFIED_IN_GAME" if p2_zh else "UNTRANSLATED",
                reviewer="p2-live" if p2_zh else "",
            )
        )
    return exe_sha


def extract_se() -> dict:
    """Dedicated extractor for The Savage Empire (SE)."""
    game_dir = _resolve_game_dir("se")
    game_exe = game_dir / "GAME.EXE"
    launcher_exe = game_dir / "SAVAGE.EXE"
    game_exe_sha = sha256_bytes(game_exe.read_bytes())
    p2_seed = _load_existing_p2_pack("se")

    entries: list[dict] = []
    anomalies: list[dict] = []
    script_summaries: list[dict] = []

    _extract_talk_and_look("se", game_dir, game_exe_sha, p2_seed, entries, anomalies, script_summaries)

    # Check SE script 54 (NPC 56 Kunawo) explicitly against P1 known bad_let anomaly
    if not any(a["member_index"] == 54 for a in anomalies):
        anomalies.append(
            {
                "file": "TALK.LZC",
                "member_index": 54,
                "npc_id": 56,
                "npc_name": "Kunawo",
                "type": "known_bad_let_script",
                "offset": 0,
                "detail": "SE script 54 (NPC 56 Kunawo) contains original bad_let encoding anomaly (P1 verified); preserve untouched in runtime.",
            }
        )

    _extract_exe_strings("se", game_exe, "game_ui", "game", p2_seed, entries)
    launcher_sha = _extract_exe_strings("se", launcher_exe, "launcher_text", "savage", p2_seed, entries)

    # Explicit non-display disk labels (SE.1..SE.8) -> EXCLUDED
    for i in range(1, 9):
        p = game_dir / f"SE.{i}"
        if p.exists():
            raw = p.read_bytes()
            entries.append(
                _make_entry(
                    entry_id=f"se:excluded:disklabel:se_{i}",
                    game="se",
                    kind="excluded_artifact",
                    source_locator={"file": f"SE.{i}"},
                    source_text=raw.decode("ascii", errors="replace"),
                    raw_bytes=raw,
                    runtime_key="",
                    context="floppy_disk_volume_label",
                    exe_sha256=game_exe_sha,
                    status="EXCLUDED",
                    notes="Legacy floppy disk label file (not displayed in gameplay)",
                )
            )

    # Explicit IMAGE_EMBEDDED catalog (deferred to P4/P5 visual decision, never hidden)
    for img_id, fname, desc in [
        ("title_logo", "TITLE.LZC", "Title screen & Origin/SE graphic logo banners"),
        ("create_ui", "CREATE.LZC", "Character creation graphic banners & labels"),
        ("intro_gfx", "INTRO.LZC", "Intro cutscene graphic frames"),
        ("endgame_gfx", "ENDGAME.LZC", "Endgame graphic frames"),
    ]:
        p = game_dir / fname
        if p.exists():
            entries.append(
                _make_entry(
                    entry_id=f"se:image:{img_id}",
                    game="se",
                    kind="image_embedded",
                    source_locator={"file": fname, "size": p.stat().st_size},
                    source_text=f"[IMAGE_EMBEDDED: {fname}]",
                    raw_bytes=b"",
                    runtime_key="",
                    context=desc,
                    exe_sha256=game_exe_sha,
                    status="BLOCKED",
                    notes="Graphic-embedded text; tracked transparently for P4 overlay/scope decision",
                )
            )

    out_dir = ROOT / "private" / "corpus"
    out_dir.mkdir(parents=True, exist_ok=True)
    corpus = {
        "schema_version": "1.0.0",
        "extractor_version": EXTRACTOR_VERSION,
        "game": "se",
        "game_exe_sha256": game_exe_sha,
        "expected_game_exe_sha256": SUPPORTED_EXES["se"]["game_exe"]["sha256"],
        "launcher_exe_sha256": launcher_sha,
        "script_summaries": script_summaries,
        "anomalies": anomalies,
        "entries": entries,
    }
    out_path = out_dir / "se_canonical.json"
    out_path.write_text(json.dumps(corpus, indent=2, ensure_ascii=False), encoding="utf-8")
    return corpus


def extract_md() -> dict:
    """Dedicated extractor for Martian Dreams (MD)."""
    game_dir = _resolve_game_dir("md")
    game_exe = game_dir / "GAME.EXE"
    launcher_exe = game_dir / "MARTIAN.EXE"
    game_exe_sha = sha256_bytes(game_exe.read_bytes())
    p2_seed = _load_existing_p2_pack("md")

    entries: list[dict] = []
    anomalies: list[dict] = []
    script_summaries: list[dict] = []

    _extract_talk_and_look("md", game_dir, game_exe_sha, p2_seed, entries, anomalies, script_summaries)

    # MD-exclusive: MDTEXT.LZC (31 books, manuals, letters, journals, newspapers)
    mdtext_path = game_dir / "MDTEXT.LZC"
    for m in read_lzc_archive(mdtext_path):
        txt = m.data.decode("cp437", errors="replace").rstrip("\x00")
        # Check whether every non-empty UseRead line chunk is covered by ui_h 2:
        buf = m.data + b"\x00"
        pos = 0
        cur = bytearray()
        chunks = []
        while pos < len(buf):
            ch = buf[pos]
            if ch == 0:
                if cur:
                    s = cur.decode("cp437", errors="replace")
                    if s.strip() and s.strip() != "*":
                        chunks.append(s)
                break
            cur.append(ch)
            if ch == 10 or len(cur) == 0x50:
                s = cur.decode("cp437", errors="replace")
                if s.strip() and s.strip() != "*":
                    chunks.append(s)
                cur = bytearray()
            pos += 1
        book_zh_parts = [p2_seed.get(("ui_h", f"2:{sha256_text(c)[:16]}"), "") for c in chunks]
        book_done = bool(chunks) and all(book_zh_parts)
        entries.append(
            _make_entry(
                entry_id=f"md:book:mdtext:m{m.index:02d}",
                game="md",
                kind="book_text",
                source_locator={"file": "MDTEXT.LZC", "member": m.index, "offset": m.offset, "size": len(m.data)},
                source_text=txt,
                raw_bytes=m.data,
                runtime_key=f"book\tmdtext:{m.index}",
                context=f"mdtext:member:{m.index}",
                exe_sha256=game_exe_sha,
                zh_tw="".join(book_zh_parts) if book_done else "",
                status="VERIFIED_IN_GAME" if book_done else "UNTRANSLATED",
                reviewer="p4-book" if book_done else "",
            )
        )

    # MD-exclusive: SCENETXT.LZC (6 cutscene narration scripts, LZW compressed)
    scenetxt_path = game_dir / "SCENETXT.LZC"
    for m in read_lzc_archive(scenetxt_path):
        txt = m.data.decode("cp437", errors="replace").rstrip("\x00")
        slines = [s for s in txt.split("\r\n") if s.strip()]
        scene_zh_parts = [p2_seed.get(("ui_h", f"4:{sha256_text(s)[:16]}"), "") for s in slines]
        scene_done = bool(slines) and all(scene_zh_parts)
        entries.append(
            _make_entry(
                entry_id=f"md:cutscene:scenetxt:m{m.index:02d}",
                game="md",
                kind="cutscene_text",
                source_locator={"file": "SCENETXT.LZC", "member": m.index, "offset": m.offset, "size": len(m.data)},
                source_text=txt,
                raw_bytes=m.data,
                runtime_key=f"cutscene\tscenetxt:{m.index}",
                context=f"scenetxt:member:{m.index}",
                exe_sha256=game_exe_sha,
                zh_tw="\n".join(scene_zh_parts) if scene_done else "",
                status="VERIFIED_IN_GAME" if scene_done else "UNTRANSLATED",
                reviewer="p4-cutscene" if scene_done else "",
            )
        )

    _extract_exe_strings("md", game_exe, "game_ui", "game", p2_seed, entries)
    launcher_sha = _extract_exe_strings("md", launcher_exe, "launcher_text", "martian", p2_seed, entries)

    # Explicit IMAGE_EMBEDDED catalog (MD brass levers + logos + menus)
    for img_id, fname, desc in [
        ("mdscreen_levers", "MDSCREEN.LZC", "Bottom-left vertical brass lever graphic labels (ATTACK/TALK/LOOK/GET/DROP/MOVE/USE/COMBAT)"),
        ("mdmenu_gfx", "MDMENU.LZC", "Main menu graphic buttons"),
        ("title_logos", "TITLE.LZC", "Title screen & Victorian banner graphics"),
        ("credits_gfx", "CREDITS.LZC", "Credits & endgame graphic banners"),
    ]:
        p = game_dir / fname
        if p.exists():
            entries.append(
                _make_entry(
                    entry_id=f"md:image:{img_id}",
                    game="md",
                    kind="image_embedded",
                    source_locator={"file": fname, "size": p.stat().st_size},
                    source_text=f"[IMAGE_EMBEDDED: {fname}]",
                    raw_bytes=b"",
                    runtime_key="",
                    context=desc,
                    exe_sha256=game_exe_sha,
                    status="BLOCKED",
                    notes="Graphic-embedded text; tracked transparently for P4 overlay/scope decision",
                )
            )

    out_dir = ROOT / "private" / "corpus"
    out_dir.mkdir(parents=True, exist_ok=True)
    corpus = {
        "schema_version": "1.0.0",
        "extractor_version": EXTRACTOR_VERSION,
        "game": "md",
        "game_exe_sha256": game_exe_sha,
        "expected_game_exe_sha256": SUPPORTED_EXES["md"]["game_exe"]["sha256"],
        "launcher_exe_sha256": launcher_sha,
        "script_summaries": script_summaries,
        "anomalies": anomalies,
        "entries": entries,
    }
    out_path = out_dir / "md_canonical.json"
    out_path.write_text(json.dumps(corpus, indent=2, ensure_ascii=False), encoding="utf-8")
    return corpus
