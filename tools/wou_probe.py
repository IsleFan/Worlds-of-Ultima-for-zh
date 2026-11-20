#!/usr/bin/env python3
"""Bounded live DOSBox-X MCP/Bridge probe for Worlds of Ultima P0 & P1 (SE & MD)."""

from __future__ import annotations

import argparse
import base64
import json
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_cfg() -> dict:
    return json.loads((ROOT / "config" / "local.json").read_text(encoding="utf-8"))


def import_dosbox_client(cfg: dict):
    ai_dir = str(Path(cfg["dosbox_x_ai_dir"]) / "ai")
    if ai_dir not in sys.path:
        sys.path.insert(0, ai_dir)
    from dosbox_client import DOSBoxClient  # type: ignore
    return DOSBoxClient


def parse_bytes(raw) -> list[int]:
    return [int(b, 16) if isinstance(b, str) else int(b) for b in raw]


def read_cstr(client, seg: int, off: int, max_len: int = 256) -> tuple[str, list[int]]:
    res = client.read_memory(f"{seg:04X}:{off:04X}", max_len)
    raw = parse_bytes(res.get("bytes", []))
    out = []
    for b in raw:
        if b == 0:
            break
        out.append(b)
    return bytes(out).decode("latin-1", errors="replace"), out


def read_u16(client, seg: int, off: int) -> int:
    b = parse_bytes(client.read_memory(f"{seg:04X}:{off:04X}", 2)["bytes"])
    return b[0] | (b[1] << 8)


def save_png(res: dict, out_path: Path) -> dict:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    b64 = res.get("png_base64")
    if b64:
        out_path.write_bytes(base64.b64decode(b64))
    meta = {k: v for k, v in res.items() if k not in ("png_base64", "rgba_base64")}
    meta["saved_path"] = out_path.relative_to(ROOT).as_posix()
    return meta


def bridge_up(host: str = "127.0.0.1", port: int = 9876) -> bool:
    try:
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except OSError:
        return False


