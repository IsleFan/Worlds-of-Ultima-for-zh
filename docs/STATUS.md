# Project Status (`docs/STATUS.md`)

```yaml
phase: P3
status: PASS
commit: 69b35bb864b9adb4661396a9a331687ab3563c65
upstream_revision_manifest: docs/THIRD_PARTY_REGISTER.md
SE: PASS (P2 live PoC verified + P3 authority glossary 81 SE/27 common terms + clean-room full corpus inventory 3,993 displayable / 3,514 unique + lint/build/report PASS)
MD: PASS (P2 live PoC verified + P3 authority glossary 80 MD/27 common terms + clean-room full corpus inventory 5,884 displayable / 5,279 unique incl. 31 MDTEXT books & 6 SCENETXT cutscenes + lint/build/report PASS)
verified_commands:
  - "python -m tools.wou extract --game all (exit 0; SE 5,200 entries / 68 scripts / 2 anomalies; MD 7,820 entries / 99+1 scripts / 3 anomalies)"
  - "python -m tools.wou lint --game all (exit 0; 188 glossary + 484 entries checked vs jf-openhuninn-2.1.ttf cmap; 0 errors, 3 info warnings)"
  - "python -m tools.wou build --game all (exit 0; generated translations/manifest.json + se/input_aliases.json 171 + md/input_aliases.json 185)"
  - "python -m tools.wou report --game all (exit 0; private/corpus/p3_coverage_report.json)"
  - "python -m unittest discover -s tests -v (exit 0; 11/11 Python unit tests PASS)"
  - "build/test_wou_zh_core.exe (exit 0; 5/5 C++17 core unit tests PASS)"
  - "python tools/baseline_audit.py audit-tracked (exit 0; 0 policy violations)"
artifacts:
  - "docs/authority/AUTHORITY_STYLE_GUIDE.md"
  - "translations/glossary/authority_glossary.json"
  - "translations/manifest.json"
  - "translations/se/input_aliases.json"
  - "translations/md/input_aliases.json"
  - "docs/phases/P3_REPORT.md"
  - "tools/wou/__init__.py"
  - "tools/wou/__main__.py"
  - "tools/wou/lzc.py"
  - "tools/wou/extract.py"
  - "tools/wou/lint.py"
  - "tools/wou/build.py"
  - "tools/wou/report.py"
  - "tests/test_wou_cli.py"
  - "docs/phases/P2_REPORT.md"
  - "docs/phases/P2_SHOWCASE_INDEX.md"
blockers: []
risks:
  - "P4 bulk translation scale is large (SE 3,514 unique / MD 5,279 unique displayable texts); must be executed in reviewed batches guarded by `tools.wou lint` and authority_glossary.json."
  - "Launchers (SAVAGE.EXE / MARTIAN.EXE), MD books (MDTEXT.LZC), cutscenes (SCENETXT.LZC), and approved interactive input UX (clickable red keywords + quick bar + Chinese IME alias bridge) are scheduled for P4."
  - "Image-embedded texts (4 SE LZC / 4 MD LZC incl. MD bottom brass levers) remain explicitly flagged BLOCKED for P4/P5 scope review."
  - "Original script bytecode anomalies (SE script 54 Kunawo bad_let, SE script 7 Triolo 0x9B, MD TALK.LZC[0] batch artifact, MD script 18 Blood 0xDF) are explicitly recorded and preserved."
next_phase: "P4 (awaiting human review and sign-off on Authority File & Glossary before launching P4 input UX upgrade and batched full translation)"
```
