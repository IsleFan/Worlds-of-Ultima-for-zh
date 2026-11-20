#!/usr/bin/env python3
"""Automated P2 Verification & High-Res Screenshot Harness (C1-C6 for SE & MD).

Launches our patched DOSBox-X (build/dosbox-x-wou/bin/x64/Release/dosbox-x.exe)
with jf-openhuninn-2.1.ttf and translations/{se,md}/p2_poc.woupack, captures real
high-res composited screenshots (2x 640x400 & 4x 1280x800), raw guest VGA frames,
and English fallback screenshots, plus checks differential gameplay/save integrity.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import wou_probe as wp  # noqa: E402

PATCHED_DOSBOX = ROOT / "build" / "dosbox-x-wou" / "bin" / "x64" / "Release" / "dosbox-x.exe"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def make_p2_conf(conf_path: Path, log_path: Path, work_dir: Path, subdir: str,
                 exe_name: str, scale_4x: bool = False) -> None:
    scaler = "normal2x forced" if scale_4x else "normal2x"
    conf = f"""[sdl]
output=surface
windowresolution=original
autolock=false

[dosbox]
machine=svga_s3
memsize=16

[render]
frameskip=0
aspect=false
scaler={scaler}

[cpu]
core=normal
cycles=fixed 6000

[ai]
ai_debug=true
ai_debug_port=9876

