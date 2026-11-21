# Project Status (`docs/STATUS.md`)

```yaml
phase: P5
status: PASS
version: v1.0.0-beta.1
commit: 0ab5464
upstream_revision_manifest: docs/THIRD_PARTY_REGISTER.md
SE: PASS (100.0% displayable coverage 3,676/3,676 + optional high-res bottom stone-icon HUD labels & tooltips + one-click launcher + clean release package)
MD: PASS (100.0% displayable coverage 5,491/5,491 incl. 31 books & 6 cutscenes + optional high-res vertical brass-lever HUD labels & tooltips + one-click launcher + clean release package)
verified_commands:
  - "runtime/dosboxx/apply_patch.py + MSBuild Release x64 v145 (exit 0)"
  - "tools/p2_verify.py --game all --mode zh2x (exit 0; SE & MD PASS incl. live HUD label verification)"
  - "tools/p2_regression_test.py (exit 0; R01/R02/R08/R09/R11/R14 ALL PASS)"
  - "tools/package_release.py --version v1.0.0-beta.1 (exit 0; 20 files, 558,426 bytes, 0 audit violations)"
  - "python -m tools.wou lint --game all (exit 0; 28,083 entries + 188 glossary; 0 errors)"
  - "python -m unittest discover -s tests -v (exit 0; 11/11 PASS)"
  - "build/test_wou_zh_core.exe (exit 0; 6/6 PASS)"
  - "python tools/baseline_audit.py audit-tracked (exit 0)"
artifacts:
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
  - "Full continuous start-to-endgame human playthrough has not yet been completed; release is honestly tagged v1.0.0-beta.1 until human playthrough sign-off."
  - "Linux / Steam Deck compatibility is NOT_RUN (Windows 10/11 x64 primary target verified)."
next_phase: "RELEASE_REVIEW (awaiting human final review, optional full playthrough polish, and manual git push / release publish decision)"
```
