#!/usr/bin/env python3
"""Idempotently apply the GPL-2.0 WOU-ZH native hook + FreeType high-res overlay patch
to a local DOSBox-X build tree (e.g. build/dosbox-x-wou)."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SRC_DIR = ROOT / "runtime" / "dosboxx"
DEFAULT_TARGET = ROOT / "build" / "dosbox-x-wou"


def patch_once(path: Path, marker: str, target: str, replacement: str) -> None:
    text = path.read_text(encoding="utf-8", errors="surrogateescape")
    if marker in text:
        print(f"[SKIP] {path.name}: already contains '{marker}'")
        return
    if target not in text:
        raise RuntimeError(f"Patch target not found in {path}: {target!r}")
    path.write_text(text.replace(target, replacement, 1), encoding="utf-8", errors="surrogateescape")
    print(f"[OK]   Patched {path.name} ({marker})")


def main() -> int:
    target_root = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_TARGET
    if not (target_root / "src" / "gui" / "render.cpp").exists():
        raise SystemExit(f"Target DOSBox-X tree not found: {target_root}")

    # 1. Sync our clean GPL-2.0 source files into src/misc/
    misc_dir = target_root / "src" / "misc"
    for fname in ("wou_zh.h", "wou_zh_core.h", "wou_zh_core.cpp", "wou_zh_dosbox.cpp"):
        shutil.copy2(SRC_DIR / fname, misc_dir / fname)
        print(f"[SYNC] {fname} -> {misc_dir / fname}")

    # 2. src/cpu/core_normal.cpp
    core_normal = target_root / "src" / "cpu" / "core_normal.cpp"
    patch_once(
        core_normal,
        "WOU_ZH_HOOK_INCLUDE",
        '#include "instructions.h"',
        '#include "instructions.h"\n#include "../misc/wou_zh.h" /* WOU_ZH_HOOK_INCLUDE */',
    )
    patch_once(
        core_normal,
        "WOU_ZH_HOOK_CALL",
        "\t\tcycle_count++;",
        "\t\tif (GCC_UNLIKELY(WOU_ZH_HasActiveHooks())) { /* WOU_ZH_HOOK_CALL */\n"
        "\t\t\tif (WOU_ZH_OnInstruction()) continue;\n"
        "\t\t}\n"
        "\t\tcycle_count++;",
    )

    # 3. src/dos/dos_execute.cpp
    dos_exec = target_root / "src" / "dos" / "dos_execute.cpp"
    patch_once(
        dos_exec,
        "WOU_ZH_EXEC_INCLUDE",
        '#include "dos_inc.h"',
        '#include "dos_inc.h"\n#include "../misc/wou_zh.h" /* WOU_ZH_EXEC_INCLUDE */',
    )
    patch_once(
        dos_exec,
        "WOU_ZH_TERMINATE_HOOK",
        "void DOS_Terminate(uint16_t pspseg,bool tsr,uint8_t exitcode) {",
        "void DOS_Terminate(uint16_t pspseg,bool tsr,uint8_t exitcode) {\n"
        "\tWOU_ZH_OnDosTerminate(pspseg); /* WOU_ZH_TERMINATE_HOOK */",
    )
    patch_once(
        dos_exec,
        "WOU_ZH_SAVE_NAME",
        "bool DOS_Execute(const char* name, PhysPt block_pt, uint16_t flags) {",
        "bool DOS_Execute(const char* name, PhysPt block_pt, uint16_t flags) {\n"
        "\tconst char* wou_exec_name = name; /* WOU_ZH_SAVE_NAME */",
    )
    patch_once(
        dos_exec,
        "WOU_ZH_OVERLAY_HOOK",
        "\tif(flags == OVERLAY) {",
        "\tif(flags == OVERLAY) {\n"
        "\t\tWOU_ZH_OnDosExecute(wou_exec_name, (uint16_t)(loadseg - 0x10)); /* WOU_ZH_OVERLAY_HOOK */",
    )
    patch_once(
        dos_exec,
        "WOU_ZH_EXECUTE_HOOK_V2",
        "\tif (flags==LOAD) {",
        "\tif (flags==LOAD || flags==LOADNGO) WOU_ZH_OnDosExecute(wou_exec_name, pspseg); /* WOU_ZH_EXECUTE_HOOK_V2 */\n"
        "\tif (flags==LOAD) {",
    )

    # 4. src/gui/render.cpp
    render_cpp = target_root / "src" / "gui" / "render.cpp"
    patch_once(
        render_cpp,
        "WOU_ZH_RENDER_INCLUDE",
        '#include "render.h"',
        '#include "render.h"\n#include "../misc/wou_zh.h" /* WOU_ZH_RENDER_INCLUDE */\nstatic uint8_t *g_wou_frame_out_base = nullptr;',
    )
    patch_once(
        render_cpp,
        "WOU_ZH_FORCE_FULLFRAME",
        "    if (GCC_UNLIKELY( render.scale.clearCache) ) {\n//      LOG_MSG(\"Clearing cache\");\n        //Will always have to update the screen with this one anyway, so let's update already\n        if (GCC_UNLIKELY(!GFX_StartUpdate( render.scale.outWrite, render.scale.outPitch )))\n            return false;\n        render.fullFrame = true;\n        vga.draw.must_complete_frame = true;\n        RENDER_DrawLine = RENDER_ClearCacheHandler;",
        "    g_wou_frame_out_base = nullptr;\n"
        "    if (GCC_UNLIKELY( render.scale.clearCache || WOU_ZH_IsOverlayVisible() )) { /* WOU_ZH_FORCE_FULLFRAME */\n"
        "        if (GCC_UNLIKELY(!GFX_StartUpdate( render.scale.outWrite, render.scale.outPitch )))\n"
        "            return false;\n"
        "        g_wou_frame_out_base = render.scale.outWrite;\n"
        "        render.fullFrame = true;\n"
        "        vga.draw.must_complete_frame = true;\n"
        "        RENDER_DrawLine = RENDER_ClearCacheHandler;",
    )
    patch_once(
        render_cpp,
        "WOU_ZH_COMPOSITE_SURFACE",
        "        if ( render.scale.outWrite) {\n            GFX_EndUpdate( abort? NULL : Scaler_ChangedLines );",
        "        if ( render.scale.outWrite) {\n"
        "            if (!abort && g_wou_frame_out_base && WOU_ZH_IsOverlayVisible() && sdl.draw.width >= 640 && sdl.draw.height >= 400) { /* WOU_ZH_COMPOSITE_SURFACE */\n"
        "                unsigned int rs = 16, gs = 8, bs = 0;\n"
        "                if (sdl.surface && sdl.surface->format && sdl.surface->format->BytesPerPixel == 4) {\n"
        "                    rs = sdl.surface->format->Rshift;\n"
        "                    gs = sdl.surface->format->Gshift;\n"
        "                    bs = sdl.surface->format->Bshift;\n"
        "                }\n"
        "                WOU_ZH_CompositeSurface32(\n"
        "                    g_wou_frame_out_base, sdl.draw.width, sdl.draw.height, render.scale.outPitch,\n"
        "                    rs, gs, bs,\n"
        "                    (const uint8_t*)scalerSourceCacheBuffer,\n"
        "                    render.src.width, render.src.height, render.scale.cachePitch,\n"
        "                    (const uint8_t*)&render.pal.rgb);\n"
        "            }\n"
        "            g_wou_frame_out_base = nullptr;\n"
        "            GFX_EndUpdate( abort? NULL : Scaler_ChangedLines );",
    )

    # 5. src/debug/debug_ai.cpp (optional: MCP fork only; fix CAPTURE_FLAG_DBLW + high-res composited PNG capture)
    debug_ai = target_root / "src" / "debug" / "debug_ai.cpp"
    if debug_ai.exists():
        patch_once(
            debug_ai,
            "WOU_ZH_DEBUG_AI_INCLUDE",
            '#include "debug_ai.h"',
            '#include "debug_ai.h"\n#include "sdlmain.h"\n#include "../misc/wou_zh.h" /* WOU_ZH_DEBUG_AI_INCLUDE */',
        )
        patch_once(
            debug_ai,
            "WOU_ZH_DBLW_FIX",
            "            uint8_t *dst = dstLine + (size_t)x * 4;",
            "            uint8_t *dst = dstLine + (dblw ? (size_t)x * 2 : (size_t)x) * 4; /* WOU_ZH_DBLW_FIX */",
        )
        patch_once(
            debug_ai,
            "WOU_ZH_COMPOSITE_CAPTURE",
            "    std::vector<uint8_t> rgba = UnpackFrameToRGBA8888(width, height, bpp, pitch, flags, data, pal, nativeW, nativeH);",
            "    std::vector<uint8_t> rgba = UnpackFrameToRGBA8888(width, height, bpp, pitch, flags, data, pal, nativeW, nativeH);\n"
            "    if (WOU_ZH_WantCompositedCapture() && nativeW >= 640 && nativeH >= 400) { /* WOU_ZH_COMPOSITE_CAPTURE */\n"
            "        unsigned int capScale = WOU_ZH_GetCaptureScale(sdl.draw.width, sdl.draw.height);\n"
            "        if (capScale == 4 && nativeW == 640 && nativeH == 400) {\n"
            "            std::vector<uint8_t> up(1280u * 800u * 4u);\n"
            "            for (Bitu y = 0; y < 800; ++y) {\n"
            "                const uint8_t *sr = rgba.data() + (size_t)(y >> 1) * 640u * 4u;\n"
            "                uint8_t *dr = up.data() + (size_t)y * 1280u * 4u;\n"
            "                for (Bitu x = 0; x < 640; ++x) {\n"
            "                    const uint8_t *sp = sr + x * 4u;\n"
            "                    uint8_t *dp = dr + x * 8u;\n"
            "                    dp[0]=sp[0]; dp[1]=sp[1]; dp[2]=sp[2]; dp[3]=sp[3];\n"
            "                    dp[4]=sp[0]; dp[5]=sp[1]; dp[6]=sp[2]; dp[7]=sp[3];\n"
            "                }\n"
            "            }\n"
            "            rgba = std::move(up);\n"
            "            nativeW = 1280;\n"
            "            nativeH = 800;\n"
            "        }\n"
            "        WOU_ZH_CompositeRGBA8888(rgba.data(), nativeW, nativeH, data, width, height, pitch, pal);\n"
            "    }",
        )
    else:
        print("[SKIP] debug_ai.cpp not present (upstream DOSBox-X tree)")

    # 6. src/gui/sdlmain.cpp (P4 interactive input UX: clickable red keywords, quick bar & Chinese IME)
    sdlmain = target_root / "src" / "gui" / "sdlmain.cpp"
    patch_once(
        sdlmain,
        "WOU_ZH_SDLMAIN_INCLUDE",
        '#include "render.h"',
        '#include "render.h"\n#include "../misc/wou_zh.h" /* WOU_ZH_SDLMAIN_INCLUDE */',
    )
    sdlmain_text = sdlmain.read_text(encoding="utf-8", errors="surrogateescape")
    if "WOU_ZH_SDL1_U7_MOUSE" not in sdlmain_text:
        patch_once(
            sdlmain,
            "WOU_ZH_SDL1_MOUSE",
            "        case SDL_MOUSEMOTION:\n"
            "            HandleMouseMotion(&event.motion);\n"
            "            break;\n"
            "        case SDL_MOUSEBUTTONDOWN:\n"
            "        case SDL_MOUSEBUTTONUP:\n"
            "            HandleMouseButton(&event.button,&event.motion);\n"
            "            break;",
            "        case SDL_MOUSEMOTION:\n"
            "            if (WOU_ZH_HasActiveHooks()) WOU_ZH_OnMouseMove(event.motion.x, event.motion.y, (int)sdl.draw.width, (int)sdl.draw.height); /* WOU_ZH_SDL1_MOUSE */\n"
            "            HandleMouseMotion(&event.motion);\n"
            "            break;\n"
            "        case SDL_MOUSEBUTTONDOWN:\n"
            "            if (event.button.button == SDL_BUTTON_LEFT && WOU_ZH_HasActiveHooks() && WOU_ZH_OnMouseClick(event.button.x, event.button.y, (int)sdl.draw.width, (int)sdl.draw.height)) break;\n"
            "            HandleMouseButton(&event.button,&event.motion);\n"
            "            break;\n"
            "        case SDL_MOUSEBUTTONUP:\n"
            "            HandleMouseButton(&event.button,&event.motion);\n"
            "            break;",
        )
        patch_once(
            sdlmain,
            "WOU_ZH_SDL1_WHEEL",
            "        case SDL_MOUSEBUTTONDOWN:\n"
            "            if (event.button.button == SDL_BUTTON_LEFT && WOU_ZH_HasActiveHooks() && WOU_ZH_OnMouseClick(event.button.x, event.button.y, (int)sdl.draw.width, (int)sdl.draw.height)) break;",
            "        case SDL_MOUSEBUTTONDOWN:\n"
            "            if (event.button.button == SDL_BUTTON_WHEELUP && WOU_ZH_HasActiveHooks() && WOU_ZH_OnMouseWheel(3)) break; /* WOU_ZH_SDL1_WHEEL */\n"
            "            if (event.button.button == SDL_BUTTON_WHEELDOWN && WOU_ZH_HasActiveHooks() && WOU_ZH_OnMouseWheel(-3)) break;\n"
            "            if (event.button.button == SDL_BUTTON_LEFT && WOU_ZH_HasActiveHooks() && WOU_ZH_OnMouseClick(event.button.x, event.button.y, (int)sdl.draw.width, (int)sdl.draw.height)) break;",
        )
    patch_once(
        sdlmain,
        "WOU_ZH_SDL1_U7_MOUSE",
        "        case SDL_MOUSEMOTION:\n"
        "            if (WOU_ZH_HasActiveHooks()) WOU_ZH_OnMouseMove(event.motion.x, event.motion.y, (int)sdl.draw.width, (int)sdl.draw.height); /* WOU_ZH_SDL1_MOUSE */\n"
        "            HandleMouseMotion(&event.motion);\n"
        "            break;\n"
        "        case SDL_MOUSEBUTTONDOWN:\n"
        "            if (event.button.button == SDL_BUTTON_WHEELUP && WOU_ZH_HasActiveHooks() && WOU_ZH_OnMouseWheel(3)) break; /* WOU_ZH_SDL1_WHEEL */\n"
        "            if (event.button.button == SDL_BUTTON_WHEELDOWN && WOU_ZH_HasActiveHooks() && WOU_ZH_OnMouseWheel(-3)) break;\n"
        "            if (event.button.button == SDL_BUTTON_LEFT && WOU_ZH_HasActiveHooks() && WOU_ZH_OnMouseClick(event.button.x, event.button.y, (int)sdl.draw.width, (int)sdl.draw.height)) break;\n"
        "            HandleMouseButton(&event.button,&event.motion);\n"
        "            break;\n"
        "        case SDL_MOUSEBUTTONUP:\n"
        "            HandleMouseButton(&event.button,&event.motion);\n"
        "            break;",
        "        case SDL_MOUSEMOTION:\n"
        "            if (WOU_ZH_HasActiveHooks()) { /* WOU_ZH_SDL1_U7_MOUSE */\n"
        "                int cw = (sdl.clip.w > 0) ? (int)sdl.clip.w : (int)sdl.draw.width;\n"
        "                int ch = (sdl.clip.h > 0) ? (int)sdl.clip.h : (int)sdl.draw.height;\n"
        "                WOU_ZH_OnMouseMove((int)event.motion.x - (int)sdl.clip.x, (int)event.motion.y - (int)sdl.clip.y, cw, ch);\n"
        "            }\n"
        "            HandleMouseMotion(&event.motion);\n"
        "            break;\n"
        "        case SDL_MOUSEBUTTONDOWN:\n"
        "            if (event.button.button == SDL_BUTTON_WHEELUP && WOU_ZH_HasActiveHooks() && WOU_ZH_OnMouseWheel(3)) break; /* WOU_ZH_SDL1_WHEEL */\n"
        "            if (event.button.button == SDL_BUTTON_WHEELDOWN && WOU_ZH_HasActiveHooks() && WOU_ZH_OnMouseWheel(-3)) break;\n"
        "            if ((event.button.button == SDL_BUTTON_LEFT || event.button.button == SDL_BUTTON_RIGHT) && WOU_ZH_HasActiveHooks()) {\n"
        "                int cw = (sdl.clip.w > 0) ? (int)sdl.clip.w : (int)sdl.draw.width;\n"
        "                int ch = (sdl.clip.h > 0) ? (int)sdl.clip.h : (int)sdl.draw.height;\n"
        "                int cx = (int)event.button.x - (int)sdl.clip.x;\n"
        "                int cy = (int)event.button.y - (int)sdl.clip.y;\n"
        "                if (cx >= 0 && cy >= 0 && cx < cw && cy < ch && WOU_ZH_OnMouseButton((int)event.button.button, true, cx, cy, cw, ch)) break;\n"
        "            }\n"
        "            HandleMouseButton(&event.button,&event.motion);\n"
        "            break;\n"
        "        case SDL_MOUSEBUTTONUP:\n"
        "            if ((event.button.button == SDL_BUTTON_LEFT || event.button.button == SDL_BUTTON_RIGHT) && WOU_ZH_HasActiveHooks()) {\n"
        "                int cw = (sdl.clip.w > 0) ? (int)sdl.clip.w : (int)sdl.draw.width;\n"
        "                int ch = (sdl.clip.h > 0) ? (int)sdl.clip.h : (int)sdl.draw.height;\n"
        "                int cx = (int)event.button.x - (int)sdl.clip.x;\n"
        "                int cy = (int)event.button.y - (int)sdl.clip.y;\n"
        "                if (WOU_ZH_OnMouseButton((int)event.button.button, false, cx, cy, cw, ch)) break;\n"
        "            }\n"
        "            HandleMouseButton(&event.button,&event.motion);\n"
        "            break;",
    )
    patch_once(
        sdlmain,
        "WOU_ZH_SDL1_U7_BUSY_GUARD",
        "            if (WOU_ZH_HasActiveHooks()) { /* WOU_ZH_SDL1_U7_MOUSE */\n"
        "                int cw = (sdl.clip.w > 0) ? (int)sdl.clip.w : (int)sdl.draw.width;\n"
        "                int ch = (sdl.clip.h > 0) ? (int)sdl.clip.h : (int)sdl.draw.height;\n"
        "                WOU_ZH_OnMouseMove((int)event.motion.x - (int)sdl.clip.x, (int)event.motion.y - (int)sdl.clip.y, cw, ch);\n"
        "            }\n"
        "            HandleMouseMotion(&event.motion);",
        "            if (WOU_ZH_HasActiveHooks()) { /* WOU_ZH_SDL1_U7_MOUSE */\n"
        "                int cw = (sdl.clip.w > 0) ? (int)sdl.clip.w : (int)sdl.draw.width;\n"
        "                int ch = (sdl.clip.h > 0) ? (int)sdl.clip.h : (int)sdl.draw.height;\n"
        "                WOU_ZH_OnMouseMove((int)event.motion.x - (int)sdl.clip.x, (int)event.motion.y - (int)sdl.clip.y, cw, ch);\n"
        "                if (WOU_ZH_IsU7ActionBusy()) break; /* WOU_ZH_SDL1_U7_BUSY_GUARD */\n"
        "            }\n"
        "            HandleMouseMotion(&event.motion);",
    )
    patch_once(
        sdlmain,
        "WOU_ZH_SDL1_IME_AND_HOTKEY",
        "        case SDL_KEYDOWN:\n"
        "        case SDL_KEYUP:\n"
        "            // ignore event alt+tab",
        "        case SDL_KEYDOWN:\n"
        "        case SDL_KEYUP:\n"
        "            if (event.type == SDL_KEYDOWN && WOU_ZH_HasActiveHooks() && WOU_ZH_OnKeyDown((int)event.key.keysym.sym)) break; /* WOU_ZH_SDL1_IME_AND_HOTKEY */\n"
        "            // ignore event alt+tab",
    )
    patch_once(
        sdlmain,
        "WOU_ZH_SDL1_FLUSH_IME",
        "\t\t\t\t\tuint16_t *buff = (uint16_t *)malloc((len + 1)*sizeof(uint16_t)), uname[2];\n"
        "\t\t\t\t\tSDL_FlushIMString(buff);",
        "\t\t\t\t\tuint16_t *buff = (uint16_t *)malloc((len + 1)*sizeof(uint16_t)), uname[2];\n"
        "\t\t\t\t\tSDL_FlushIMString(buff);\n"
        "\t\t\t\t\tif (WOU_ZH_HasActiveHooks() && WOU_ZH_OnImeUtf16(buff, len)) { free(buff); break; } /* WOU_ZH_SDL1_FLUSH_IME */",
    )

    # 6b. src/gui/sdlmain.cpp SDL2 event loop (macOS / Linux / Windows SDL2 builds)
    patch_once(
        sdlmain,
        "WOU_ZH_SDL2_U7_MOUSE",
        "        case SDL_MOUSEMOTION:\n"
        "            if (sdl.desktop.type == SCREEN_GAMELINK) break;\n"
        "#if defined(C_SDL2)\n"
        "            if (touchscreen_finger_lock == no_finger_id &&\n"
        "                touchscreen_touch_lock == no_touch_id &&\n"
        "                event.motion.which != SDL_TOUCH_MOUSEID) { /* don't handle mouse events faked by touchscreen */\n"
        "                HandleMouseMotion(&event.motion);\n"
        "            }",
        "        case SDL_MOUSEMOTION:\n"
        "            if (sdl.desktop.type == SCREEN_GAMELINK) break;\n"
        "#if defined(C_SDL2)\n"
        "            if (touchscreen_finger_lock == no_finger_id &&\n"
        "                touchscreen_touch_lock == no_touch_id &&\n"
        "                event.motion.which != SDL_TOUCH_MOUSEID) { /* don't handle mouse events faked by touchscreen */\n"
        "                if (WOU_ZH_HasActiveHooks()) { /* WOU_ZH_SDL2_U7_MOUSE */\n"
        "                    int cw = (sdl.clip.w > 0) ? (int)sdl.clip.w : (int)sdl.draw.width;\n"
        "                    int ch = (sdl.clip.h > 0) ? (int)sdl.clip.h : (int)sdl.draw.height;\n"
        "                    WOU_ZH_OnMouseMove((int)event.motion.x - (int)sdl.clip.x, (int)event.motion.y - (int)sdl.clip.y, cw, ch);\n"
        "                    if (WOU_ZH_IsU7ActionBusy()) break;\n"
        "                }\n"
        "                HandleMouseMotion(&event.motion);\n"
        "            }",
    )
    patch_once(
        sdlmain,
        "WOU_ZH_SDL2_MOUSE_BTN",
        "        case SDL_MOUSEBUTTONDOWN:\n"
        "        case SDL_MOUSEBUTTONUP:\n"
        "            if (sdl.desktop.type == SCREEN_GAMELINK) break;\n"
        "#if defined(C_SDL2)\n"
        "            if (touchscreen_finger_lock == no_finger_id &&\n"
        "                touchscreen_touch_lock == no_touch_id &&\n"
        "                event.button.which != SDL_TOUCH_MOUSEID) { /* don't handle mouse events faked by touchscreen */\n"
        "                HandleMouseButton(&event.button,&event.motion);\n"
        "            }",
        "        case SDL_MOUSEBUTTONDOWN:\n"
        "        case SDL_MOUSEBUTTONUP:\n"
        "            if (sdl.desktop.type == SCREEN_GAMELINK) break;\n"
        "#if defined(C_SDL2)\n"
        "            if (touchscreen_finger_lock == no_finger_id &&\n"
        "                touchscreen_touch_lock == no_touch_id &&\n"
        "                event.button.which != SDL_TOUCH_MOUSEID) { /* don't handle mouse events faked by touchscreen */\n"
        "                if ((event.button.button == SDL_BUTTON_LEFT || event.button.button == SDL_BUTTON_RIGHT) && WOU_ZH_HasActiveHooks()) { /* WOU_ZH_SDL2_MOUSE_BTN */\n"
        "                    int cw = (sdl.clip.w > 0) ? (int)sdl.clip.w : (int)sdl.draw.width;\n"
        "                    int ch = (sdl.clip.h > 0) ? (int)sdl.clip.h : (int)sdl.draw.height;\n"
        "                    int cx = (int)event.button.x - (int)sdl.clip.x;\n"
        "                    int cy = (int)event.button.y - (int)sdl.clip.y;\n"
        "                    bool down = (event.type == SDL_MOUSEBUTTONDOWN);\n"
        "                    if ((!down || (cx >= 0 && cy >= 0 && cx < cw && cy < ch)) && WOU_ZH_OnMouseButton((int)event.button.button, down, cx, cy, cw, ch)) break;\n"
        "                }\n"
        "                HandleMouseButton(&event.button,&event.motion);\n"
        "            }",
    )
    patch_once(
        sdlmain,
        "WOU_ZH_SDL2_WHEEL",
        "\t\tcase SDL_MOUSEWHEEL:\n"
        "            if (sdl.desktop.type == SCREEN_GAMELINK) break;",
        "\t\tcase SDL_MOUSEWHEEL:\n"
        "            if (sdl.desktop.type == SCREEN_GAMELINK) break;\n"
        "            if (WOU_ZH_HasActiveHooks() && event.wheel.y != 0) { /* WOU_ZH_SDL2_WHEEL */\n"
        "                int wdelta = (event.wheel.y > 0) ? 3 : -3;\n"
        "                if (WOU_ZH_OnMouseWheel(wdelta)) break;\n"
        "            }",
    )
    patch_once(
        sdlmain,
        "WOU_ZH_SDL2_IME_UTF8",
        "        case SDL_TEXTINPUT:\n"
        "            if (sdl.desktop.type == SCREEN_GAMELINK) break;",
        "        case SDL_TEXTINPUT:\n"
        "            if (sdl.desktop.type == SCREEN_GAMELINK) break;\n"
        "            if (WOU_ZH_HasActiveHooks() && WOU_ZH_OnImeUtf8(event.text.text)) break; /* WOU_ZH_SDL2_IME_UTF8 */",
    )
    patch_once(
        sdlmain,
        "WOU_ZH_SDL2_KEYDOWN",
        "        case SDL_KEYDOWN:\n"
        "        case SDL_KEYUP:\n"
        "            if (sdl.desktop.type == SCREEN_GAMELINK) break;",
        "        case SDL_KEYDOWN:\n"
        "        case SDL_KEYUP:\n"
        "            if (sdl.desktop.type == SCREEN_GAMELINK) break;\n"
        "            if (event.type == SDL_KEYDOWN && WOU_ZH_HasActiveHooks() && WOU_ZH_OnKeyDown((int)event.key.keysym.sym)) break; /* WOU_ZH_SDL2_KEYDOWN */",
    )

    # 7. vs/dosbox-x.vcxproj (Windows Visual Studio builds)
    vcxproj = target_root / "vs" / "dosbox-x.vcxproj"
    if vcxproj.exists():
        vtext = vcxproj.read_text(encoding="utf-8", errors="ignore")
        if "wou_zh_dosbox.cpp" in vtext:
            print(f"[SKIP] {vcxproj.name}: already contains 'wou_zh_dosbox.cpp'")
        else:
            anchor = None
            for cand in (
                '    <ClCompile Include="..\\src\\debug\\debug_ai.cpp" />',
                '    <ClCompile Include="..\\src\\misc\\mkdir_p.cpp" />',
                '    <ClCompile Include="..\\src\\misc\\support.cpp" />',
            ):
                if cand in vtext:
                    anchor = cand
                    break
            if anchor is not None:
                patch_once(
                    vcxproj,
                    "wou_zh_dosbox.cpp",
                    anchor,
                    anchor + "\n"
                    '    <ClCompile Include="..\\src\\misc\\wou_zh_core.cpp">\n'
                    '      <AdditionalOptions>/utf-8 %(AdditionalOptions)</AdditionalOptions>\n'
                    '    </ClCompile>\n'
                    '    <ClCompile Include="..\\src\\misc\\wou_zh_dosbox.cpp">\n'
                    '      <AdditionalOptions>/utf-8 %(AdditionalOptions)</AdditionalOptions>\n'
                    '    </ClCompile>',
                )
            else:
                print(f"[SKIP] {vcxproj.name}: no known anchor (non-VS build)")

    # 8. src/misc/Makefile.am (macOS / Linux autotools builds)
    misc_mk = target_root / "src" / "misc" / "Makefile.am"
    if misc_mk.exists():
        patch_once(
            misc_mk,
            "wou_zh_dosbox.cpp",
            "mkdir_p.cpp",
            "mkdir_p.cpp wou_zh_core.cpp wou_zh_dosbox.cpp",
        )

    print("WOU-ZH patch applied cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