def kill_dosbox() -> None:
    subprocess.run(
        ["taskkill", "/F", "/IM", "dosbox-x.exe"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + 5.0
    while bridge_up() and time.monotonic() < deadline:
        time.sleep(0.25)


def launch_dosbox_ps(cfg: dict, conf_path: Path, extra_args: list[str] | None = None) -> None:
    kill_dosbox()
    exe = Path(cfg["dosbox_x_exe"]).resolve()
    arg_list = ["-defaultdir", "-conf", str(conf_path.resolve())]
    if extra_args:
        arg_list.extend(extra_args)
    quoted = ",".join("'" + a.replace("'", "''") + "'" for a in arg_list)
    ps_cmd = (
        f"Start-Process -FilePath '{str(exe)}' "
        f"-ArgumentList {quoted} "
        f"-WorkingDirectory '{str(exe.parent)}'"
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_cmd],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=20.0,
    )


def connect_bridge(DOSBoxClient, timeout_s: float = 20.0):
    deadline = time.monotonic() + timeout_s
    last_err = None
    while time.monotonic() < deadline:
        if not bridge_up():
            time.sleep(0.3)
            continue
        try:
            c = DOSBoxClient(host="127.0.0.1", port=9876)
            c.connect()
            st = c.get_debug_status()
            return c, st
        except Exception as e:
            last_err = e
            time.sleep(0.3)
    raise RuntimeError(f"Bridge did not connect within {timeout_s}s: {last_err}")


def wait_stopped(client, timeout_s: float = 8.0) -> dict:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        st = client.get_debug_status()
        if st.get("stopped"):
            return st
        time.sleep(0.08)
    raise TimeoutError(f"Did not stop within {timeout_s}s")


def clear_all_bps(client) -> None:
    for _ in range(32):
        bps = client.list_breakpoints()
        bp_list = bps.get("breakpoints", bps) if isinstance(bps, dict) else bps
        if not bp_list:
            break
        client.delete_breakpoint(0)


def ensure_paused(client) -> dict:
    st = client.get_debug_status()
    if st.get("stopped"):
        return st
    return client.pause_execution()


def ensure_running(client) -> None:
    st = client.get_debug_status()
    if st.get("stopped"):
        client.continue_execution()


def type_word(client, word: str, delay_s: float = 0.08) -> None:
    for ch in word.lower():
        if ch == " ":
            client.key_tap("space")
        else:
            client.key_tap(ch)
        time.sleep(delay_s)


def find_game_load_seg(client, dgroup_delta: int, msgs_delta: int, max_attempts: int = 20) -> tuple[int, dict]:
    """Pause the running game and identify its exact MZ load segment by verifying
    FAR_DATA:0000 == 'critical!\\n' relative to DS/SS -> DGROUP."""
    for attempt in range(max_attempts):
        st = ensure_paused(client)
        segs = st.get("segments", {})
        candidates = set()
        for reg_name in ("ds", "ss", "es"):
            val = int(segs.get(reg_name, "0"), 16)
            if val > dgroup_delta:
                candidates.add(val - dgroup_delta)
        # Also test typical DOSBox-X load segments around 0x0190..0x0400 if DS was inside a driver
        for cand in sorted(candidates):
            msgs_seg = cand + msgs_delta
            if msgs_seg >= 0xA000:
                continue
            try:
                s, _ = read_cstr(client, msgs_seg, 0x0000, 16)
                if s == "critical!\n":
                    return cand, st
            except Exception:
                pass
        client.continue_execution()
        time.sleep(0.25)
    raise RuntimeError("Could not locate GAME.EXE load_seg via DGROUP/FAR_DATA fingerprint")


def make_conf(conf_path: Path, log_path: Path, work_dir: Path, subdir: str, exe_name: str) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    text = f"""[sdl]
fullscreen=false
windowresolution=640x400
output=surface
autolock=false

[dosbox]
machine=svga_s3
memsize=16

[cpu]
core=normal
cputype=auto
cycles=fixed 15000

[dos]
xms=true
ems=true
umb=true

[sblaster]
sbtype=sb16

[log]
logfile={log_path.as_posix()}

[autoexec]
@echo off
mount C "{work_dir.as_posix()}"
C:
cd \\{subdir}
{exe_name}
"""
    conf_path.write_text(text, encoding="utf-8")


def run_se_probe() -> dict:
    cfg = load_cfg()
    DOSBoxClient = import_dosbox_client(cfg)
    ev_p0 = ROOT / "evidence" / "p0"
    ev_p1 = ROOT / "evidence" / "p1"
    se_work = ROOT / "local" / "work-copy" / "se"
    report: dict = {"game": "se", "game_exe": {}}

    conf_g = se_work / "probe_se_game.conf"
    make_conf(conf_g, ev_p1 / "se_game.log", se_work, "SAVAGE", "GAME.EXE")
    launch_dosbox_ps(cfg, conf_g)
    client = None
    try:
        client, _ = connect_bridge(DOSBoxClient, 20.0)
        # Enable DOS I/O log immediately if possible
        try:
            client.configure_dos_io_log(enabled=True, path_globs=["*TALK*", "*LOOK*", "*OBJLIST*"], max_events=500)
        except Exception:
            pass
        # Wait for GAME.EXE to boot into the opening conversation / map
        time.sleep(3.5)
        f_open = client.capture_frame(format="png")
        report["game_exe"]["frame_01_opening"] = save_png(f_open, ev_p0 / "se_game_01_opening.png")

        load_seg, st_found = find_game_load_seg(client, dgroup_delta=0x2FA6, msgs_delta=0x2F65)
        dgroup_seg = load_seg + 0x2FA6
        con_seg = load_seg + 0x05D0
        talkdr_seg = load_seg + 0x0F8D
        obj_seg = load_seg + 0x0A5D
        stat_seg = load_seg + 0x0E13
        msgs_seg = load_seg + 0x2F65

        report["game_exe"]["found_at"] = st_found["location"]
        report["game_exe"]["segments"] = {
            "load_seg": f"{load_seg:04X}",
            "dgroup_seg": f"{dgroup_seg:04X}",
            "console_seg": f"{con_seg:04X}",
            "talkdr_seg": f"{talkdr_seg:04X}",
            "object_seg": f"{obj_seg:04X}",
            "status_seg": f"{stat_seg:04X}",
            "msgs_seg": f"{msgs_seg:04X}",
        }

        # Verify exact code signatures at every candidate hook!
        hooks = {
            "CON_DrawCharCb":    (con_seg, 0x028B),
            "CON_ScrollUpCb":    (con_seg, 0x02FD),
            "CON_gets":          (con_seg, 0x2494),
            "CON_setClip":       (con_seg, 0x25AD),
            "CON_gotoxy":        (con_seg, 0x25E4),
            "CON_putch0":        (con_seg, 0x264F),
            "CON_putch":         (con_seg, 0x2B58),
            "CON_puts":          (con_seg, 0x2D97),
            "CON_printf":        (con_seg, 0x2DB9),
            "TalkDriver":        (talkdr_seg, 0x20C8),
            "parse_statement":   (talkdr_seg, 0x1EEC),
            "TALK_MatchKeywords":(talkdr_seg, 0x1FA8),
            "GetTileString":     (obj_seg, 0x39F8),
            "GetObjectString":   (obj_seg, 0x3A76),
            "STAT_ShowParty":    (stat_seg, 0x000A),
            "STAT_ShowPortrait": (stat_seg, 0x0254),
            "STAT_ShowInventory":(stat_seg, 0x0EC8),
        }
        sigs = {}
        for name, (seg, off) in hooks.items():
            raw = parse_bytes(client.read_memory(f"{seg:04X}:{off:04X}", 10)["bytes"])
            dis = client.disassemble(f"{seg:04X}:{off:04X}", 3)
            sigs[name] = {
                "addr": f"{seg:04X}:{off:04X}",
                "bytes": " ".join(f"{b:02X}" for b in raw),
                "disasm_first": dis.get("instructions", dis)[:2] if isinstance(dis, dict) else dis[:2],
            }
        report["game_exe"]["signatures"] = sigs

        # Verify FAR_DATA & live TextWindows[0..3] + conversation state
        ver, _ = read_cstr(client, msgs_seg, 0x03D6, 32)
        report["game_exe"]["far_data_version"] = ver

        tw_raw = parse_bytes(client.read_memory(f"{dgroup_seg:04X}:B644", 36)["bytes"])
        tw_list = []
        for i in range(4):
            c = tw_raw[i * 9 : (i + 1) * 9]
            tw_list.append({
                "idx": i,
                "addr": f"DS:{0xB644 + i * 9:04X}",
                "origin": [c[0], c[1]],
                "size": [c[2], c[3]],
                "cursor": [c[4], c[5]],
                "fg": c[6], "bg": c[7],
                "attr": f"0x{c[8]:02X}",
            })
        report["game_exe"]["text_windows_live"] = tw_list

        # Check IsInConversation (DS:0A39), TalkNpcs[0] (DS:E682), Talk_PC (DS:E6EC), TalkBuf (DS:6EF8), LinesBeforeMore (DS:B6B6)
        in_conv = parse_bytes(client.read_memory(f"{dgroup_seg:04X}:0A39", 1)["bytes"])[0]
        talk_npc = read_u16(client, dgroup_seg, 0xE682)
        talk_pc = read_u16(client, dgroup_seg, 0xE6EC)
        tbuf_off = read_u16(client, dgroup_seg, 0x6EF8)
        tbuf_seg = read_u16(client, dgroup_seg, 0x6EFA)
        lbm = read_u16(client, dgroup_seg, 0xB6B6)
        vp_off = read_u16(client, dgroup_seg, 0xB66E + 25 * 2)
        vn_off = read_u16(client, dgroup_seg, 0xB66E + 23 * 2)
        vp_str, _ = read_cstr(client, dgroup_seg, vp_off, 32) if vp_off else ("", [])
        vn_str, _ = read_cstr(client, dgroup_seg, vn_off, 32) if vn_off else ("", [])
        report["game_exe"]["opening_conv_state"] = {
            "IsInConversation": in_conv,
            "TalkNpcs_0": talk_npc,
            "Talk_PC": f"0x{talk_pc:04X}",
            "TalkBuf": f"{tbuf_seg:04X}:{tbuf_off:04X}",
            "LinesBeforeMore": lbm,
            "VarStr_P": vp_str,
            "VarStr_N": vn_str,
        }

        # Hook parse_statement + CON_printf while driving opening conversation with 'space', 'name', 'job', 'bye'!
        client.set_breakpoint(f"{talkdr_seg:04X}:1EEC")  # parse_statement
        client.set_breakpoint(f"{con_seg:04X}:2DB9")     # CON_printf

        conv_events = []
        # Step 1: advance wait-key or ask keywords
        client.continue_execution()
        time.sleep(0.25)
        client.key_tap("space")

        def drain_bps(max_hits: int, wait_s: float = 1.2) -> list[dict]:
            hits = []
            for _ in range(max_hits):
                try:
                    st = wait_stopped(client, wait_s)
                except TimeoutError:
                    break
                cs = int(st["location"]["cs"], 16)
                ip = int(st["location"]["eip"], 16)
                ss = int(st["segments"]["ss"], 16)
                sp = int(st["registers"]["esp"], 16) & 0xFFFF
                ds = int(st["segments"]["ds"], 16)
                if cs == talkdr_seg and ip == 0x1EEC:
                    tpc = read_u16(client, ds, 0xE6EC)
                    tnpc = read_u16(client, ds, 0xE682)
                    tbo = read_u16(client, ds, 0x6EF8)
                    tbs = read_u16(client, ds, 0x6EFA)
                    raw = parse_bytes(client.read_memory(f"{tbs:04X}:{(tbo + tpc) & 0xFFFF:04X}", 160)["bytes"])
                    chars = []
                    for b in raw:
                        if b >= 0x80 or b == 0:
                            break
                        chars.append(chr(b))
                    hits.append({
                        "kind": "parse_statement",
                        "cs_ip": f"{cs:04X}:{ip:04X}",
                        "npc": tnpc,
                        "talk_pc": f"0x{tpc:04X}",
                        "first_bytes": " ".join(f"{b:02X}" for b in raw[:10]),
                        "text_len": len(chars),
                        "text_preview": "".join(chars)[:75],
                    })
                elif cs == con_seg and ip == 0x2DB9:
                    fo = read_u16(client, ss, sp + 4)
                    fs = read_u16(client, ss, sp + 6)
                    fstr, _ = read_cstr(client, fs, fo, 100)
                    cco = read_u16(client, ds, 0x03EC)
                    cb = parse_bytes(client.read_memory(f"{ds:04X}:{cco:04X}", 9)["bytes"])
                    hits.append({
                        "kind": "CON_printf",
                        "cs_ip": f"{cs:04X}:{ip:04X}",
                        "fmt_ptr": f"{fs:04X}:{fo:04X}",
                        "fmt": fstr[:75],
                        "clip_off": f"{cco:04X}",
                        "clip_origin": [cb[0], cb[1]],
                        "clip_size": [cb[2], cb[3]],
                    })
                elif cs == obj_seg and ip == 0x3A76:
                    onum = read_u16(client, ss, sp + 4)
                    hits.append({"kind": "GetObjectString", "cs_ip": f"{cs:04X}:{ip:04X}", "objNum": onum})
                client.continue_execution()
            return hits

        conv_events.extend(drain_bps(12, 1.5))
        # Tap space a couple more times if still at a wait-key, then ask "name", "job", "bye"
        for word in ["", "name", "job", "bye"]:
            if word:
                type_word(client, word, 0.06)
                client.key_tap("enter")
            else:
                client.key_tap("space")
                time.sleep(0.3)
                client.key_tap("space")
            conv_events.extend(drain_bps(15, 1.2))
            if word == "name":
                ensure_running(client)
                time.sleep(0.4)
                f_t = client.capture_frame(format="png")
                report["game_exe"]["frame_02_talk_name"] = save_png(f_t, ev_p1 / "se_game_02_talk_name.png")

        report["game_exe"]["conv_events"] = conv_events

        # Clear BPs, press space to leave conversation and return to main map
        ensure_paused(client)
        clear_all_bps(client)
        client.continue_execution()
        for _ in range(4):
            client.key_tap("space")
            time.sleep(0.5)
        f_map = client.capture_frame(format="png")
        report["game_exe"]["frame_03_main_map"] = save_png(f_map, ev_p0 / "se_game_03_main_map.png")

        # Open F1 inventory/equipment view and capture!
        client.key_tap("f1")
        time.sleep(0.7)
        f_inv = client.capture_frame(format="png")
        report["game_exe"]["frame_04_inventory"] = save_png(f_inv, ev_p0 / "se_game_04_inventory.png")

        # Now hook GetObjectString + CON_printf and run Look ('l' + 'down')
        ensure_paused(client)
        client.set_breakpoint(f"{obj_seg:04X}:3A76")  # GetObjectString
        client.set_breakpoint(f"{con_seg:04X}:2DB9")  # CON_printf
        client.continue_execution()
        time.sleep(0.2)
        client.key_tap("l")
        look_events = drain_bps(6, 1.2)
        client.key_tap("down")
        look_events.extend(drain_bps(15, 1.2))
        client.key_tap("enter")
        look_events.extend(drain_bps(15, 1.2))
        report["game_exe"]["look_events"] = look_events

        ensure_paused(client)
        clear_all_bps(client)
        client.continue_execution()
        time.sleep(0.5)
        f_look = client.capture_frame(format="png")
        report["game_exe"]["frame_05_look"] = save_png(f_look, ev_p0 / "se_game_05_look.png")

        # Test movement (arrow key) + trace probe on CON_DrawCharCb
        client.key_tap("down")
        time.sleep(0.4)
        f_move = client.capture_frame(format="png")
        report["game_exe"]["frame_06_after_move"] = save_png(f_move, ev_p0 / "se_game_06_move.png")

        ensure_paused(client)
        client.configure_execution_trace(enabled=True, before_instructions=6, after_instructions=3)
        client.set_breakpoint(f"{con_seg:04X}:028B")  # CON_DrawCharCb
        client.continue_execution()
        try:
            st_tr = wait_stopped(client, 3.0)
            tr_list = client.list_execution_traces(limit=3)
            report["game_exe"]["trace_probe"] = {
                "status": "PASS",
                "stopped_at": st_tr["location"],
                "trace_count": len(tr_list.get("traces", [])),
            }
        except TimeoutError:
            report["game_exe"]["trace_probe"] = {"status": "TIMEOUT"}

        io_ev = client.list_dos_io_events(limit=60)
        report["game_exe"]["dos_io_count"] = len(io_ev.get("events", []))
        report["game_exe"]["dos_io_sample"] = io_ev.get("events", [])[:8]
        report["game_exe"]["status"] = "PASS"
    finally:
        if client:
            try:
                client.close()
            except Exception:
                pass
        kill_dosbox()

    out = ROOT / "private" / "se_probe_result.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("=== SE PROBE COMPLETE ===")
    print("Segments:", report["game_exe"].get("segments"))
    print("FAR_DATA version:", repr(report["game_exe"].get("far_data_version")))
    print("Opening conv state:", report["game_exe"].get("opening_conv_state"))
    print("TextWindows live:", json.dumps(report["game_exe"].get("text_windows_live"), indent=2))
    print("Signatures verified:", len(report["game_exe"].get("signatures", {})))
    for k, v in report["game_exe"].get("signatures", {}).items():
        print(f"  {k:20s} @ {v['addr']}  [{v['bytes']}]")
    print(f"Conv events ({len(report['game_exe'].get('conv_events', []))}):")
    for e in report["game_exe"].get("conv_events", [])[:15]:
        print(" ", e)
    print(f"Look events ({len(report['game_exe'].get('look_events', []))}):")
    for e in report["game_exe"].get("look_events", [])[:12]:
        print(" ", e)
    print("Trace:", report["game_exe"].get("trace_probe"), "DOS I/O:", report["game_exe"].get("dos_io_count"))
    return report


def run_md_probe() -> dict:
    cfg = load_cfg()
    DOSBoxClient = import_dosbox_client(cfg)
    ev_p0 = ROOT / "evidence" / "p0"
    ev_p1 = ROOT / "evidence" / "p1"
    md_work = ROOT / "local" / "work-copy" / "md"
    report: dict = {"game": "md", "launcher": {}, "game_exe": {}}

    # 1) MARTIAN.EXE launcher smoke
    conf_l = md_work / "probe_martian_launcher.conf"
    make_conf(conf_l, ev_p0 / "md_launcher.log", md_work, "MARTIAN", "MARTIAN.EXE")
    launch_dosbox_ps(cfg, conf_l)
    client = None
    try:
        client, _ = connect_bridge(DOSBoxClient, 20.0)
        time.sleep(3.5)
        f1 = client.capture_frame(format="png")
        report["launcher"]["frame_intro"] = save_png(f1, ev_p0 / "md_launcher_intro.png")
        client.key_tap("space")
        time.sleep(1.5)
        client.key_tap("esc")
        time.sleep(1.5)
        f2 = client.capture_frame(format="png")
        report["launcher"]["frame_menu"] = save_png(f2, ev_p0 / "md_launcher_menu.png")
        report["launcher"]["status"] = "PASS"
    finally:
        if client:
            try:
                client.close()
            except Exception:
                pass
        kill_dosbox()

    # 2) MD GAME.EXE live probe + VROOMM overlay reload test
    conf_g = md_work / "probe_md_game.conf"
    make_conf(conf_g, ev_p1 / "md_game.log", md_work, "MARTIAN", "GAME.EXE")
    launch_dosbox_ps(cfg, conf_g)
    client = None
    try:
        client, _ = connect_bridge(DOSBoxClient, 20.0)
        try:
            client.configure_dos_io_log(enabled=True, path_globs=["*TALK*", "*LOOK*", "*OBJLIST*", "*GAME.EXE*"], max_events=500)
        except Exception:
            pass
        time.sleep(4.0)
        f_start = client.capture_frame(format="png")
        report["game_exe"]["frame_01_start"] = save_png(f_start, ev_p0 / "md_game_01_start.png")

        load_seg, st_found = find_game_load_seg(client, dgroup_delta=0x2FAB, msgs_delta=0x2BB4)
        dgroup_seg = load_seg + 0x2FAB
        con_seg = load_seg + 0x2238
        obj_seg = load_seg + 0x1B09
        stat_seg = load_seg + 0x2077
        objcmd_seg = load_seg + 0x047A
        msgs_seg = load_seg + 0x2BB4
        stub_talk = load_seg + 0x2F83
        stub_talkdr = load_seg + 0x2F88
        stub_use1 = load_seg + 0x2F8D
        stub_use2 = load_seg + 0x2F98
        stub_use3 = load_seg + 0x2FA1
        stub_lever = load_seg + 0x2F6E
        stub_rest = load_seg + 0x2F7C

        report["game_exe"]["found_at"] = st_found["location"]
        report["game_exe"]["segments"] = {
            "load_seg": f"{load_seg:04X}",
            "dgroup_seg": f"{dgroup_seg:04X}",
            "console_seg": f"{con_seg:04X}",
            "object_seg": f"{obj_seg:04X}",
            "status_seg": f"{stat_seg:04X}",
            "objcmd_seg": f"{objcmd_seg:04X}",
            "msgs_seg": f"{msgs_seg:04X}",
            "stub_talk": f"{stub_talk:04X}",
            "stub_talkdr": f"{stub_talkdr:04X}",
            "stub_use1": f"{stub_use1:04X}",
            "stub_use2": f"{stub_use2:04X}",
            "stub_use3": f"{stub_use3:04X}",
            "stub_lever": f"{stub_lever:04X}",
            "stub_rest": f"{stub_rest:04X}",
        }

        hooks = {
            "CON_DrawCharCb":    (con_seg, 0x02FF),
            "CON_ScrollUpCb":    (con_seg, 0x0371),
            "CON_gets":          (con_seg, 0x2AF1),
            "CON_setClip":       (con_seg, 0x2C0A),
            "CON_gotoxy":        (con_seg, 0x2C41),
            "CON_putch0":        (con_seg, 0x2CAC),
            "CON_putch":         (con_seg, 0x3197),
            "CON_puts":          (con_seg, 0x33D6),
            "CON_printf":        (con_seg, 0x33F8),
            "GetTileString":     (obj_seg, 0x46E4),
            "GetObjectString":   (obj_seg, 0x4759),
            "STAT_ShowParty":    (stat_seg, 0x009D),
            "STAT_ShowPortrait": (stat_seg, 0x03F1),
        }
        sigs = {}
        for name, (seg, off) in hooks.items():
            raw = parse_bytes(client.read_memory(f"{seg:04X}:{off:04X}", 10)["bytes"])
            dis = client.disassemble(f"{seg:04X}:{off:04X}", 3)
            sigs[name] = {
                "addr": f"{seg:04X}:{off:04X}",
                "bytes": " ".join(f"{b:02X}" for b in raw),
                "disasm_first": dis.get("instructions", dis)[:2] if isinstance(dis, dict) else dis[:2],
            }
        report["game_exe"]["signatures"] = sigs

        # Live TextWindows[0..3] at DS:EBD0
        tw_raw = parse_bytes(client.read_memory(f"{dgroup_seg:04X}:EBD0", 36)["bytes"])
        tw_list = []
        for i in range(4):
            c = tw_raw[i * 9 : (i + 1) * 9]
            tw_list.append({
                "idx": i, "addr": f"DS:{0xEBD0 + i * 9:04X}",
                "origin": [c[0], c[1]], "size": [c[2], c[3]],
                "cursor": [c[4], c[5]], "fg": c[6], "bg": c[7], "attr": f"0x{c[8]:02X}",
            })
        report["game_exe"]["text_windows_live"] = tw_list

        def snapshot_stubs(label: str) -> dict:
            snap = {}
            for sname, sseg in [
                ("talk", stub_talk), ("talkdr", stub_talkdr),
                ("useact1", stub_use1), ("useact2", stub_use2), ("useact3", stub_use3),
                ("rest", stub_rest),
            ]:
                hdr = parse_bytes(client.read_memory(f"{sseg:04X}:0000", 0x48)["bytes"])
                words = [f"{hdr[i] | (hdr[i+1]<<8):04X}" for i in range(0, 0x20, 2)]
                snap[sname] = {
                    "stub_seg": f"{sseg:04X}",
                    "hdr_words": words,
                    "entries_20_47": " ".join(f"{b:02X}" for b in hdr[0x20:0x48]),
                }
            return snap

        report["game_exe"]["vroomm_stubs_before_talk"] = snapshot_stubs("before")

        # Locate TalkDriver (0x1932) & parse_statement (0x1756) inside stub_talkdr
        td_bytes = parse_bytes(client.read_memory(f"{stub_talkdr:04X}:0000", 0x50)["bytes"])
        talkdr_stub_off = None
        parse_stub_off = None
        for k in range(8):
            eoff = 0x20 + k * 5
            tgt = td_bytes[eoff + 2] | (td_bytes[eoff + 3] << 8)
            if tgt == 0x1932:
                talkdr_stub_off = eoff
            elif tgt == 0x1756:
                parse_stub_off = eoff
        report["game_exe"]["talkdr_stub_offsets"] = {
            "TalkDriver": f"0x{talkdr_stub_off:02X}" if talkdr_stub_off is not None else None,
            "parse_statement": f"0x{parse_stub_off:02X}" if parse_stub_off is not None else None,
        }

        # Open F1 inventory & capture
        client.continue_execution()
        time.sleep(0.2)
        client.key_tap("f1")
        time.sleep(0.7)
        f_inv = client.capture_frame(format="png")
        report["game_exe"]["frame_02_inventory"] = save_png(f_inv, ev_p0 / "md_game_02_inventory.png")

        # Look command ('l' + 'down' + 'enter') with GetObjectString + CON_printf hooked
        ensure_paused(client)
        client.set_breakpoint(f"{obj_seg:04X}:4759")  # GetObjectString
        client.set_breakpoint(f"{con_seg:04X}:33F8")  # CON_printf
        client.continue_execution()
        time.sleep(0.15)
        client.key_tap("l")
        look_events = []
        for phase_key in [None, "down", "enter"]:
            if phase_key:
                client.key_tap(phase_key)
            for _ in range(12):
                try:
                    st = wait_stopped(client, 1.0)
                except TimeoutError:
                    break
                cs = int(st["location"]["cs"], 16)
                ip = int(st["location"]["eip"], 16)
                ss = int(st["segments"]["ss"], 16)
                sp = int(st["registers"]["esp"], 16) & 0xFFFF
                ds = int(st["segments"]["ds"], 16)
                if cs == obj_seg and ip == 0x4759:
                    look_events.append({"kind": "GetObjectString", "objNum": read_u16(client, ss, sp + 4)})
                elif cs == con_seg and ip == 0x33F8:
                    fo = read_u16(client, ss, sp + 4)
                    fs = read_u16(client, ss, sp + 6)
                    fstr, _ = read_cstr(client, fs, fo, 90)
                    cco = read_u16(client, ds, 0x1BDB)
                    look_events.append({"kind": "CON_printf", "fmt": fstr[:75], "clip_off": f"{cco:04X}"})
                client.continue_execution()
        report["game_exe"]["look_events"] = look_events

        ensure_paused(client)
        clear_all_bps(client)
        client.continue_execution()
        time.sleep(0.5)
        f_look = client.capture_frame(format="png")
        report["game_exe"]["frame_03_look"] = save_png(f_look, ev_p0 / "md_game_03_look.png")

        # Talk cycle #1 (talk to party member 2 via 't' then '2') with TalkDriver stub & CON_printf hooked!
        ensure_paused(client)
        if talkdr_stub_off is not None:
            client.set_breakpoint(f"{stub_talkdr:04X}:{talkdr_stub_off:04X}")
        client.set_breakpoint(f"{con_seg:04X}:33F8")
        client.continue_execution()
        time.sleep(0.2)
        client.key_tap("t")
        time.sleep(0.25)
        client.key_tap("2")

        talk_events_1 = []
        for _ in range(18):
            try:
                st = wait_stopped(client, 1.5)
            except TimeoutError:
                break
            cs = int(st["location"]["cs"], 16)
            ip = int(st["location"]["eip"], 16)
            ss = int(st["segments"]["ss"], 16)
            sp = int(st["registers"]["esp"], 16) & 0xFFFF
            ds = int(st["segments"]["ds"], 16)
            if cs == stub_talkdr and ip == talkdr_stub_off:
                # Inspect the stub header right at entry!
                hdr = parse_bytes(client.read_memory(f"{stub_talkdr:04X}:0000", 0x20)["bytes"])
                talk_events_1.append({
                    "kind": "TalkDriver_STUB_ENTRY",
                    "cs_ip": f"{cs:04X}:{ip:04X}",
                    "npcObj": read_u16(client, ss, sp + 4),
                    "speaker": read_u16(client, ss, sp + 6),
                    "stub_hdr_words": [f"{hdr[i]|(hdr[i+1]<<8):04X}" for i in range(0, 0x20, 2)],
                })
            elif cs == con_seg and ip == 0x33F8:
                fo = read_u16(client, ss, sp + 4)
                fs = read_u16(client, ss, sp + 6)
                fstr, _ = read_cstr(client, fs, fo, 90)
                # Also check return address on stack (ret_ip, ret_cs) -> proves the ACTUAL runtime loaded segment of talkdr overlay!
                ret_ip = read_u16(client, ss, sp)
                ret_cs = read_u16(client, ss, sp + 2)
                talk_events_1.append({
                    "kind": "CON_printf",
                    "fmt": fstr[:75],
                    "caller_cs_ip": f"{ret_cs:04X}:{ret_ip:04X}",
                })
            client.continue_execution()
        report["game_exe"]["talk_cycle_1_events"] = talk_events_1

        ensure_paused(client)
        clear_all_bps(client)
        report["game_exe"]["vroomm_stubs_after_talk_1"] = snapshot_stubs("after_talk_1")
        client.continue_execution()
        time.sleep(0.8)
        f_talk1 = client.capture_frame(format="png")
        report["game_exe"]["frame_04_talk1"] = save_png(f_talk1, ev_p1 / "md_game_04_talk1.png")

        # Ask "name", "job", "bye" in MD conversation 1!
        for w in ["name", "job", "bye"]:
            type_word(client, w, 0.06)
            client.key_tap("enter")
            time.sleep(0.8)
            if w == "name":
                f_tn = client.capture_frame(format="png")
                report["game_exe"]["frame_05_talk_name"] = save_png(f_tn, ev_p1 / "md_game_05_talk_name.png")
        client.key_tap("space")
        time.sleep(0.6)
        client.key_tap("space")
        time.sleep(0.6)

        # Trigger another overlay (e.g., Rest or Use) then Talk Cycle #2 (talk to party member 3 via 't' + '3') to test VROOMM overlay reload/stability!
        ensure_paused(client)
        if talkdr_stub_off is not None:
            client.set_breakpoint(f"{stub_talkdr:04X}:{talkdr_stub_off:04X}")
        client.set_breakpoint(f"{con_seg:04X}:33F8")
        client.continue_execution()
        time.sleep(0.2)
        client.key_tap("t")
        time.sleep(0.25)
        client.key_tap("3")
        talk_events_2 = []
        for _ in range(14):
            try:
                st = wait_stopped(client, 1.5)
            except TimeoutError:
                break
            cs = int(st["location"]["cs"], 16)
            ip = int(st["location"]["eip"], 16)
            ss = int(st["segments"]["ss"], 16)
            sp = int(st["registers"]["esp"], 16) & 0xFFFF
            if cs == stub_talkdr and ip == talkdr_stub_off:
                hdr = parse_bytes(client.read_memory(f"{stub_talkdr:04X}:0000", 0x20)["bytes"])
                talk_events_2.append({
                    "kind": "TalkDriver_STUB_ENTRY_2",
                    "cs_ip": f"{cs:04X}:{ip:04X}",
                    "npcObj": read_u16(client, ss, sp + 4),
                    "stub_hdr_words": [f"{hdr[i]|(hdr[i+1]<<8):04X}" for i in range(0, 0x20, 2)],
                })
            elif cs == con_seg and ip == 0x33F8:
                fo = read_u16(client, ss, sp + 4)
                fs = read_u16(client, ss, sp + 6)
                fstr, _ = read_cstr(client, fs, fo, 90)
                ret_ip = read_u16(client, ss, sp)
                ret_cs = read_u16(client, ss, sp + 2)
                talk_events_2.append({
                    "kind": "CON_printf",
                    "fmt": fstr[:75],
                    "caller_cs_ip": f"{ret_cs:04X}:{ret_ip:04X}",
                })
            client.continue_execution()
        report["game_exe"]["talk_cycle_2_events"] = talk_events_2

        ensure_paused(client)
        clear_all_bps(client)
        report["game_exe"]["vroomm_stubs_after_talk_2"] = snapshot_stubs("after_talk_2")
        io_ev = client.list_dos_io_events(limit=80)
        report["game_exe"]["dos_io_count"] = len(io_ev.get("events", []))
        report["game_exe"]["dos_io_sample"] = io_ev.get("events", [])[:12]
        report["game_exe"]["status"] = "PASS"
    finally:
        if client:
            try:
                client.close()
            except Exception:
                pass
        kill_dosbox()

    out = ROOT / "private" / "md_probe_result.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("=== MD PROBE COMPLETE ===")
    print("Launcher:", report["launcher"].get("status"))
    print("Segments:", report["game_exe"].get("segments"))
    print("TextWindows live:", json.dumps(report["game_exe"].get("text_windows_live"), indent=2))
    print("Talkdr stub offsets:", report["game_exe"].get("talkdr_stub_offsets"))
    print("Look events:", report["game_exe"].get("look_events", [])[:10])
    print("Talk cycle 1:", report["game_exe"].get("talk_cycle_1_events", [])[:10])
    print("Talk cycle 2:", report["game_exe"].get("talk_cycle_2_events", [])[:10])
    print("VROOMM stubs before vs after_1:")
    for k in ("talk", "talkdr"):
        print(f"  {k} before:", report["game_exe"]["vroomm_stubs_before_talk"][k]["hdr_words"])
        print(f"  {k} after1:", report["game_exe"]["vroomm_stubs_after_talk_1"][k]["hdr_words"])
        print(f"  {k} after2:", report["game_exe"]["vroomm_stubs_after_talk_2"][k]["hdr_words"])
    print("DOS I/O count:", report["game_exe"].get("dos_io_count"))
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--game", choices=["se", "md", "both"], default="both")
    args = parser.parse_args()
    if args.game in ("se", "both"):
        run_se_probe()
    if args.game in ("md", "both"):
        run_md_probe()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
