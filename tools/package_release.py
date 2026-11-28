#!/usr/bin/env python3
"""Clean-room release packager for Worlds of Ultima Traditional Chinese (zh-TW).

Assembles a redistributable folder + ZIP archive under `dist/` (gitignored)
containing ONLY compliant first-party translation packs, scripts, GPLv2 runtime
source patch, and documentation — strictly excluding original GOG game assets,
private/ corpus files, screenshots, and unverified third-party binaries.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_NAMES = {
    "GAME.EXE",
    "SAVAGE.EXE",
    "MARTIAN.EXE",
    "TALK.LZC",
    "LOOK.LZC",
    "MDTEXT.LZC",
    "SCENETXT.LZC",
    "OBJLIST",
    "OBJBLK",
    "local.json",
}

FORBIDDEN_EXTS = {".lzc", ".ovl", ".u6", ".sav"}

REQUIRED_FILES = [
    "開始遊玩_創世紀外傳繁中版.bat",
    "README.md",
    "NOTICE.md",
    "config/local.example.json",
    "config/user_settings.example.json",
    "docs/RELEASE_CHECKLIST.md",
    "docs/authority/AUTHORITY_STYLE_GUIDE.md",
    "docs/licenses/OFL-1.1-jf-openhuninn.txt",
    "translations/manifest.json",
    "translations/glossary/authority_glossary.json",
    "translations/se/wou_zhtw.woupack",
    "translations/se/input_aliases.json",
    "translations/md/wou_zhtw.woupack",
    "translations/md/input_aliases.json",
    "tools/wou_launcher.py",
    "scripts/launch_wou_zhtw.bat",
    "scripts/play_wou_zhtw.ps1",
    "scripts/play_se_zhtw.bat",
    "scripts/play_md_zhtw.bat",
    "runtime/dosboxx/wou_zh.h",
    "runtime/dosboxx/wou_zh_core.h",
    "runtime/dosboxx/wou_zh_core.cpp",
    "runtime/dosboxx/wou_zh_dosbox.cpp",
    "runtime/dosboxx/apply_patch.py",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def audit_staging(stage_dir: Path) -> list[str]:
    violations: list[str] = []
    for p in stage_dir.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(stage_dir).as_posix()
        if p.name.upper() in FORBIDDEN_NAMES or p.name in FORBIDDEN_NAMES:
            violations.append(f"Forbidden file name: {rel}")
        if p.suffix.lower() in FORBIDDEN_EXTS:
            violations.append(f"Forbidden extension: {rel}")
        if rel.startswith(("private/", "local/", "evidence/", "upstream/")):
            violations.append(f"Forbidden private/local prefix: {rel}")
    return violations


def resolve_font_path(explicit_font: str) -> Path:
    candidates: list[Path] = []
    if explicit_font:
        candidates.append(Path(explicit_font))
    candidates.append(ROOT / "fonts" / "jf-openhuninn-2.1.ttf")
    local_cfg = ROOT / "config" / "local.json"
    if local_cfg.is_file():
        try:
            data = json.loads(local_cfg.read_text(encoding="utf-8"))
            fp = data.get("font_path")
            if fp:
                candidates.append(Path(fp))
        except Exception:
            pass
    for c in candidates:
        if c.is_file():
            return c
    raise FileNotFoundError(
        "Could not locate jf-openhuninn-2.1.ttf (checked --font, fonts/, and config/local.json)"
    )


def build_release(
    version: str,
    include_dosbox: bool,
    include_font: bool,
    explicit_font: str = "",
    platform: str = "",
) -> dict:
    plat_suffix = f"-{platform}" if platform else ""
    pkg_name = f"Worlds-of-Ultima-zhTW-{version}{plat_suffix}"
    dist_root = ROOT / "dist"
    stage_dir = dist_root / pkg_name
    zip_path = dist_root / f"{pkg_name}.zip"

    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True, exist_ok=True)

    missing = [rel for rel in REQUIRED_FILES if not (ROOT / rel).exists()]
    if missing:
        raise FileNotFoundError(f"Missing required release files: {missing}")

    copied: list[str] = []
    for rel in REQUIRED_FILES:
        src = ROOT / rel
        dst = stage_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied.append(rel)

    if include_dosbox:
        exe_src = ROOT / "build" / "dosbox-x-wou" / "bin" / "x64" / "Release" / "dosbox-x.exe"
        copying_src = ROOT / "build" / "dosbox-x-wou" / "COPYING"
        if not exe_src.exists():
            raise FileNotFoundError(f"Patched dosbox-x.exe not found at {exe_src}")
        dst_exe = stage_dir / "dosbox-x" / "dosbox-x.exe"
        dst_exe.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(exe_src, dst_exe)
        copied.append("dosbox-x/dosbox-x.exe")
        if copying_src.exists():
            shutil.copy2(copying_src, stage_dir / "dosbox-x" / "COPYING")
            copied.append("dosbox-x/COPYING")

    if include_font:
        font_src = resolve_font_path(explicit_font)
        ofl_src = ROOT / "docs" / "licenses" / "OFL-1.1-jf-openhuninn.txt"
        dst_font = stage_dir / "fonts" / "jf-openhuninn-2.1.ttf"
        dst_font.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(font_src, dst_font)
        copied.append("fonts/jf-openhuninn-2.1.ttf")
        shutil.copy2(ofl_src, stage_dir / "fonts" / "OFL-1.1-jf-openhuninn.txt")
        copied.append("fonts/OFL-1.1-jf-openhuninn.txt")

    violations = audit_staging(stage_dir)
    if violations:
        shutil.rmtree(stage_dir)
        raise RuntimeError(f"Release staging audit FAILED: {violations}")

    # Emit SHA256SUMS.txt
    sums_lines: list[str] = []
    for p in sorted(stage_dir.rglob("*")):
        if p.is_file():
            rel = p.relative_to(stage_dir).as_posix()
            sums_lines.append(f"{sha256_file(p)}  {rel}")
    (stage_dir / "SHA256SUMS.txt").write_text("\n".join(sums_lines) + "\n", encoding="utf-8")

    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(stage_dir.rglob("*")):
            if p.is_file():
                zf.write(p, arcname=f"{pkg_name}/{p.relative_to(stage_dir).as_posix()}")

    return {
        "status": "PASS",
        "version": version,
        "include_dosbox": include_dosbox,
        "include_font": include_font,
        "file_count": len(sums_lines) + 1,
        "stage_dir": stage_dir.as_posix(),
        "zip_path": zip_path.as_posix(),
        "zip_sha256": sha256_file(zip_path),
        "zip_bytes": zip_path.stat().st_size,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Package Worlds of Ultima zh-TW release archive")
    ap.add_argument("--version", default="v1.0.0-beta.1")
    ap.add_argument("--include-dosbox", action="store_true",
                    help="Bundle patched dosbox-x.exe + GPLv2 COPYING")
    ap.add_argument("--include-font", action="store_true",
                    help="Bundle SIL OFL 1.1 jf-openhuninn-2.1.ttf + license text")
    ap.add_argument("--font", default="",
                    help="Explicit path to jf-openhuninn-2.1.ttf when using --include-font")
    ap.add_argument("--out-of-the-box", action="store_true",
                    help="Shorthand for --include-dosbox --include-font (ready-to-play release ZIP)")
    ap.add_argument("--platform", default="",
                    help="Optional platform suffix for archive name (e.g. win64, macos); defaults to win64 with --out-of-the-box")
    args = ap.parse_args()

    inc_dosbox = args.include_dosbox or args.out_of_the_box
    inc_font = args.include_font or args.out_of_the_box
    platform = args.platform.strip() or ("win64" if inc_dosbox else "")
    res = build_release(args.version, inc_dosbox, inc_font, args.font, platform=platform)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
