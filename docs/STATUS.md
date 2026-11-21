# Project Status (`docs/STATUS.md`)

```yaml
phase: P4
status: PASS
commit: f33aad7
upstream_revision_manifest: docs/THIRD_PARTY_REGISTER.md
SE: PASS (100.0% displayable coverage: 3,676/3,676 across all 68 NPCs, LOOK.LZC 461/461, GAME.EXE UI 313/313, SAVAGE.EXE launcher 59/59; 3,629 unified pack entries; 171 IME aliases; 0 lint errors; live verified)
MD: PASS (100.0% displayable coverage: 5,491/5,491 across all 99 NPCs, LOOK.LZC 587/587, GAME.EXE UI 524/524, MDTEXT.LZC 31/31 books, SCENETXT.LZC 6/6 cutscenes, MARTIAN.EXE launcher 4/4; 5,823 unified pack entries; 185 IME aliases; 0 lint errors; live verified)
verified_commands:
  - "python -m tools.wou lint --game all (exit 0; 19,465 entries + 188 glossary checked vs jf-openhuninn-2.1.ttf cmap; 0 errors, 5 info warnings)"
  - "python -m tools.wou build --game all (exit 0; SE 3,629 + MD 5,823 unified pack entries + input_aliases.json + manifest.json)"
  - "python -m tools.wou extract --game all && python -m tools.wou report --game all (exit 0; SE 100.0%, MD 100.0%)"
  - "python -m unittest discover -s tests -v (exit 0; 11/11 Python unit tests PASS)"
  - "build/test_wou_zh_core.exe (exit 0; 6/6 C++17 unit tests PASS incl. all 4 GOG EXEs & ui_h)"
  - "tools/p2_verify.py --game all --mode zh2x && tools/p2_regression_test.py (PASS)"
  - "python tools/baseline_audit.py audit-tracked (exit 0; 0 policy violations)"
artifacts:
  - "docs/phases/P4_REPORT.md"
  - "docs/authority/AUTHORITY_STYLE_GUIDE.md"
  - "translations/glossary/authority_glossary.json"
  - "translations/manifest.json"
  - "translations/se/wou_zhtw.woupack"
  - "translations/se/input_aliases.json"
  - "translations/md/wou_zhtw.woupack"
  - "translations/md/input_aliases.json"
  - "runtime/dosboxx/wou_zh_core.h"
  - "runtime/dosboxx/wou_zh_core.cpp"
  - "runtime/dosboxx/wou_zh_dosbox.cpp"
  - "runtime/dosboxx/apply_patch.py"
blockers: []
risks:
  - "Image-embedded texts (4 SE LZC / 4 MD LZC incl. MD bottom brass levers) remain explicitly flagged BLOCKED for P5 visual scope decision."
  - "Original script bytecode anomalies (SE script 54 Kunawo bad_let, SE script 7 Triolo 0x9B, MD TALK.LZC[0] batch artifact, MD script 18 Blood 0xDF) are explicitly recorded and preserved."
  - "Human playthrough polish in P5 will catch any context-sensitive phrasing refinements in long dialogue branches, MD books, and launcher cutscenes."
next_phase: "P5 (awaiting human P4 Gate review -> playthrough polish, optional brass-lever/menu label overlays, and release packaging)"
```
