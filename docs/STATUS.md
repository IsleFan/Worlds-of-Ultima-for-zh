# Project Status (`docs/STATUS.md`)

```yaml
phase: P5
status: PASS
version: v1.0.0-beta.1
commit: dac13ce
upstream_revision_manifest: docs/THIRD_PARTY_REGISTER.md
SE: PASS (100.0% displayable coverage + U7 mouse controls & auto-walk + male NPC name audit + Window 3 input prompts/cursor/echo + aligned party list)
MD: PASS (100.0% displayable coverage + U7 mouse controls + 6 Victorian golden intro intertitle cards + Freud subtitle wrap/$P fix + HUD cursor restore + aligned party list)
verified_commands:
  - "runtime/dosboxx/apply_patch.py + MSBuild Release x64 v145 (exit 0)"
  - "tools/p2_verify.py --game all --mode zh2x (exit 0; SE & MD PASS incl. live HUD label verification)"
  - "tools/p2_regression_test.py (exit 0; R01/R02/R08/R09/R11/R14 ALL PASS)"
  - "tools/package_release.py --version v1.0.0-beta.1 (exit 0; 20 files, 558,426 bytes, 0 audit violations)"
  - "python -m tools.wou lint --game all (exit 0; 28,205 entries + 188 glossary; 0 errors)"
  - "python -m unittest discover -s tests -v (exit 0; 11/11 PASS)"
  - "build/test_wou_zh_core.exe (exit 0; 6/6 PASS)"
  - "python tools/baseline_audit.py audit-tracked (exit 0)"
artifacts:
  - "docs/HANDOFF.md"
  - "docs/phases/P5_REPORT.md"
  - "docs/RELEASE_CHECKLIST.md"
  - "README.md"
  - "NOTICE.md"
  - "scripts/play_wou_zhtw.ps1"
  - "scripts/play_se_zhtw.bat"
  - "scripts/play_md_zhtw.bat"
  - "tools/package_release.py"
  - "runtime/dosboxx/wou_zh_dosbox.cpp"
blockers: []
risks:
  - "Full continuous start-to-endgame human playthrough is in progress (SE early gameplay verified; MD intro/character creation/capsule testing active)."
  - "Latest MD intro intertitle zero-delay fix (dac13ce) and SE/MD aligned party list await visual re-check on next machine."
  - "Linux / Steam Deck compatibility is NOT_RUN (Windows 10/11 x64 primary target verified)."
next_phase: "PLAYTEST_AND_POLISH (continue MD/SE playthrough on new machine; see docs/HANDOFF.md)"
```
