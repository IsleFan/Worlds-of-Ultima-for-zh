# Project Status (`docs/STATUS.md`)

```yaml
phase: P1
status: PASS
commit: 6732a16b4499c4cef52f928f40f3d35d370c4235
upstream_revision_manifest: docs/THIRD_PARTY_REGISTER.md
SE: PASS (P0 baseline + live smoke + P1 text path & dialogue stats verified; launcher deferred to P4)
MD: PASS (P0 baseline + live smoke + P1 text path, VROOMM stub+0x10 proof & dialogue stats verified; launcher deferred to P4)
verified_commands:
  - "python tools/baseline_audit.py baseline (exit 0; SE 122 files, MD 146 files; all 4 GOG EXEs 100% SHA-1 match)"
  - "python tools/analyze_dialogue.py (exit 0; SE 68 scripts / 2558 segs, MD 99 scripts / 4133 segs; 0 check errors)"
  - "python tools/create_chars_and_probe.py --step se-p1 (exit 0; 195 live events, 80 DOS I/O, CON_DrawCharCb trace PASS)"
  - "python tools/create_chars_and_probe.py --step md-p1 (exit 0; 125 live events, 120 DOS I/O incl. 12 GAME.EXE VROOMM reads)"
  - "python tools/synthetic_overlay_smoke.py (exit 0; 2x 640x400 & 4x 1280x800 high-res CJK composition smoke)"
  - "python -m unittest discover -s tests -v (exit 0; 4/4 tests PASS)"
  - "python tools/baseline_audit.py audit-tracked (exit 0; 0 policy violations)"
artifacts:
  - "docs/phases/P0_REPORT.md"
  - "docs/phases/P1_REPORT.md"
  - "docs/hooks/SE_TEXT_PATH.md"
  - "docs/hooks/MD_TEXT_PATH.md"
  - "docs/hook_candidates.md"
  - "docs/decisions/ADR-001-runtime-route.md"
  - "docs/THIRD_PARTY_REGISTER.md"
  - "docs/ASSET_POLICY.md"
  - "NOTICE.md"
  - "config/game_profiles.json"
  - "runtime/common/text_event.py"
  - "tests/test_text_event.py"
  - "tools/baseline_audit.py"
  - "tools/analyze_dialogue.py"
  - "tools/wou_probe.py"
  - "tools/create_chars_and_probe.py"
  - "tools/synthetic_overlay_smoke.py"
blockers: []
risks:
  - "Legacy Borland TC++ 1.00/1.01 + MASM 3.0 absent (PARITY_BUILD_NOT_RUN); Route A does not depend on it, Route B2 remains blocked."
  - "Upstream DOSBox-X-AI debug_ai.cpp:1300-1306 CAPTURE_FLAG_DBLW bug causes vertical stripes on right half of 640x400 capture_frame PNGs; fix scheduled in our own P2 DOSBox-X patch branch (do not modify local <dosbox_x_ai_dir>)."
  - "P2 must verify LinesBeforeMore paging sync between CJK high-res lines and English wrap count, mouse cursor occlusion over TextWindows[1..3], and MD forced VROOMM eviction/reload stress test (R11)."
  - "SE script 54 (NPC 56 / Kunawo) contains original bad_let encoding anomaly; P3 extractor must preserve and report it explicitly."
next_phase: "P2 (awaiting human review and approval of ADR-001 Route A and P0/P1 deliverables)"
```
