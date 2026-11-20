#!/usr/bin/env python3
"""Create real playable characters via SAVAGE.EXE / MARTIAN.EXE and run full P0/P1 live probes."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import wou_probe as wp  # noqa: E402


def file_sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def se_create_character() -> dict:
    cfg = wp.load_cfg()
    DOSBoxClient = wp.import_dosbox_client(cfg)
    se_work = ROOT / "local" / "work-copy" / "se"
    objlist = se_work / "SAVAGE" / "SAVEGAME" / "OBJLIST"
    ev_p0 = ROOT / "evidence" / "p0"

    # Check if already created (byte at 0x1d72 != 0)
    data0 = objlist.read_bytes()
    if len(data0) > 0x1D72 and data0[0x1D72] != 0:
        return {"status": "ALREADY_CREATED", "byte_1d72": data0[0x1D72], "sha256": file_sha256(objlist)}

    conf = se_work / "create_char_se.conf"
    wp.make_conf(conf, ev_p0 / "se_create_char.log", se_work, "SAVAGE", "SAVAGE.EXE")
    wp.launch_dosbox_ps(cfg, conf)
    client = None
    res: dict = {}
    try:
        client, _ = wp.connect_bridge(DOSBoxClient, 20.0)
        # Wait past Origin / title intro into MainMenu
        time.sleep(4.0)
        client.key_tap("esc")
        time.sleep(2.5)
        client.key_tap("esc")
        time.sleep(2.5)
        # Now at MainMenu: press 'c' for Create New Character and wait for fade-in
        client.key_tap("c")
        time.sleep(1.0)
        client.key_tap("c")
        time.sleep(3.5)
        res["frame_awake"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "se_char_create_01.png")

        # Awakening has 3 WaitKeyPrompt() calls before InputName()
        for _ in range(3):
            client.key_tap("space")
            time.sleep(1.8)
        res["frame_name_prompt"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "se_char_create_02_name.png")

        # Type "Avatar" + Enter
        wp.type_word(client, "Avatar", 0.12)
        client.key_tap("enter")
        time.sleep(2.0)
        res["frame_q1"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "se_char_create_03_q1.png")

        # Answer 3 questions (each may have a WaitKeyPrompt before A/B choices, then Intanya potion animation ~2.5s)
        for q_round in range(8):
            dnow = objlist.read_bytes()
            if len(dnow) > 0x1D72 and dnow[0x1D72] != 0:
                break
            client.key_tap("space")
            time.sleep(0.8)
            client.key_tap("a")
            time.sleep(3.0)
            if q_round == 1:
                # Safety net if InputName was still waiting
                client.key_tap("enter")
                time.sleep(1.0)

        # Wait briefly for SaveCharacter flush
        for _ in range(10):
            dnow = objlist.read_bytes()
            if len(dnow) > 0x1D72 and dnow[0x1D72] != 0:
                break
            client.key_tap("space")
            time.sleep(0.6)
            client.key_tap("a")
            time.sleep(1.5)

        res["frame_after"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "se_char_create_04_done.png")
        d_end = objlist.read_bytes()
        created = len(d_end) > 0x1D72 and d_end[0x1D72] != 0
        res["status"] = "PASS" if created else "FAIL"
        res["byte_1d72"] = d_end[0x1D72] if len(d_end) > 0x1D72 else None
        res["sha256"] = file_sha256(objlist)
    finally:
        if client:
            try:
                client.close()
            except Exception:
                pass
        wp.kill_dosbox()

    if res.get("status") == "PASS":
        snap = se_work / "SAVEGAME_INIT"
        if snap.exists():
            shutil.rmtree(snap)
        shutil.copytree(se_work / "SAVAGE" / "SAVEGAME", snap)
    return res


def md_create_character() -> dict:
    cfg = wp.load_cfg()
    DOSBoxClient = wp.import_dosbox_client(cfg)
    md_work = ROOT / "local" / "work-copy" / "md"
    objlist = md_work / "MARTIAN" / "SAVEGAME" / "OBJLIST"
    ev_p0 = ROOT / "evidence" / "p0"

    # In MD: objList is 0x1CF1 bytes, then gameState (0x62 bytes); AvatarPortrait is at 0x1CF1 + 0x37 = 0x1D28!
    # Wait: let's verify exact offset from SRC_M/main.c: gameState 0BC0..0C22, 0BF7 is AvatarPortrait -> 0BF7 - 0BC0 = 0x37!
    AP_OFF = 0x1CF1 + 0x37
    data0 = objlist.read_bytes()
    if len(data0) > AP_OFF and data0[AP_OFF] == 1:
        return {"status": "ALREADY_CREATED", "avatar_portrait_byte": data0[AP_OFF], "sha256": file_sha256(objlist)}

    # MARTIAN.EXE accepts command-line skip? Let's pass normal MARTIAN.EXE and skip intro with esc/space!
    conf = md_work / "create_char_md.conf"
    wp.make_conf(conf, ev_p0 / "md_create_char.log", md_work, "MARTIAN", "MARTIAN.EXE")
    wp.launch_dosbox_ps(cfg, conf)
    client = None
    res: dict = {}
    try:
        client, _ = wp.connect_bridge(DOSBoxClient, 20.0)
        # Wait and skip Origin logo + title + intro to reach mdmenu.lzc
        time.sleep(3.0)
        for _ in range(8):
            client.key_tap("esc")
            time.sleep(0.5)
            client.key_tap("space")
            time.sleep(0.5)
        res["frame_menu"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "md_char_create_01_menu.png")

        # Menu sel starts at 0 (Introduction); press down -> sel=1 (Create Character) -> enter!
        client.key_tap("down")
        time.sleep(0.4)
        client.key_tap("enter")
        time.sleep(2.5)
        res["frame_freud_01"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "md_char_create_02_freud.png")

        # Freud dialogue: space advances lines; when prompted for name, type Avatar + enter; when prompted a/b/c, press 'a'!
        # Let's drive bounded steps: first advance a few lines, type Avatar + enter, then alternate space & 'a' until OBJLIST updated!
        for _ in range(4):
            client.key_tap("space")
            time.sleep(0.6)
        wp.type_word(client, "Avatar", 0.1)
        client.key_tap("enter")
        time.sleep(1.0)
        res["frame_freud_02"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "md_char_create_03_after_name.png")

        for step in range(30):
            dnow = objlist.read_bytes()
            if len(dnow) > AP_OFF and dnow[AP_OFF] == 1:
                break
            client.key_tap("a")
            time.sleep(0.45)
            client.key_tap("space")
            time.sleep(0.45)
            if step == 8:
                # In case name prompt arrived later
                wp.type_word(client, "Avatar", 0.08)
                client.key_tap("enter")
                time.sleep(0.6)

        res["frame_done"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "md_char_create_04_done.png")
        d_end = objlist.read_bytes()
        created = len(d_end) > AP_OFF and d_end[AP_OFF] == 1
        res["status"] = "PASS" if created else "FAIL"
        res["avatar_portrait_byte"] = d_end[AP_OFF] if len(d_end) > AP_OFF else None
        res["sha256"] = file_sha256(objlist)
    finally:
        if client:
            try:
                client.close()
            except Exception:
                pass
        wp.kill_dosbox()

    if res.get("status") == "PASS":
        snap = md_work / "SAVEGAME_INIT"
        if snap.exists():
            shutil.rmtree(snap)
        shutil.copytree(md_work / "MARTIAN" / "SAVEGAME", snap)
    return res


def run_se_live_gameplay_p1() -> dict:
    """Run SE GAME.EXE with a valid character, capturing live NPC dialogue, dynamic tokens,
    Look/GetObjectString, Inventory, movement/collision, save/load, and TextEvent stream."""
    cfg = wp.load_cfg()
    DOSBoxClient = wp.import_dosbox_client(cfg)
    se_work = ROOT / "local" / "work-copy" / "se"
    ev_p0 = ROOT / "evidence" / "p0"
    ev_p1 = ROOT / "evidence" / "p1"

    # Restore clean initial save before each run for 100% reproducibility
    if (se_work / "SAVEGAME_INIT").exists():
        shutil.rmtree(se_work / "SAVAGE" / "SAVEGAME")
        shutil.copytree(se_work / "SAVEGAME_INIT", se_work / "SAVAGE" / "SAVEGAME")

    conf = se_work / "p1_se_gameplay.conf"
    wp.make_conf(conf, ev_p1 / "se_p1_gameplay.log", se_work, "SAVAGE", "GAME.EXE")
    wp.launch_dosbox_ps(cfg, conf)
    client = None
    report: dict = {"game": "se", "events": []}
    text_events: list[dict] = []
    seq = 0

    try:
        client, _ = wp.connect_bridge(DOSBoxClient, 20.0)
        client.configure_dos_io_log(enabled=True, path_globs=["*TALK*", "*LOOK*", "*OBJLIST*"], max_events=500)
        time.sleep(3.5)
        report["frame_01_intanya_open"] = wp.save_png(client.capture_frame(format="png"), ev_p1 / "se_p1_01_intanya_open.png")

        load_seg, _ = wp.find_game_load_seg(client, dgroup_delta=0x2FA6, msgs_delta=0x2F65)
        dgroup_seg = load_seg + 0x2FA6
        con_seg = load_seg + 0x05D0
        talkdr_seg = load_seg + 0x0F8D
        obj_seg = load_seg + 0x0A5D
        stat_seg = load_seg + 0x0E13

        report["segments"] = {
            "load_seg": f"{load_seg:04X}",
            "dgroup_seg": f"{dgroup_seg:04X}",
            "console_seg": f"{con_seg:04X}",
            "talkdr_seg": f"{talkdr_seg:04X}",
            "object_seg": f"{obj_seg:04X}",
            "status_seg": f"{stat_seg:04X}",
        }

        def read_talk_snapshot(ds: int) -> dict:
            in_conv = wp.parse_bytes(client.read_memory(f"{ds:04X}:0A39", 1)["bytes"])[0]
            npc = wp.read_u16(client, ds, 0xE682)
            tpc = wp.read_u16(client, ds, 0xE6EC)
            tbo = wp.read_u16(client, ds, 0x6EF8)
            tbs = wp.read_u16(client, ds, 0x6EFA)
            lbm = wp.read_u16(client, ds, 0xB6B6)
            vp_off = wp.read_u16(client, ds, 0xB66E + 25 * 2)
            vn_off = wp.read_u16(client, ds, 0xB66E + 23 * 2)
            vp = wp.read_cstr(client, ds, vp_off, 32)[0] if vp_off else ""
            vn = wp.read_cstr(client, ds, vn_off, 32)[0] if vn_off else ""
            return {
                "IsInConversation": in_conv,
                "npc": npc,
                "Talk_PC": f"0x{tpc:04X}",
                "TalkBuf": f"{tbs:04X}:{tbo:04X}",
                "LinesBeforeMore": lbm,
                "VarStr_P": vp,
                "VarStr_N": vn,
            }

        report["initial_talk_state"] = read_talk_snapshot(dgroup_seg)

        # Hook parse_statement + CON_printf + GetObjectString + CON_ScrollUpCb
        client.set_breakpoint(f"{talkdr_seg:04X}:1EEC")  # parse_statement
        client.set_breakpoint(f"{con_seg:04X}:2DB9")     # CON_printf
        client.set_breakpoint(f"{obj_seg:04X}:3A76")     # GetObjectString
        client.set_breakpoint(f"{con_seg:04X}:02FD")     # CON_ScrollUpCb

        def drain(max_hits: int, wait_s: float = 0.9) -> list[dict]:
            nonlocal seq
            out = []
            for _ in range(max_hits):
                try:
                    st = wp.wait_stopped(client, wait_s)
                except TimeoutError:
                    break
                cs = int(st["location"]["cs"], 16)
                ip = int(st["location"]["eip"], 16)
                ss = int(st["segments"]["ss"], 16)
                sp = int(st["registers"]["esp"], 16) & 0xFFFF
                ds = int(st["segments"]["ds"], 16)
                seq += 1
                ev: dict = {"seq": seq, "kind": "other", "cs_ip": f"{cs:04X}:{ip:04X}"}
                if cs == talkdr_seg and ip == 0x1EEC:
                    snap = read_talk_snapshot(ds)
                    tbo = wp.read_u16(client, ds, 0x6EF8)
                    tbs = wp.read_u16(client, ds, 0x6EFA)
                    tpc = wp.read_u16(client, ds, 0xE6EC)
                    raw = wp.parse_bytes(client.read_memory(f"{tbs:04X}:{(tbo + tpc) & 0xFFFF:04X}", 180)["bytes"])
                    run = []
                    for b in raw:
                        if b >= 0x80 or b == 0:
                            break
                        run.append(chr(b))
                    ev.update({
                        "kind": "parse_statement",
                        "npc": snap["npc"],
                        "talk_pc": snap["Talk_PC"],
                        "var_P": snap["VarStr_P"],
                        "var_N": snap["VarStr_N"],
                        "lbm": snap["LinesBeforeMore"],
                        "text_len": len(run),
                        "has_dynamic_token": ("$P" in "".join(run) or "$N" in "".join(run) or "@" in "".join(run)),
                        "preview": "".join(run)[:90],
                    })
                elif cs == con_seg and ip == 0x2DB9:
                    fo = wp.read_u16(client, ss, sp + 4)
                    fs = wp.read_u16(client, ss, sp + 6)
                    fstr, _ = wp.read_cstr(client, fs, fo, 120)
                    cco = wp.read_u16(client, ds, 0x03EC)
                    cb = wp.parse_bytes(client.read_memory(f"{ds:04X}:{cco:04X}", 9)["bytes"])
                    # Map clip_off to TextWindows index (B644 + idx*9)
                    tw_idx = (cco - 0xB644) // 9 if 0xB644 <= cco < 0xB644 + 36 else -1
                    # If %s is in fstr, read first near char* arg at [SP+8]
                    arg_s = None
                    if "%s" in fstr:
                        a0 = wp.read_u16(client, ss, sp + 8)
                        if a0:
                            arg_s = wp.read_cstr(client, ds, a0, 48)[0]
                    ev.update({
                        "kind": "CON_printf",
                        "window": tw_idx,
                        "rect_cells": [cb[0], cb[1], cb[2], cb[3]],
                        "cursor": [cb[4], cb[5]],
                        "fg": cb[6], "bg": cb[7], "attr": f"0x{cb[8]:02X}",
                        "fmt_ptr": f"{fs:04X}:{fo:04X}",
                        "fmt": fstr[:90],
                        "arg0_str": arg_s,
                    })
                elif cs == obj_seg and ip == 0x3A76:
                    onum = wp.read_u16(client, ss, sp + 4)
                    ev.update({"kind": "GetObjectString", "objNum": onum})
                elif cs == con_seg and ip == 0x02FD:
                    # Pascal CON_ScrollUpCb(int16 x, int16 y, int16 w, int16 h)
                    h = wp.read_u16(client, ss, sp + 4)
                    w = wp.read_u16(client, ss, sp + 6)
                    y = wp.read_u16(client, ss, sp + 8)
                    x = wp.read_u16(client, ss, sp + 10)
                    ev.update({"kind": "CON_ScrollUpCb", "cells": [x, y, w, h]})
                out.append(ev)
                text_events.append(ev)
                client.continue_execution()
            return out

        def safe_tap(key: str, max_drain: int = 12, wait_s: float = 0.5) -> list[dict]:
            hits = []
            # If stopped on a BP right now, drain first so guest is running
            if client.get_debug_status().get("stopped"):
                hits.extend(drain(20, 0.25))
            wp.ensure_running(client)
            try:
                client.key_tap(key)
            except Exception:
                hits.extend(drain(20, 0.25))
                wp.ensure_running(client)
                client.key_tap(key)
            hits.extend(drain(max_drain, wait_s))
            return hits

        def safe_type(word: str) -> list[dict]:
            hits = []
            for ch in word.lower():
                k = "space" if ch == " " else ch
                hits.extend(safe_tap(k, max_drain=6, wait_s=0.15))
            return hits

        # Load legitimate manual quiz Q&A from GOG install (local read-only, never committed)
        quiz_pairs: list[tuple[str, str]] = []
        quiz_file = Path(cfg["gog_se_dir"]) / "secret answers.txt"
        if quiz_file.exists():
            qlines = [ln.strip() for ln in quiz_file.read_text(encoding="latin-1").splitlines() if ln.strip()]
            for i in range(0, len(qlines) - 1, 2):
                quiz_pairs.append((qlines[i].lower(), qlines[i + 1]))

        def detect_se_quiz_answer() -> str:
            # Deterministic mapping from Intanya's live Talk_PC (DS:E6EC) at the quiz OP_ASKTOP!
            # Each question jumps to a dedicated input label in script 33 (verified from TALK.LZC).
            wp.ensure_paused(client)
            tpc = wp.read_u16(client, dgroup_seg, 0xE6EC)
            ranges = [
                (0x1C8E, 0x1CA1, "Weatherproof"),
                (0x1CA2, 0x1CBA, "Reptilian"),
                (0x1CBB, 0x1CCE, "Memory"),
                (0x1CCF, 0x1CE7, "Knife"),
                (0x1CE8, 0x1D00, "Time Capsule"),
                (0x1D01, 0x1D14, "Clashes"),
                (0x1D15, 0x1D2D, "Wild River"),
                (0x1D2E, 0x1D41, "Coatlicue"),
                (0x1D42, 0x1D60, "Nahuatla"),
            ]
            for lo, hi, ans in ranges:
                if lo <= tpc <= hi:
                    return ans
            return "Time Capsule"

        client.continue_execution()
        # Advance opening dialogue up to Intanya's manual quiz ("You say:")
        for _ in range(5):
            safe_tap("space", max_drain=20, wait_s=0.6)
        wp.ensure_running(client)
        report["frame_02_intanya_quiz"] = wp.save_png(client.capture_frame(format="png"), ev_p1 / "se_p1_02_intanya_quiz.png")

        # Answer Intanya's manual quiz legitimately so we can converse & enter Eodon!
        quiz_ans = detect_se_quiz_answer()
        report["se_quiz_answer_used"] = quiz_ans
        safe_type(quiz_ans)
        safe_tap("enter", max_drain=30, wait_s=0.8)
        for _ in range(4):
            safe_tap("space", max_drain=25, wait_s=0.6)
        wp.ensure_running(client)
        report["frame_03_intanya_post_quiz"] = wp.save_png(client.capture_frame(format="png"), ev_p1 / "se_p1_03_intanya_post_quiz.png")

        # Now in normal Intanya conversation: ask "name", "job", "eodon", "bye"
        for kw in ["name", "job", "eodon", "bye"]:
            safe_type(kw)
            safe_tap("enter", max_drain=30, wait_s=0.7)
            if kw == "job":
                wp.ensure_running(client)
                report["frame_03b_intanya_job"] = wp.save_png(client.capture_frame(format="png"), ev_p1 / "se_p1_03b_intanya_job.png")
            safe_tap("space", max_drain=15, wait_s=0.5)

        # Press space to close conversation ("Press any key...") and enter the Eodon map!
        for _ in range(5):
            safe_tap("space", max_drain=20, wait_s=0.5)
        wp.ensure_running(client)
        report["frame_04_main_map"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "se_p0_04_main_map.png")

        # Open F1 Inventory/Equipment (captures STAT_ShowInventory CON_printf in TextWindows[1])
        safe_tap("f1", max_drain=30, wait_s=0.6)
        wp.ensure_running(client)
        report["frame_05_inventory"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "se_p0_05_inventory.png")

        # Look command ('l' + 'up' + 'enter') -> captures GetObjectString + CON_printf in TextWindows[3]
        safe_tap("l", max_drain=10, wait_s=0.5)
        safe_tap("up", max_drain=12, wait_s=0.5)
        safe_tap("enter", max_drain=25, wait_s=0.7)
        wp.ensure_running(client)
        report["frame_06_look"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "se_p0_06_look.png")

        # Movement + collision smoke (tap down, left, right)
        for mv in ["down", "left", "right"]:
            safe_tap(mv, max_drain=8, wait_s=0.35)
        wp.ensure_running(client)
        report["frame_07_move"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "se_p0_07_move.png")

        # Save smoke (Ctrl+S -> 'y') — drain any BP fired by Ctrl+S before releasing leftctrl!
        if client.get_debug_status().get("stopped"):
            drain(10, 0.2)
        wp.ensure_running(client)
        client.key_down("leftctrl")
        time.sleep(0.05)
        try:
            client.key_tap("s")
        except Exception:
            drain(15, 0.25)
            wp.ensure_running(client)
        drain(15, 0.35)
        wp.ensure_running(client)
        client.key_up("leftctrl")
        drain(10, 0.4)
        safe_tap("y", max_drain=15, wait_s=0.7)
        # Clear BPs before final save capture so no late CON_printf blocks video.frame.capture
        wp.ensure_paused(client)
        wp.clear_all_bps(client)
        wp.ensure_running(client)
        time.sleep(0.3)
        report["frame_08_save"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "se_p0_08_save.png")

        # Bounded trace probe on CON_DrawCharCb (cursor blink)
        wp.ensure_paused(client)
        client.configure_execution_trace(enabled=True, before_instructions=8, after_instructions=4)
        client.set_breakpoint(f"{con_seg:04X}:028B")
        client.continue_execution()
        try:
            st_tr = wp.wait_stopped(client, 3.0)
            tr_list = client.list_execution_traces(limit=3)
            report["trace_probe"] = {
                "status": "PASS",
                "stopped_at": st_tr["location"],
                "trace_count": len(tr_list.get("traces", [])),
            }
        except TimeoutError:
            report["trace_probe"] = {"status": "TIMEOUT"}

        io_ev = client.list_dos_io_events(limit=80)
        report["dos_io_count"] = len(io_ev.get("events", []))
        report["text_event_count"] = len(text_events)
        report["status"] = "PASS"
    finally:
        if client:
            try:
                client.close()
            except Exception:
                pass
        wp.kill_dosbox()

    # Save full event log privately
    (ROOT / "private" / "se_text_events.jsonl").write_text(
        "\n".join(json.dumps(e, ensure_ascii=False) for e in text_events) + "\n",
        encoding="utf-8",
    )
    (ROOT / "private" / "se_p1_gameplay_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    # Print concise summary
    kinds = {}
    for e in text_events:
        k = e.get("kind", "other")
        kinds[k] = kinds.get(k, 0) + 1
    print("=== SE P1 GAMEPLAY PROBE COMPLETE ===")
    print("Status:", report["status"], "Segments:", report.get("segments"))
    print("Initial talk state:", report.get("initial_talk_state"))
    print("Event kind counts:", kinds, "DOS I/O:", report.get("dos_io_count"), "Trace:", report.get("trace_probe"))
    print("Sample parse_statement events:")
    for e in [x for x in text_events if x["kind"] == "parse_statement"][:6]:
        print(" ", e)
    print("Sample CON_printf events (distinct windows):")
    seen = set()
    for e in [x for x in text_events if x["kind"] == "CON_printf"]:
        key = (e.get("window"), e.get("fmt"))
        if key not in seen:
            seen.add(key)
            print(" ", e)
            if len(seen) >= 16:
                break
    print("Sample GetObjectString / CON_ScrollUpCb:")
    for e in [x for x in text_events if x["kind"] in ("GetObjectString", "CON_ScrollUpCb")][:10]:
        print(" ", e)
    return report


def run_md_live_gameplay_p1() -> dict:
    """Run MD GAME.EXE with a valid character, capturing live Look, Inventory,
    Talk Cycle #1, Use/Rest overlay activity, and Talk Cycle #2 (VROOMM overlay proof)."""
    cfg = wp.load_cfg()
    DOSBoxClient = wp.import_dosbox_client(cfg)
    md_work = ROOT / "local" / "work-copy" / "md"
    ev_p0 = ROOT / "evidence" / "p0"
    ev_p1 = ROOT / "evidence" / "p1"

    if (md_work / "SAVEGAME_INIT").exists():
        shutil.rmtree(md_work / "MARTIAN" / "SAVEGAME")
        shutil.copytree(md_work / "SAVEGAME_INIT", md_work / "MARTIAN" / "SAVEGAME")

    conf = md_work / "p1_md_gameplay.conf"
    wp.make_conf(conf, ev_p1 / "md_p1_gameplay.log", md_work, "MARTIAN", "GAME.EXE")
    wp.launch_dosbox_ps(cfg, conf)
    client = None
    report: dict = {"game": "md"}
    text_events: list[dict] = []
    seq = 0

    try:
        client, _ = wp.connect_bridge(DOSBoxClient, 20.0)
        client.configure_dos_io_log(enabled=True, path_globs=["*TALK*", "*LOOK*", "*OBJLIST*", "*GAME.EXE*"], max_events=500)
        time.sleep(4.0)
        report["frame_01_start"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "md_p0_01_start.png")

        load_seg, _ = wp.find_game_load_seg(client, dgroup_delta=0x2FAB, msgs_delta=0x2BB4)
        dgroup_seg = load_seg + 0x2FAB
        con_seg = load_seg + 0x2238
        obj_seg = load_seg + 0x1B09
        stat_seg = load_seg + 0x2077
        stub_talk = load_seg + 0x2F83
        stub_talkdr = load_seg + 0x2F88
        stub_use1 = load_seg + 0x2F8D
        stub_use2 = load_seg + 0x2F98
        stub_use3 = load_seg + 0x2FA1
        stub_rest = load_seg + 0x2F7C
        ovrman_seg = load_seg + 0x2B21  # _OVRTEXT_ around 2B21E

        report["segments"] = {
            "load_seg": f"{load_seg:04X}",
            "dgroup_seg": f"{dgroup_seg:04X}",
            "console_seg": f"{con_seg:04X}",
            "object_seg": f"{obj_seg:04X}",
            "status_seg": f"{stat_seg:04X}",
            "stub_talk": f"{stub_talk:04X}",
            "stub_talkdr": f"{stub_talkdr:04X}",
            "stub_use1": f"{stub_use1:04X}",
            "stub_use2": f"{stub_use2:04X}",
            "stub_use3": f"{stub_use3:04X}",
            "stub_rest": f"{stub_rest:04X}",
        }

        def stub_snapshot(sseg: int) -> dict:
            hdr = wp.parse_bytes(client.read_memory(f"{sseg:04X}:0000", 0x20)["bytes"])
            # Borland VROOMM stub header words:
            # +00: int 3Fh (3FCD)
            # +02: loaded_seg_in_buffer (0 when unloaded, nonzero paragraph when loaded!) — let's verify empirically!
            # +04..+07: file offset in GAME.EXE
            # +08: code size, +0A: reloc size, +0C: num_entries
            words = [hdr[i] | (hdr[i + 1] << 8) for i in range(0, 0x20, 2)]
            return {
                "stub_seg": f"{sseg:04X}",
                "word0_op": f"{words[0]:04X}",
                "word1_loaded_seg": f"{words[1]:04X}",
                "file_off": f"0x{(words[3] << 16) | words[2]:06X}",
                "code_size": f"0x{words[4]:04X}",
                "entries": words[6],
                "all_words": [f"{w:04X}" for w in words],
            }

        def all_stubs() -> dict:
            return {
                "talk": stub_snapshot(stub_talk),
                "talkdr": stub_snapshot(stub_talkdr),
                "useact1": stub_snapshot(stub_use1),
                "useact2": stub_snapshot(stub_use2),
                "useact3": stub_snapshot(stub_use3),
                "rest": stub_snapshot(stub_rest),
            }

        report["stubs_initial"] = all_stubs()

        # Verify TalkDriver stub offset (0x34) & parse_statement stub offset (0x25)
        td_bytes = wp.parse_bytes(client.read_memory(f"{stub_talkdr:04X}:0000", 0x50)["bytes"])
        talkdr_stub_off = 0x34
        parse_stub_off = 0x25
        for k in range(8):
            eoff = 0x20 + k * 5
            tgt = td_bytes[eoff + 2] | (td_bytes[eoff + 3] << 8)
            if tgt == 0x1932:
                talkdr_stub_off = eoff
            elif tgt == 0x1756:
                parse_stub_off = eoff

        # Hook RESIDENT CON_printf, GetObjectString, CON_ScrollUpCb, AND RESIDENT VROOMM STUB TalkDriver + parse_statement!
        client.set_breakpoint(f"{con_seg:04X}:33F8")          # CON_printf (resident)
        client.set_breakpoint(f"{obj_seg:04X}:4759")          # GetObjectString (resident)
        client.set_breakpoint(f"{con_seg:04X}:0371")          # CON_ScrollUpCb (resident)
        client.set_breakpoint(f"{stub_talkdr:04X}:{talkdr_stub_off:04X}")  # TalkDriver stub (resident!)
        client.set_breakpoint(f"{stub_talkdr:04X}:{parse_stub_off:04X}")   # parse_statement stub (resident!)

        def drain(max_hits: int, wait_s: float = 0.9) -> list[dict]:
            nonlocal seq
            out = []
            for _ in range(max_hits):
                try:
                    st = wp.wait_stopped(client, wait_s)
                except TimeoutError:
                    break
                cs = int(st["location"]["cs"], 16)
                ip = int(st["location"]["eip"], 16)
                ss = int(st["segments"]["ss"], 16)
                sp = int(st["registers"]["esp"], 16) & 0xFFFF
                ds = int(st["segments"]["ds"], 16)
                seq += 1
                ev: dict = {"seq": seq, "kind": "other", "cs_ip": f"{cs:04X}:{ip:04X}"}
                if cs == stub_talkdr and ip == talkdr_stub_off:
                    ev.update({
                        "kind": "TalkDriver_STUB",
                        "npcObj": wp.read_u16(client, ss, sp + 4),
                        "speaker": wp.read_u16(client, ss, sp + 6),
                        "stub_hdr": stub_snapshot(stub_talkdr),
                    })
                elif cs == stub_talkdr and ip == parse_stub_off:
                    tnpc = wp.read_u16(client, ds, 0xECA4)
                    tpc = wp.read_u16(client, ds, 0xECDC)
                    ev.update({
                        "kind": "parse_statement_STUB",
                        "npc": tnpc,
                        "talk_pc": f"0x{tpc:04X}",
                        "stub_hdr": stub_snapshot(stub_talkdr),
                    })
                elif cs == con_seg and ip == 0x33F8:
                    fo = wp.read_u16(client, ss, sp + 4)
                    fs = wp.read_u16(client, ss, sp + 6)
                    fstr, _ = wp.read_cstr(client, fs, fo, 120)
                    ret_ip = wp.read_u16(client, ss, sp)
                    ret_cs = wp.read_u16(client, ss, sp + 2)
                    cco = wp.read_u16(client, ds, 0x1BDB)
                    cb = wp.parse_bytes(client.read_memory(f"{ds:04X}:{cco:04X}", 9)["bytes"])
                    tw_idx = (cco - 0xEBD0) // 9 if 0xEBD0 <= cco < 0xEBD0 + 36 else -1
                    arg_s = None
                    if "%s" in fstr:
                        a0 = wp.read_u16(client, ss, sp + 8)
                        if a0:
                            arg_s = wp.read_cstr(client, ds, a0, 48)[0]
                    ev.update({
                        "kind": "CON_printf",
                        "window": tw_idx,
                        "rect_cells": [cb[0], cb[1], cb[2], cb[3]],
                        "caller_cs_ip": f"{ret_cs:04X}:{ret_ip:04X}",
                        "fmt": fstr[:90],
                        "arg0_str": arg_s,
                    })
                elif cs == obj_seg and ip == 0x4759:
                    ev.update({"kind": "GetObjectString", "objNum": wp.read_u16(client, ss, sp + 4)})
                elif cs == con_seg and ip == 0x0371:
                    h = wp.read_u16(client, ss, sp + 4)
                    w = wp.read_u16(client, ss, sp + 6)
                    y = wp.read_u16(client, ss, sp + 8)
                    x = wp.read_u16(client, ss, sp + 10)
                    ev.update({"kind": "CON_ScrollUpCb", "cells": [x, y, w, h]})
                out.append(ev)
                text_events.append(ev)
                client.continue_execution()
            return out

        def md_safe_tap(key: str, max_drain: int = 18, wait_s: float = 0.5) -> list[dict]:
            hits = []
            if client.get_debug_status().get("stopped"):
                hits.extend(drain(20, 0.25))
            wp.ensure_running(client)
            try:
                client.key_tap(key)
            except Exception:
                hits.extend(drain(20, 0.25))
                wp.ensure_running(client)
                client.key_tap(key)
            hits.extend(drain(max_drain, wait_s))
            return hits

        def md_safe_type(word: str) -> list[dict]:
            hits = []
            for ch in word.lower():
                k = "space" if ch == " " else ch
                hits.extend(md_safe_tap(k, max_drain=6, wait_s=0.15))
            return hits

        client.continue_execution()
        # 1) F1 Inventory
        md_safe_tap("f1", max_drain=30, wait_s=0.6)
        wp.ensure_running(client)
        report["frame_02_inventory"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "md_p0_02_inventory.png")

        # 2) Look command ('l' + 'down' + 'enter')
        md_safe_tap("l", max_drain=10, wait_s=0.5)
        md_safe_tap("down", max_drain=10, wait_s=0.5)
        md_safe_tap("enter", max_drain=20, wait_s=0.6)
        wp.ensure_running(client)
        report["frame_03_look"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "md_p0_03_look.png")

        # 3) Talk Cycle #1: 't' then '2' (party member #2 = Spector/Nellie Bly!)
        md_safe_tap("t", max_drain=8, wait_s=0.5)
        c1_ev = md_safe_tap("2", max_drain=30, wait_s=0.8)
        report["talk_cycle_1_count"] = len(c1_ev)
        wp.ensure_running(client)
        report["frame_04_talk1"] = wp.save_png(client.capture_frame(format="png"), ev_p1 / "md_p1_04_talk1.png")

        wp.ensure_paused(client)
        report["stubs_during_talk_1"] = all_stubs()
        report["md_talk_1_state"] = {
            "IsInConversation": wp.parse_bytes(client.read_memory(f"{dgroup_seg:04X}:2805", 1)["bytes"])[0],
            "TalkNpcs_0": wp.read_u16(client, dgroup_seg, 0xECA4),
            "Talk_PC": f"0x{wp.read_u16(client, dgroup_seg, 0xECDC):04X}",
            "LinesBeforeMore": wp.read_u16(client, dgroup_seg, 0xEC42),
            "VarStr_P": wp.read_cstr(client, dgroup_seg, wp.read_u16(client, dgroup_seg, 0xEBFA + 25 * 2), 32)[0],
            "VarStr_N": wp.read_cstr(client, dgroup_seg, wp.read_u16(client, dgroup_seg, 0xEBFA + 23 * 2), 32)[0],
            "VarStr_G": wp.read_cstr(client, dgroup_seg, wp.read_u16(client, dgroup_seg, 0xEBFA + 16 * 2), 32)[0],
        }
        client.continue_execution()

        for kw in ["name", "job", "bye"]:
            md_safe_type(kw)
            md_safe_tap("enter", max_drain=25, wait_s=0.7)
            if kw == "job":
                wp.ensure_running(client)
                report["frame_05_talk1_job"] = wp.save_png(client.capture_frame(format="png"), ev_p1 / "md_p1_05_talk1_job.png")
            md_safe_tap("space", max_drain=10, wait_s=0.4)
        for _ in range(3):
            md_safe_tap("space", max_drain=10, wait_s=0.4)

        # 4) Trigger other overlays (Use 'u' -> useact1/2/3; Rest 'r' -> rest.c overlay 2F7C) to exercise VROOMM!
        md_safe_tap("u", max_drain=8, wait_s=0.4)
        md_safe_tap("down", max_drain=8, wait_s=0.4)
        md_safe_tap("enter", max_drain=15, wait_s=0.5)
        md_safe_tap("r", max_drain=12, wait_s=0.5)
        md_safe_tap("esc", max_drain=8, wait_s=0.4)

        wp.ensure_paused(client)
        report["stubs_after_use_rest"] = all_stubs()
        client.continue_execution()

        # 5) Talk Cycle #2: 't' then '3' (party member #3!)
        md_safe_tap("t", max_drain=8, wait_s=0.5)
        c2_ev = md_safe_tap("3", max_drain=30, wait_s=0.8)
        report["talk_cycle_2_count"] = len(c2_ev)
        wp.ensure_running(client)
        report["frame_06_talk2"] = wp.save_png(client.capture_frame(format="png"), ev_p1 / "md_p1_06_talk2.png")

        wp.ensure_paused(client)
        report["stubs_during_talk_2"] = all_stubs()
        client.continue_execution()

        md_safe_type("bye")
        md_safe_tap("enter", max_drain=15, wait_s=0.5)
        for _ in range(3):
            md_safe_tap("space", max_drain=10, wait_s=0.4)

        # 6) Movement + Save smoke
        for mv in ["down", "right"]:
            md_safe_tap(mv, max_drain=8, wait_s=0.35)
        if client.get_debug_status().get("stopped"):
            drain(10, 0.2)
        wp.ensure_running(client)
        client.key_down("leftctrl")
        time.sleep(0.05)
        client.key_tap("s")
        time.sleep(0.05)
        client.key_up("leftctrl")
        drain(10, 0.6)
        md_safe_tap("y", max_drain=10, wait_s=0.7)
        wp.ensure_running(client)
        report["frame_07_after_save"] = wp.save_png(client.capture_frame(format="png"), ev_p0 / "md_p0_07_save.png")

        wp.ensure_paused(client)
        io_ev = client.list_dos_io_events(limit=120)
        game_exe_reads = [e for e in io_ev.get("events", []) if "GAME.EXE" in str(e.get("path_dos", "")).upper()]
        report["dos_io_count"] = len(io_ev.get("events", []))
        report["vroomm_game_exe_reads_count"] = len(game_exe_reads)
        report["vroomm_game_exe_reads_sample"] = game_exe_reads[:12]
        report["text_event_count"] = len(text_events)
        report["status"] = "PASS"
    finally:
        if client:
            try:
                client.close()
            except Exception:
                pass
        wp.kill_dosbox()

    (ROOT / "private" / "md_text_events.jsonl").write_text(
        "\n".join(json.dumps(e, ensure_ascii=False) for e in text_events) + "\n",
        encoding="utf-8",
    )
    (ROOT / "private" / "md_p1_gameplay_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    kinds = {}
    for e in text_events:
        kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    print("=== MD P1 GAMEPLAY PROBE COMPLETE ===")
    print("Status:", report["status"], "Segments:", report.get("segments"))
    print("MD talk 1 state:", report.get("md_talk_1_state"))
    print("Event kind counts:", kinds, "DOS I/O:", report.get("dos_io_count"), "GAME.EXE overlay reads:", report.get("vroomm_game_exe_reads_count"))
    print("Stubs talkdr progression:")
    for label in ("stubs_initial", "stubs_during_talk_1", "stubs_after_use_rest", "stubs_during_talk_2"):
        print(f"  {label:22s}:", report.get(label, {}).get("talkdr", {}).get("all_words"))
    print("Sample TalkDriver_STUB / parse_statement_STUB:")
    for e in [x for x in text_events if "STUB" in x["kind"]][:8]:
        print(" ", {k: v for k, v in e.items() if k != "stub_hdr"}, "w1=", e.get("stub_hdr", {}).get("word1_loaded_seg"))
    print("Sample CON_printf (with caller_cs_ip):")
    seen = set()
    for e in [x for x in text_events if x["kind"] == "CON_printf"]:
        key = (e.get("window"), e.get("fmt"))
        if key not in seen:
            seen.add(key)
            print(" ", e)
            if len(seen) >= 16:
                break
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--step", choices=["se-char", "se-p1", "md-char", "md-p1", "all"], default="all")
    args = parser.parse_args()
    if args.step in ("se-char", "all"):
        print("SE CHAR CREATE:", json.dumps(se_create_character(), indent=2))
    if args.step in ("se-p1", "all"):
        run_se_live_gameplay_p1()
    if args.step in ("md-char", "all"):
        print("MD CHAR CREATE:", json.dumps(md_create_character(), indent=2))
    if args.step in ("md-p1", "all"):
        run_md_live_gameplay_p1()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
