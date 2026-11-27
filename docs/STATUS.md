# Project Status (`docs/STATUS.md`)

```yaml
phase: P5
status: PASS
version: v1.0.0-beta.1
commit: 8c22f74 (clean working tree; launcher GUI, per-game settings, cheat toggles, 1990/1991 Taiwan manual titles, MD title menu overlay, and Window 1 deferred-flush cursor bleed fix)
upstream_revision_manifest: docs/THIRD_PARTY_REGISTER.md
SE: PASS (100.0% displayable coverage + 1990 Taiwan manual T1 terms《洪荒帝國》+ U7/cheat toggles + dedicated Settings UI)
MD: PASS (100.0% displayable coverage + 1991 Taiwan manual T1 title《火星之旅》+ high-res Chinese title menu overlay + U7/cheat toggles + 6 golden intro cards + dedicated Settings UI)
verified_commands:
  - "MSBuild build/dosbox-x-wou/vs/dosbox-x.vcxproj Release x64 v145 (exit 0)"
  - "python tools/wou_launcher.py --headless-smoke (exit 0)"
  - "python -m tools.wou build --game all (exit 0)"
  - "python -m tools.wou lint --game all (exit 0; 28,205 entries + 193 glossary; 0 errors)"
  - "python -m unittest discover -s tests -v (exit 0; 14/14 PASS)"
  - "build/test_wou_zh_core.exe (exit 0; 6/6 PASS)"
  - "python tools/baseline_audit.py audit-tracked (exit 0)"
artifacts:
  - "docs/HANDOFF.md"
  - "docs/phases/P5_REPORT.md"
  - "docs/RELEASE_CHECKLIST.md"
  - "README.md"
  - "NOTICE.md"
  - "tools/wou_launcher.py"
  - "scripts/launch_wou_zhtw.bat"
  - "scripts/play_wou_zhtw.ps1"
  - "scripts/play_se_zhtw.bat"
  - "scripts/play_md_zhtw.bat"
  - "tools/package_release.py"
  - "runtime/dosboxx/wou_zh_dosbox.cpp"
blockers: []
risks:
  - "Full continuous start-to-endgame human playthrough is in progress (SE early gameplay verified; MD intro/character creation/capsule testing active)."
  - "Linux / Steam Deck compatibility is NOT_RUN (Windows 10/11 x64 primary target verified)."
next_phase: "PLAYTEST_AND_POLISH (continue SE《洪荒帝國》& MD《火星之旅》playthrough via scripts/launch_wou_zhtw.bat; see docs/HANDOFF.md)"
```
