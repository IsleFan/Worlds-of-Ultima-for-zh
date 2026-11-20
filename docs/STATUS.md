# Project Status (`docs/STATUS.md`)

```yaml
phase: P2
status: PASS
commit: 4c656db69c0ae31db7df6d3d31f9e5906b44ad09
upstream_revision_manifest: docs/THIRD_PARTY_REGISTER.md
SE: PASS (P2B live high-res Traditional Chinese PoC verified across C1-C6 @ 2x 640x400 & 4x 1280x800, 117 pack entries, R01/R02/R08/R09/R14 PASS; launcher deferred to P4)
MD: PASS (P2C live high-res Traditional Chinese PoC verified across C1-C6 @ 2x 640x400 & 4x 1280x800, 123 pack entries, VROOMM stub+0x10 tracking R11 & R01/R08/R09/R14 PASS; launcher deferred to P4)
verified_commands:
  - "python runtime/dosboxx/apply_patch.py && MSBuild build/dosbox-x-wou/vs/dosbox-x.vcxproj /p:Configuration=Release /p:Platform=x64 /p:PlatformToolset=v143 (exit 0)"
  - "build/test_wou_zh_core.exe (exit 0; 5/5 C++17 core unit tests PASS; SE=117, MD=123 pack entries)"
  - "python -m unittest discover -s tests -v (exit 0; 4/4 Python unit tests PASS)"
  - "python tools/p2_verify.py --game all --mode all (exit 0; SE & MD C1-C6 @ 2x/4x + en_fallback + raw_guest PASS)"
  - "python tools/p2_regression_test.py (exit 0; R01/R14 integrity, R02 corrupt pack fallback, R08 dimensions, R09 SE/MD cross-mode save reload PASS)"
  - "python tools/baseline_audit.py audit-tracked (exit 0; 0 policy violations)"
artifacts:
  - "docs/phases/P0_REPORT.md"
  - "docs/phases/P1_REPORT.md"
  - "docs/phases/P2_REPORT.md"
  - "docs/phases/P2_SHOWCASE_INDEX.md"
  - "docs/hooks/SE_TEXT_PATH.md"
  - "docs/hooks/MD_TEXT_PATH.md"
  - "docs/hook_candidates.md"
  - "docs/decisions/ADR-001-runtime-route.md"
  - "docs/THIRD_PARTY_REGISTER.md"
  - "docs/ASSET_POLICY.md"
  - "NOTICE.md"
  - "config/game_profiles.json"
  - "config/local.example.json"
  - "runtime/common/text_event.py"
  - "runtime/dosboxx/wou_zh.h"
  - "runtime/dosboxx/wou_zh_core.h"
  - "runtime/dosboxx/wou_zh_core.cpp"
  - "runtime/dosboxx/wou_zh_dosbox.cpp"
  - "runtime/dosboxx/apply_patch.py"
  - "translations/se/p2_poc.woupack"
  - "translations/md/p2_poc.woupack"
  - "tests/test_text_event.py"
  - "tests/test_wou_zh_core.cpp"
  - "tools/baseline_audit.py"
  - "tools/analyze_dialogue.py"
  - "tools/wou_probe.py"
  - "tools/create_chars_and_probe.py"
  - "tools/synthetic_overlay_smoke.py"
  - "tools/p2_verify.py"
  - "tools/p2_regression_test.py"
blockers: []
risks:
  - "Launchers (SAVAGE.EXE / MARTIAN.EXE), full corpus extraction, and non-text image/lever labels remain out of P2 scope and are scheduled for P3/P4."
  - "SE script 54 (NPC 56 / Kunawo) contains original bad_let encoding anomaly; P3 extractor must preserve and report it explicitly."
  - "Legacy Borland TC++ 1.00/1.01 + MASM 3.0 absent (PARITY_BUILD_NOT_RUN); Route A does not depend on it."
next_phase: "P3 (awaiting human visual review and approval of P2 SE/MD real high-res screenshots)"
```
