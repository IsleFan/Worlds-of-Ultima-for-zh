#!/usr/bin/env python3
"""P1 Step 8 synthetic high-res CJK tail-composition smoke test (640x400 & 1280x800).

Demonstrates logical 320x200 WOU TextWindows[1..3] coordinates scaled cleanly to native
2x (640x400, 16px glyph) and 4x (1280x800, 32px glyph) composited frames with complex
Traditional Chinese glyphs, punctuation, ASCII, and digits.

NOTE: Strictly a P1 synthetic composition smoke; live DOSBox-X compositor PoC belongs to P2.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent

# Exact verified WOU TextWindows[1..3] logical rectangles (320x200 VGA space)
LOGICAL_W, LOGICAL_H = 320, 200
WINDOWS = {
    "window_1_status": (23 * 8, 1 * 8, 16 * 8, 13 * 8),   # (184, 8, 128, 104)
    "window_2_talk":   (2 * 8,  3 * 8, 18 * 8, 16 * 8),   # (16, 24, 144, 128)
    "window_3_log":    (23 * 8, 16 * 8, 16 * 8, 8 * 8),   # (184, 128, 128, 64)
}


def find_cjk_font() -> Path:
    candidates = [
        Path("C:/Windows/Fonts/msjh.ttc"),
        Path("C:/Windows/Fonts/msjhl.ttc"),
        Path("C:/Windows/Fonts/mingliu.ttc"),
        Path("C:/Windows/Fonts/kaiu.ttf"),
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError("No Windows CJK TTF/TTC font found for P1 synthetic smoke")


def build_synthetic_vga_320x200() -> Image.Image:
    """Create a synthetic 320x200 mock VGA framebuffer matching WOU panel layout."""
    img = Image.new("RGB", (LOGICAL_W, LOGICAL_H), (24, 28, 24))
    dr = ImageDraw.Draw(img)
    # Outer frame border
    dr.rectangle([0, 0, 319, 199], outline=(110, 92, 62), width=2)
    # Paper background for each window
    for name, (x, y, w, h) in WINDOWS.items():
        dr.rectangle([x - 2, y - 2, x + w + 1, y + h + 1], outline=(90, 72, 44), fill=(176, 152, 112))
    return img


def composite_highres(base_320: Image.Image, scale: int, font_path: Path) -> Image.Image:
    out_w, out_h = LOGICAL_W * scale, LOGICAL_H * scale
    # 1) Nearest-neighbor scale of 320x200 guest VGA framebuffer
    canvas = base_320.resize((out_w, out_h), Image.Resampling.NEAREST)
    # 2) Persistent high-res CJK overlay layer (transparent RGBA)
    overlay = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(overlay)

    glyph_px = 8 * scale  # 16px at 2x, 32px at 4x (matching 1 cell height)
    font = ImageFont.truetype(str(font_path), size=glyph_px - 2)
    font_sm = ImageFont.truetype(str(font_path), size=max(12, glyph_px - 4))

    # Window 2: Conversation sample (complex TC, punctuation, ASCII, digits, red keyword)
    wx, wy, ww, wh = WINDOWS["window_2_talk"]
    sx, sy = wx * scale, wy * scale
    lines_talk = [
        ("你看見一位目光深邃的部落薩滿。", (20, 16, 12, 255)),
        ("「歡迎來到伊奧頓山谷，聖者！」", (20, 16, 12, 255)),
        ("關鍵字：", (20, 16, 12, 255)),
        ("  名稱 (name) / 任務 (job)", (175, 24, 24, 255)),
        ("  火星運河與夢境機器 #01", (175, 24, 24, 255)),
        ("「請謹慎抉擇，危機正逼近。」", (20, 16, 12, 255)),
    ]
    cur_y = sy + 2 * scale
    for text, color in lines_talk:
        dr.text((sx + 2 * scale, cur_y), text, font=font, fill=color)
        cur_y += glyph_px + 2 * scale

    # Window 1: Status / Party panel
    wx, wy, ww, wh = WINDOWS["window_1_status"]
    sx, sy = wx * scale, wy * scale
    status_lines = [
        ("聖者  HP:120", (20, 16, 12, 255)),
        ("力量:24 敏捷:20", (20, 16, 12, 255)),
        ("智力:22 等級:3", (20, 16, 12, 255)),
        ("裝備:12/48 負重", (40, 40, 120, 255)),
    ]
    cur_y = sy + 2 * scale
    for text, color in status_lines:
        dr.text((sx + 2 * scale, cur_y), text, font=font_sm, fill=color)
        cur_y += glyph_px + scale

    # Window 3: Message scroll log
    wx, wy, ww, wh = WINDOWS["window_3_log"]
    sx, sy = wx * scale, wy * scale
    log_lines = [
        ("察看－黑曜石短劍", (20, 16, 12, 255)),
        ("裝備－火把（已點燃）", (20, 16, 12, 255)),
        ("> 等待輸入...", (20, 40, 130, 255)),
    ]
    cur_y = sy + 2 * scale
    for text, color in log_lines:
        dr.text((sx + 2 * scale, cur_y), text, font=font_sm, fill=color)
        cur_y += glyph_px + scale

    # 3) Tail composite overlay onto scaled framebuffer
    composited = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    return composited


def main() -> int:
    font_path = find_cjk_font()
    ev_p1 = ROOT / "evidence" / "p1"
    ev_p1.mkdir(parents=True, exist_ok=True)
    base = build_synthetic_vga_320x200()
    results = {"font_used": font_path.name, "outputs": []}
    for scale in (2, 4):
        comp = composite_highres(base, scale, font_path)
        out_path = ev_p1 / f"p1_synthetic_overlay_{scale}x_{comp.width}x{comp.height}.png"
        comp.save(out_path)
        results["outputs"].append({
            "scale": f"{scale}x",
            "width": comp.width,
            "height": comp.height,
            "glyph_px": 8 * scale,
            "path": out_path.relative_to(ROOT).as_posix(),
        })
    print(json.dumps(results, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
