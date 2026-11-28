# Project Status (`docs/STATUS.md`)

```yaml
phase: P5
status: PASS
version: v1.0.0-beta.1
commit: release-prep-v1.0.0-beta.1 (out-of-the-box ZIP packager, full keyboard + XInput gamepad, item stats inspector, authentic quick heal, automap, journal, party status/trade modals, per-game launcher toggles)
upstream_revision_manifest: docs/THIRD_PARTY_REGISTER.md
SE: PASS (100.0% displayable coverage + 1990 Taiwan manual T1 terms《洪荒帝國》+ U7/keyboard/XInput gamepad + stats inspector + quick heal + automap + journal + per-game Settings UI)
MD: PASS (100.0% displayable coverage + 1991 Taiwan manual T1 title《火星之旅》+ high-res Chinese title menu overlay + 6 golden intro cards + U7/keyboard/XInput gamepad + stats/warmth inspector + quick heal + automap + journal + per-game Settings UI)
verified_commands:
  - "MSBuild build/dosbox-x-wou/vs/dosbox-x.vcxproj Release x64 v145 (exit 0)"
  - "build/test_wou_zh_core.exe (exit 0; 8/8 PASS)"
  - "python -m unittest tests.test_wou_launcher tests.test_text_event -v (exit 0)"
  - "python tools/wou_launcher.py --headless-smoke (exit 0)"
  - "python -m tools.wou lint --game md (exit 0; 17,250 entries; 0 errors)"
  - "python tools/baseline_audit.py audit-tracked (exit 0)"
  - "python tools/package_release.py --version v1.0.0-beta.1 --out-of-the-box (exit 0)"
artifacts:
  - "docs/RELEASE_NOTES_v1.0.0-beta.1.md"
  - "docs/RELEASE_CHECKLIST.md"
  - "docs/HANDOFF.md"
  - "docs/phases/P5_REPORT.md"
  - "docs/licenses/OFL-1.1-jf-openhuninn.txt"
  - "README.md"
  - "NOTICE.md"
  - "tools/wou_launcher.py"
  - "tools/package_release.py"
  - "scripts/launch_wou_zhtw.bat"
  - "scripts/play_wou_zhtw.ps1"
  - "scripts/play_se_zhtw.bat"
  - "scripts/play_md_zhtw.bat"
  - "runtime/dosboxx/wou_zh_dosbox.cpp"
blockers: []
risks:
  - "Full continuous start-to-endgame human playthrough QA is ongoing (hence v1.0.0-beta.1 label)."
  - "Linux / Steam Deck compatibility is NOT_RUN (Windows 10/11 x64 primary target verified)."
next_phase: "PUBLIC_BETA_RELEASE (publish v1.0.0-beta.1 out-of-the-box ZIP & collect playthrough polish feedback for v1.0.0)"
```