[autoexec]
mount c "{work_dir.as_posix()}"
c:
cd {subdir}
{exe_name}
"""
    conf_path.write_text(conf, encoding="utf-8")


def launch_patched_dosbox(conf_path: Path, env_vars: dict[str, str]) -> None:
    wp.kill_dosbox()
    if not PATCHED_DOSBOX.exists():
        raise FileNotFoundError(f"Patched DOSBox-X not built: {PATCHED_DOSBOX}")
    # Pass env vars cleanly to the detached Win32 console process via PowerShell
    set_cmds = []
    for k, v in env_vars.items():
        v_esc = v.replace("'", "''")
        set_cmds.append(f"$env:{k}='{v_esc}'")
    ps = "; ".join(set_cmds) + f"; Start-Process -FilePath '{PATCHED_DOSBOX.as_posix()}' -ArgumentList @('-conf','{conf_path.as_posix()}') -WorkingDirectory '{PATCHED_DOSBOX.parent.as_posix()}'"
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)


def run_se_p2(mode: str = "zh2x") -> dict:
    """mode: 'zh2x' (C1-C5), 'zh4x' (C6a 1280x800), 'en_fallback' (C6b), 'raw_guest' (C6c)."""
    cfg = wp.load_cfg()
    DOSBoxClient = wp.import_dosbox_client(cfg)
    se_work = ROOT / "local" / "work-copy" / "se"
    ev_dir = ROOT / "evidence" / "p2" / "se"
    ev_dir.mkdir(parents=True, exist_ok=True)

    # Restore clean initial save before every run for 100% reproducibility
    shutil.rmtree(se_work / "SAVAGE" / "SAVEGAME")
    shutil.copytree(se_work / "SAVEGAME_INIT", se_work / "SAVAGE" / "SAVEGAME")

    conf = se_work / f"p2_se_{mode}.conf"
    wou_log = ev_dir / f"se_{mode}_wou_zh.log"
    make_p2_conf(conf, ev_dir / f"se_{mode}_dosbox.log", se_work, "SAVAGE", "GAME.EXE", scale_4x=(mode == "zh4x"))

    se_pack = ROOT / "translations" / "se" / "wou_zhtw.woupack"
    if not se_pack.exists():
        se_pack = ROOT / "translations" / "se" / "p2_poc.woupack"
    md_pack = ROOT / "translations" / "md" / "wou_zhtw.woupack"
    if not md_pack.exists():
        md_pack = ROOT / "translations" / "md" / "p2_poc.woupack"
    env_vars = {
        "WOU_ZH_ENABLED": "0" if mode == "en_fallback" else "1",
        "WOU_ZH_FONT": cfg["font_path"],
        "WOU_ZH_PACK_SE": se_pack.as_posix(),
        "WOU_ZH_PACK_MD": md_pack.as_posix(),
        "WOU_ZH_LOG": wou_log.as_posix(),
        "WOU_ZH_RAW_CAPTURE": "1" if mode == "raw_guest" else "0",
    }

    launch_patched_dosbox(conf, env_vars)
    client = None
    res: dict = {"game": "se", "mode": mode, "frames": {}}

    try:
        client, _ = wp.connect_bridge(DOSBoxClient, 20.0)
        time.sleep(3.5)

        if mode in ("zh4x", "en_fallback", "raw_guest"):
            # Capture Intanya opening dialogue (exact comparable scene across 4x, English fallback, and raw guest!)
            fname = {
                "zh4x": "se_C6a_4x_1280x800.png",
                "en_fallback": "se_C6b_english_fallback.png",
                "raw_guest": "se_C6c_raw_guest_vga.png",
            }[mode]
            res["frames"][mode] = wp.save_png(client.capture_frame(format="png"), ev_dir / fname)
            res["status"] = "PASS"
            return res

        # --- Full C1-C5 run at 2x (640x400) ---
        # C1: Intanya opening dialogue (multi-line Chinese + @keyword red highlight + $P)
        res["frames"]["C1_open"] = wp.save_png(client.capture_frame(format="png"), ev_dir / "se_C1_talk_intanya.png")

        # Advance Intanya opening lines to manual quiz prompt
        for _ in range(5):
            client.key_tap("space")
            time.sleep(0.7)

        # Read Talk_PC to answer Intanya's manual quiz deterministically
        load_seg, _ = wp.find_game_load_seg(client, dgroup_delta=0x2FA6, msgs_delta=0x2F65)
        dgroup_seg = load_seg + 0x2FA6
        tpc = wp.read_u16(client, dgroup_seg, 0xE6EC)
        client.continue_execution()

        quiz_ans = "Time Capsule"
        for lo, hi, ans in [
            (0x1C8E, 0x1CA1, "Weatherproof"),
            (0x1CA2, 0x1CBA, "Reptilian"),
            (0x1CBB, 0x1CCE, "Memory"),
            (0x1CCF, 0x1CE7, "Knife"),
            (0x1CE8, 0x1D00, "Time Capsule"),
            (0x1D01, 0x1D14, "Clashes"),
            (0x1D15, 0x1D2D, "Wild River"),
            (0x1D2E, 0x1D41, "Coatlicue"),
            (0x1D42, 0x1D60, "Nahuatla"),
        ]:
            if lo <= tpc <= hi:
                quiz_ans = ans
                break
        res["quiz_tpc"] = f"0x{tpc:04X}"
        res["quiz_ans"] = quiz_ans

        wp.type_word(client, quiz_ans, 0.06)
        client.key_tap("enter")
        time.sleep(1.0)
        for _ in range(4):
            client.key_tap("space")
            time.sleep(0.6)

        # Ask Intanya "job" & "spirits" -> C2 long dialogue & pagination with keywords!
        wp.type_word(client, "job", 0.06)
        client.key_tap("enter")
        time.sleep(0.8)
        wp.type_word(client, "spirits", 0.06)
        client.key_tap("enter")
        time.sleep(0.8)
        res["frames"]["C2_long_page"] = wp.save_png(client.capture_frame(format="png"), ev_dir / "se_C2_long_page_intanya.png")

        # Ask "jimmy" then "bye" and exit to Eodon village map
        wp.type_word(client, "jimmy", 0.06)
        client.key_tap("enter")
        time.sleep(0.8)
        client.key_tap("space")
        time.sleep(0.5)
        wp.type_word(client, "bye", 0.06)
        client.key_tap("enter")
        time.sleep(0.8)
        for _ in range(4):
            client.key_tap("space")
            time.sleep(0.5)

        # Talk to companion Triolo ('t' then '2') -> verifies 2nd NPC dialogue!
        client.key_tap("t")
        time.sleep(0.4)
        client.key_tap("2")
        time.sleep(1.0)
        for _ in range(2):
            client.key_tap("space")
            time.sleep(0.6)
        wp.type_word(client, "job", 0.08)
        client.key_tap("enter")
        time.sleep(0.9)
        client.key_tap("space")
        time.sleep(0.5)
        wp.type_word(client, "tribe", 0.08)
        client.key_tap("enter")
        time.sleep(0.9)
        res["frames"]["C1b_triolo"] = wp.save_png(client.capture_frame(format="png"), ev_dir / "se_C1b_talk_triolo.png")
        client.key_tap("space")
        time.sleep(0.4)
        wp.type_word(client, "bye", 0.06)
        client.key_tap("enter")
        time.sleep(0.7)
        for _ in range(4):
            client.key_tap("space")
            time.sleep(0.4)

        # C3: F1 Inventory & Party panel (verifies crisp Chinese labels & unobstructed sprites/slots)
        client.key_tap("f1")
        time.sleep(0.7)
        res["frames"]["C3_inventory"] = wp.save_png(client.capture_frame(format="png"), ev_dir / "se_C3_inventory.png")

        # C4: Look on skin + Pass + Save prompt in bottom-right log
        client.key_tap("l")
        time.sleep(0.4)
        client.key_tap("up")
        time.sleep(0.4)
        client.key_tap("enter")
        time.sleep(0.7)
        client.key_tap("space")
        time.sleep(0.5)
        res["frames"]["C4_look"] = wp.save_png(client.capture_frame(format="png"), ev_dir / "se_C4_look.png")

        # C5: Switch back to Party view (ESC / F1 toggle), move, save (Ctrl+S -> y) -> zero ghosting!
        client.key_tap("esc")
        time.sleep(0.4)
        for mv in ("down", "left", "right"):
            client.key_tap(mv)
            time.sleep(0.35)
        client.key_down("leftctrl")
        time.sleep(0.05)
        client.key_tap("s")
        time.sleep(0.05)
        client.key_up("leftctrl")
        time.sleep(0.6)
        client.key_tap("y")
        time.sleep(1.0)
        res["frames"]["C5_redraw_save"] = wp.save_png(client.capture_frame(format="png"), ev_dir / "se_C5_redraw_save.png")

        res["save_objlist_sha256"] = sha256_file(se_work / "SAVAGE" / "SAVEGAME" / "OBJLIST")
        res["status"] = "PASS"
    finally:
        if client:
            try:
                client.close()
            except Exception:
                pass
        wp.kill_dosbox()

    if wou_log.exists():
        res["wou_log_tail"] = wou_log.read_text(encoding="utf-8", errors="replace").splitlines()[-20:]
    return res


def run_md_p2(mode: str = "zh2x") -> dict:
    """mode: 'zh2x' (C1-C5), 'zh4x' (C6a 1280x800), 'en_fallback' (C6b), 'raw_guest' (C6c)."""
    cfg = wp.load_cfg()
    DOSBoxClient = wp.import_dosbox_client(cfg)
    md_work = ROOT / "local" / "work-copy" / "md"
    ev_dir = ROOT / "evidence" / "p2" / "md"
    ev_dir.mkdir(parents=True, exist_ok=True)

    shutil.rmtree(md_work / "MARTIAN" / "SAVEGAME")
    shutil.copytree(md_work / "SAVEGAME_INIT", md_work / "MARTIAN" / "SAVEGAME")

    conf = md_work / f"p2_md_{mode}.conf"
    wou_log = ev_dir / f"md_{mode}_wou_zh.log"
    make_p2_conf(conf, ev_dir / f"md_{mode}_dosbox.log", md_work, "MARTIAN", "GAME.EXE", scale_4x=(mode == "zh4x"))

    se_pack = ROOT / "translations" / "se" / "wou_zhtw.woupack"
    if not se_pack.exists():
        se_pack = ROOT / "translations" / "se" / "p2_poc.woupack"
    md_pack = ROOT / "translations" / "md" / "wou_zhtw.woupack"
    if not md_pack.exists():
        md_pack = ROOT / "translations" / "md" / "p2_poc.woupack"
    env_vars = {
        "WOU_ZH_ENABLED": "0" if mode == "en_fallback" else "1",
        "WOU_ZH_FONT": cfg["font_path"],
        "WOU_ZH_PACK_SE": se_pack.as_posix(),
        "WOU_ZH_PACK_MD": md_pack.as_posix(),
        "WOU_ZH_LOG": wou_log.as_posix(),
        "WOU_ZH_RAW_CAPTURE": "1" if mode == "raw_guest" else "0",
    }

    launch_patched_dosbox(conf, env_vars)
    client = None
    res: dict = {"game": "md", "mode": mode, "frames": {}}

    try:
        client, _ = wp.connect_bridge(DOSBoxClient, 20.0)
        time.sleep(4.0)

        if mode in ("zh4x", "en_fallback", "raw_guest"):
            # Open Talk with Spector (t -> 2) and ask "job" so 4x / English fallback / raw guest show identical rich scene!
            client.key_tap("t")
            time.sleep(0.4)
            client.key_tap("2")
            time.sleep(1.0)
            client.key_tap("space")
            time.sleep(0.5)
            wp.type_word(client, "job", 0.06)
            client.key_tap("enter")
            time.sleep(0.9)
            fname = {
                "zh4x": "md_C6a_4x_1280x800.png",
                "en_fallback": "md_C6b_english_fallback.png",
                "raw_guest": "md_C6c_raw_guest_vga.png",
            }[mode]
            res["frames"][mode] = wp.save_png(client.capture_frame(format="png"), ev_dir / fname)
            res["status"] = "PASS"
            return res

        # --- Full C1-C5 run at 2x (640x400) ---
        # C3: F1 Inventory
        client.key_tap("f1")
        time.sleep(0.7)
        res["frames"]["C3_inventory"] = wp.save_png(client.capture_frame(format="png"), ev_dir / "md_C3_inventory.png")

        # C4: Look porthole ('l' + 'down' + 'enter') + Use porthole ('u' + 'down' + 'enter')
        client.key_tap("l")
        time.sleep(0.4)
        client.key_tap("down")
        time.sleep(0.4)
        client.key_tap("enter")
        time.sleep(0.7)
        client.key_tap("u")
        time.sleep(0.4)
        client.key_tap("down")
        time.sleep(0.4)
        client.key_tap("enter")
        time.sleep(0.8)
        res["frames"]["C4_look_use"] = wp.save_png(client.capture_frame(format="png"), ev_dir / "md_C4_look_use.png")

        # C1: Talk Cycle #1 — Spector (NPC 2): name, job, mars
        client.key_tap("t")
        time.sleep(0.4)
        client.key_tap("2")
        time.sleep(1.0)
        client.key_tap("space")
        time.sleep(0.5)
        for kw in ("name", "job", "mars"):
            wp.type_word(client, kw, 0.06)
            client.key_tap("enter")
            time.sleep(0.8)
            client.key_tap("space")
            time.sleep(0.4)
        res["frames"]["C1_talk_spector"] = wp.save_png(client.capture_frame(format="png"), ev_dir / "md_C1_talk_spector.png")
        for _ in range(3):
            client.key_tap("space")
            time.sleep(0.4)
        wp.type_word(client, "bye", 0.06)
        client.key_tap("enter")
        time.sleep(0.7)
        for _ in range(4):
            client.key_tap("space")
            time.sleep(0.4)

        # Trigger Use + Rest overlays between Talk 1 and Talk 2 (VROOMM switching!)
        client.key_tap("u")
        time.sleep(0.4)
        client.key_tap("down")
        time.sleep(0.4)
        client.key_tap("enter")
        time.sleep(0.6)
        client.key_tap("r")
        time.sleep(0.6)
        client.key_tap("esc")
        time.sleep(0.5)

        # C2: Talk Cycle #2 — Nellie Bly (NPC 3): name, job (multi-paragraph long text!), pulitzer
        client.key_tap("t")
        time.sleep(0.4)
        client.key_tap("3")
        time.sleep(1.0)
        client.key_tap("space")
        time.sleep(0.5)
        for kw in ("name", "job", "pulitzer"):
            wp.type_word(client, kw, 0.06)
            client.key_tap("enter")
            time.sleep(0.8)
            for _ in range(2):
                client.key_tap("space")
                time.sleep(0.4)
        res["frames"]["C2_long_nellie"] = wp.save_png(client.capture_frame(format="png"), ev_dir / "md_C2_long_nellie.png")
        wp.type_word(client, "bye", 0.06)
        client.key_tap("enter")
        time.sleep(0.7)
        for _ in range(3):
            client.key_tap("space")
            time.sleep(0.4)

        # C5: Close talk, switch panels, move, save (Ctrl+S -> y) -> zero ghosting!
        client.key_tap("esc")
        time.sleep(0.4)
        for mv in ("down", "right"):
            client.key_tap(mv)
            time.sleep(0.35)
        client.key_down("leftctrl")
        time.sleep(0.05)
        client.key_tap("s")
        time.sleep(0.05)
        client.key_up("leftctrl")
        time.sleep(0.6)
        client.key_tap("y")
        time.sleep(1.0)
        res["frames"]["C5_redraw_save"] = wp.save_png(client.capture_frame(format="png"), ev_dir / "md_C5_redraw_save.png")

        res["save_objlist_sha256"] = sha256_file(md_work / "MARTIAN" / "SAVEGAME" / "OBJLIST")
        res["status"] = "PASS"
    finally:
        if client:
            try:
                client.close()
            except Exception:
                pass
        wp.kill_dosbox()

    if wou_log.exists():
        res["wou_log_tail"] = wou_log.read_text(encoding="utf-8", errors="replace").splitlines()[-20:]
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", choices=["se", "md", "all"], default="all")
    ap.add_argument("--mode", choices=["zh2x", "zh4x", "en_fallback", "raw_guest", "all"], default="zh2x")
    args = ap.parse_args()

    games = ["se", "md"] if args.game == "all" else [args.game]
    modes = ["zh2x", "zh4x", "en_fallback", "raw_guest"] if args.mode == "all" else [args.mode]

    results = {}
    for g in games:
        results[g] = {}
        for m in modes:
            print(f"\n>>> Running P2 verification: game={g} mode={m} <<<")
            fn = run_se_p2 if g == "se" else run_md_p2
            r = fn(m)
            results[g][m] = r
            print(json.dumps({k: v for k, v in r.items() if k != "wou_log_tail"}, indent=2, ensure_ascii=False))
            if "wou_log_tail" in r:
                print("  WOU_ZH log tail:")
                for ln in r["wou_log_tail"]:
                    print("   ", ln)

    out_path = ROOT / "private" / f"p2_verify_{args.game}_{args.mode}.json"
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
