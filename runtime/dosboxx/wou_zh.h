/*
 * Worlds of Ultima Traditional Chinese High-Res Localization
 * DOSBox-X Native Integration Interface (wou_zh.h)
 *
 * SPDX-License-Identifier: GPL-2.0-or-later
 */

#ifndef DOSBOX_WOU_ZH_H
#define DOSBOX_WOU_ZH_H

#include "dosbox.h"
#include <cstdint>

/* Initialize subsystem once at DOSBox-X startup (reads env/config, loads FreeType font). */
void WOU_ZH_Init(void);
void WOU_ZH_Shutdown(void);

/* Called from DOS_Execute (LOADNGO) and DOS_Terminate to activate/deactivate
 * hooks with strict SHA-256 + RAM signature version guard. */
void WOU_ZH_OnDosExecute(const char *dos_name, uint16_t psp_seg);
void WOU_ZH_OnDosTerminate(uint16_t psp_seg);

/* Ultra-fast inline check for CPU loop: false when no supported WOU game is active. */
extern bool g_wou_zh_hooks_active;
static inline bool WOU_ZH_HasActiveHooks(void) {
    return g_wou_zh_hooks_active;
}

/* Called at instruction boundary when g_wou_zh_hooks_active is true.
 * Returns true ONLY if the hook cleanly completed a skipped Pascal call
 * (e.g. CON_DrawCharCb English draw suppression via RETF 6) and updated CS:IP/SP. */
bool WOU_ZH_OnInstruction(void);

/* True when any high-resolution CJK overlay window is currently active. */
bool WOU_ZH_IsOverlayVisible(void);

/* Composite active high-resolution CJK overlay layers onto a 32bpp scaled surface
 * (used in RENDER_EndUpdate right before GFX_EndUpdate).
 * out_base points to pixel (0,0) of the scaled output buffer (width x height, stride=pitch).
 * r_shift, g_shift, b_shift give the 32bpp channel bit shifts (e.g. 16,8,0 for BGRA). */
void WOU_ZH_CompositeSurface32(
    uint8_t *out_base, Bitu out_width, Bitu out_height, Bitu out_pitch,
    unsigned int r_shift, unsigned int g_shift, unsigned int b_shift,
    const uint8_t *vga_src_8bpp, Bitu vga_w, Bitu vga_h, Bitu vga_pitch,
    const uint8_t *vga_pal_rgba);

/* Composite active high-resolution CJK overlay layers onto an RGBA8888 buffer
 * (used by DEBUG_AI_CheckPendingFrameCapture so automated verification captures
 * the real high-res composited output; returns true if composited). */
bool WOU_ZH_CompositeRGBA8888(
    uint8_t *rgba_buf, Bitu out_width, Bitu out_height,
    const uint8_t *vga_src_8bpp, Bitu vga_w, Bitu vga_h, Bitu vga_pitch,
    const uint8_t *vga_pal_rgba);

/* Whether frame capture should return composited high-res output (default true when active;
 * set WOU_ZH_RAW_CAPTURE=1 to capture pre-composite guest VGA frame for side-by-side proof). */
bool WOU_ZH_WantCompositedCapture(void);

/* Desired capture scale factor (2 for 640x400, 4 for 1280x800) based on current scaler. */
unsigned int WOU_ZH_GetCaptureScale(Bitu render_out_w, Bitu render_out_h);

/* Interactive P4/P5 Input & U7 Mouse UX hooks (called from sdlmain.cpp event loop). */
bool WOU_ZH_IsInTalkInput(void);
void WOU_ZH_OnMouseMove(int win_x, int win_y, int surf_w, int surf_h);
/* Returns true if the left click hit a clickable red keyword, scrollbar, or quick-keyword pill. */
bool WOU_ZH_OnMouseClick(int win_x, int win_y, int surf_w, int surf_h);
/* Unified mouse button handler (sdl_btn: 1=left, 2=middle, 3=right; is_down: press/release).
 * Handles clickable overlays AND Ultima VII-style mouse mode. Returns true when consumed. */
bool WOU_ZH_OnMouseButton(int sdl_btn, bool is_down, int win_x, int win_y, int surf_w, int surf_h);
/* True while U7 mouse mode is executing a synthetic multi-step drag/click so host mouse jitter
 * does not overwrite the synthetic guest cursor coordinates mid-action. */
bool WOU_ZH_IsU7ActionBusy(void);
/* Returns true if mouse wheel scrolled the active dialogue history (delta_lines > 0 scrolls up). */
bool WOU_ZH_OnMouseWheel(int delta_lines);
/* Returns true if a shortcut key (F5-F9) or active Chinese IME edit key (Enter/BS/Esc) was consumed. */
bool WOU_ZH_OnKeyDown(int sdl_sym);
/* Called when Windows IME commits UTF-16 text (SDL1 SDL_FlushIMString) or UTF-8 (SDL2 SDL_TEXTINPUT).
 * Returns true if consumed by active WOU talk input buffer. */
bool WOU_ZH_OnImeUtf16(const uint16_t *utf16, int len);
bool WOU_ZH_OnImeUtf8(const char *utf8);

#endif /* DOSBOX_WOU_ZH_H */
