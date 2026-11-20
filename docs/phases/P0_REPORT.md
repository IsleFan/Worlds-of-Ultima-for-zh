# Phase 0 Report (`docs/phases/P0_REPORT.md`)

> **階段**：P0 — 機具、版本、原版基線與授權
> **日期**：2026-11-21
> **結論**：**PASS**（兩作 GOG 原版 EXE 與核心資源皆 100% 通過雜湊驗證與實機短流程煙霧測試；MCP 37 項工具與 DOSBox-X 本機編譯工具鏈就緒；`legacy_tools_dir` 未配置故依計畫標為 `PARITY_BUILD_NOT_RUN`，不阻塞 Route A）。

---

## 1. 工作環境、Repository 與編譯工具鏈驗證

| 檢查項目 | 實測結果 | 狀態 |
|---|---|---|
| 作業系統與 Shell | Windows 11 x64 / PowerShell | PASS |
| 本機 Repository 與保護規則 | 已建立本專案 repo、`.gitignore`、`AGENTS.md`、`docs/ASSET_POLICY.md`、`docs/THIRD_PARTY_REGISTER.md`、`NOTICE.md`、`config/local.example.json`（私人路徑僅存於 gitignored `config/local.json`） | PASS |
| Python 環境 | 使用本機 `.venv` Python 3（可透過 `config/local.json` 指定）與 Pillow（高解析煙霧測試） | PASS |
| C++ 編譯工具鏈 | Visual Studio 18 Community（MSBuild `18.7.8`）；查驗 `dosbox-src/vs/config.h` 確認已啟用 `C_DEBUG=1`、`C_HEAVY_DEBUG=1`、`C_FREETYPE=1`、`C_OPENGL=1`、`C_DIRECT3D=1`（`dosbox-x.vcxproj` PlatformToolset `v142`） | PASS |
| Legacy DOS 工具鏈 | Borland Turbo C++ 1.00/1.01、MASM 3.0、TLINK 未安裝（`legacy_tools_dir: null`） | `PARITY_BUILD_NOT_RUN`（不阻塞 Route A） |

---

## 2. 上游研究庫固定版本（全數位於 gitignored `upstream/`）

所有上游專案皆已獨立 clone 至 `upstream/` 並精準 checkout 至計畫表 2.1 指定 commit（詳見 [THIRD_PARTY_REGISTER.md](../THIRD_PARTY_REGISTER.md)）：

| 代號 | 專案 | 實際 Commit | 日期 | 授權狀態 |
|---|---|---|---|---|
| `SE-DEC` | `u6se-decompiled` | `d53afb00591c086836a6abbeeb065d0c17ad276f` | 2026-11-13 | 無 LICENSE（`REFERENCE_ONLY`） |
| `MD-DEC` | `u6md-decompiled` | `a2d268301ecd165cf22c39eef87df64bb957ae67` | 2026-11-15 | 無 LICENSE（`REFERENCE_ONLY`） |
| `JA` | `ultima-ja` | `8e4381c484d460e5b877a7cf96a91e95fdce01da` | 2026-11-19 | 僅靜態 HTML 說明，無補丁原始碼（`REFERENCE_ONLY`） |
| `U6-CHT` | `u6-cht` | `95a5c6249cb1ceb530f8518d22d4beff06f1fce5` | 2026-11-03 | 分段授權（GPL-3.0+ / MIT / CC BY-SA 4.0 / CC BY 4.0 / Apache-2.0） |
| `PU6E` | `pu6e-reloaded` | `0bc3af2aac7abf96d2d6aa8d866153578bbbb7e1` | 2026-09-19 | `GPL-2.0-or-later` |
| `MCP` | 本機既有 `DOSBox-X-AI` | `c89933650892dfa9d9da575bb88e1bcbf154c72b`（dirty：`M docs/dosbox-ai-bridge.md`、`?? .mcp.json`；未修改未降版）；`dosbox-src` 子模組 `f27fb08fc0a1b831d8cad47a8bb134302ee7e762` | 本機既有 | `dosbox-src`：`GPL-2.0`；Python `ai/` 未定授權（`LOCAL_DEV_TOOL_ONLY`） |

---

## 3. 原版 GOG 遊戲基線（唯讀雜湊核對）

由使用者提供合法 GOG 安裝目錄，經 `python tools/baseline_audit.py baseline` 複製至隔離工作副本 `local/work-copy/{se,md}` 並產出私本清單 `private/baseline_se.json`（122 檔）與 `private/baseline_md.json`（146 檔）。原版 GOG 安裝目錄全程唯讀未改動。

### 3.1 關鍵執行檔雜湊對照（四支 EXE 100% 符合上游基線）

| 遊戲 | 檔案 | 大小 (bytes) | 實測 SHA-1（與上游作者對照） | 實測 SHA-256 | 結果 |
|---|---|---:|---|---|---|
| SE | `SAVAGE/GAME.EXE` | 270,016 | `8d6c103d12fbe93d4fc4f4f74ccecbe571bca1a9`（**MATCH**） | `19d1b76efdd14b70122d99b74243e37456602a34f8123644a37c2f0ef0ff2122` | **PASS** |
| SE | `SAVAGE/SAVAGE.EXE` | 76,400 | `809c9cff8201cd5c1443589e4cf62d2dae1da2e2`（**MATCH**） | `764e75a02eb904b5a954706e6fb02c61f29d7f248e8f6dfcc6cbce3be3d5a90e` | **PASS** |
| MD | `MARTIAN/GAME.EXE` | 341,712 | `6b6b91fd6291d6d4d7b91615e5b6333c3e2b68a8`（**MATCH**） | `c96758de1fb64ed223ca818762c82039d9420adca1a9d6a06a95ee9c515df8f3` | **PASS** |
| MD | `MARTIAN/MARTIAN.EXE` | 118,480 | `5e0e77776cdfe1222254ae4663c9f252a2271780`（**MATCH**） | `15e781a05d2db61cfc72e6ae5c8d84e16767efd6c0300b2bded69d444828c38c` | **PASS** |

### 3.2 關鍵文字與組態資源雜湊摘要

| 遊戲 | 檔案 | 大小 (bytes) | SHA-256 | 備註 |
|---|---|---:|---|---|
| SE | `SAVAGE/TALK.LZC` | 160,784 | `6813e8d81ee1c7dd73d85bd90d3b6e4ca6ac04a57294a8d639bd7a0d54066f3c` | 68 個對話腳本 |
| SE | `SAVAGE/LOOK.LZC` | 5,820 | `32bcad6563cae87e0759e2ad6604d451211825d9ec5566aa003a95b9615d4f86` | 物件／地塊名稱 |
| SE | `SAVAGE/SAVAGE.FNT` | 1,298 | `f1886cbb7663fdabcb19c11bd3c106bb8d776a47e1e60d2499226139f542f243` | 8×8 原版字型 |
| SE | `SAVAGE/CONFIG.SE` | 11 | `a8bc166088c56123a998b970396affb9c7d9906fecd17f8d107ca6c635b1aef4` | 內容 `v m a388\r\n`（VGA / Mouse / AdLib 388） |
| MD | `MARTIAN/TALK.LZC` | 409,705 | `fb7261d7c6c9a82acee26bf4d9ed0293b835c844eee6fb6da56520f8238e696e` | 99 個對話腳本 |
| MD | `MARTIAN/LOOK.LZC` | 7,789 | `a4fb5e673bad8ba37228202c3b3cbb09fc0404dc50f0409901e0feb5b6c0a224` | 物件／地塊名稱 |
| MD | `MARTIAN/MDTEXT.LZC` | 15,241 | `e311b1ea46fc2fc7120bf2eff8134baedfb85f5f639b90b530f3f8d62580ebbf` | 遊戲內書籍與文獻 |
| MD | `MARTIAN/SCENETXT.LZC` | 6,205 | `7f994dfd115773c7dee06b535d1e719868b736bc71738332212d485437c66d86` | Launcher 開場場景文字 |
| MD | `MARTIAN/CONFIG.MD` | 11 | `a8bc166088c56123a998b970396affb9c7d9906fecd17f8d107ca6c635b1aef4` | 內容 `v m a388\r\n`（VGA / Mouse / AdLib 388） |

**DOSBox vs DOSBox-X 設定差異記錄**：
- GOG 隨附之 `dosboxSAVAGE.conf` / `dosboxMARTIAN.conf` 針對舊版 DOSBox（`output=overlay`, `cycles=fixed 3000` / `auto`）。
- 本專案 P0/P1 實機測試使用 DOSBox-X（`machine=svga_s3`, `output=surface`, `cycles=fixed 6000`, `ai_debug_port=9876`, 以獨立 Win32 console `Start-Process` 啟動避免管線截斷），兩作於原版 `CONFIG.SE` / `CONFIG.MD`（`v m a388`）下均可直接以 VGA 320×200 Mode 13h 與滑鼠／AdLib 正常執行。

---

## 4. MCP 工具鏈能力探測與發現

查閱 `<dosbox_x_ai_dir>/AGENT_GUIDE.md` 並於實際執行的 `SAVAGE/GAME.EXE` 與 `MARTIAN/GAME.EXE` 驗證本機 MCP 橋接（37 項工具，TCP `127.0.0.1:9876`）：

| 能力 | 驗證結果 | 備註 |
|---|---|---|
| 啟動／連線 (`DOSBoxClient`) | **PASS** | 必須透過 `Start-Process` 啟動獨立實機 Win32 console（不可 pipe stdout/stderr，否則 `pause_execution()` 會崩潰） |
| `get_debug_status` / `pause_execution` / `continue_execution` | **PASS** | 與實機斷點搭配正常；送鍵盤前須確認非 stopped 狀態（`safe_tap`） |
| `read_memory` / `disassemble` | **PASS** | 成功驗證 SE 17 處簽名、MD 13 處常駐簽名 + 6 個 VROOMM stub header |
| `set_breakpoint` / `clear_all_bps` | **PASS** | 成功於 `parse_statement`、`CON_printf`、`GetObjectString`、`CON_ScrollUpCb`、`TalkDriver_STUB` 命中並讀取暫存器／堆疊 |
| `key_tap` / `key_down` / `key_up` | **PASS** | 成功驅動兩作創角流程、對話關鍵字輸入、`F1` 裝備欄、`L` 察看、方向移動與 `Ctrl+S` 存檔 |
| `configure_dos_io_log` / `list_dos_io_events` | **PASS** | 精確記錄 `OBJLIST`、`TALK.LZC` 與 MD `_OVRTEXT_` 讀取 `GAME.EXE` overlay 區段 |
| `capture_frame`（PNG 擷取） | **PARTIAL（發現已知 Bug）** | **重要發現**：`<dosbox_x_ai_dir>/dosbox-src/src/debug/debug_ai.cpp:1300-1306` 之 `UnpackFrameToRGBA8888()` 在 VGA 320×200 `CAPTURE_FLAG_DBLW`（倍寬 640×400）模式下寫入位址漏乘 `2`（`dstLine + x * 4` 而非 `dstLine + (dblw ? x * 2 : x) * 4`），導致擷取圖左半 320×400 清晰、右半出現垂直條紋。本階段依規不改動本機既有 MCP 專案，已記錄並規劃於 P2 自有 DOSBox-X 分支一併修復。 |
| `configure_execution_trace` / `list_execution_traces` | **PASS（視觸發點）** | 驗證支援有界前後指令追蹤；僅於該觸發函式於時限內實際執行時回傳 trace |

---

## 5. 兩作原版實機煙霧測試（Smoke Test）摘要

兩作皆在「不加中文」之原版 DOSBox-X 環境下完成可重現短流程並保存私本截圖與日誌於 `evidence/p0/`：

| 場景 | SE (`SAVAGE`) 實測狀態與私本證據 | MD (`MARTIAN`) 實測狀態與私本證據 |
|---|---|---|
| **開場與選單（Launcher）** | **PASS** — `SAVAGE.EXE` 正常播完開場並進入主選單（`se_launcher_intro.png`, `se_launcher_menu.png`） | **PASS** — `MARTIAN.EXE` 正常播完開場並進入 `MDMENU.LZC` 主選單（`md_launcher_intro.png`, `md_launcher_menu.png`） |
| **角色建立（產生合法存檔）** | **PASS** — 透過 `SAVAGE.EXE` 完成創角（`OBJLIST[0x1D72] == 1`），快照於 `local/work-copy/se/SAVEGAME_INIT/`（`se_char_create_01..04.png`） | **PASS** — 透過 `MARTIAN.EXE` 完成 Freud 問答創角（`OBJLIST[0x1D28] == 1`, 名稱 `avatar`），快照於 `local/work-copy/md/SAVEGAME_INIT/`（`md_char_create_01..04.png`） |
| **進主遊戲與 NPC 對話** | **PASS** — `GAME.EXE` 載入並自動開啟 Intanya 對話、通過原版手冊問答進入 Eodon 村落主畫面（`se_p1_01..03b.png`, `se_p0_04_main_map.png`） | **PASS** — `GAME.EXE` 載入火星船艙初始場景並完成 Spector (NPC 2) 與 Nellie Bly (NPC 3) 兩輪對話（`md_p0_01_start.png`, `md_p1_04..06.png`） |
| **裝備／狀態欄 (`F1`)** | **PASS** — 正常顯示隊伍／裝備欄（`se_p0_05_inventory.png`） | **PASS** — 正常顯示 `avatar`、`E:`、`I:`、負重與 `CMND`（`md_p0_02_inventory.png`） |
| **物件察看 (`Look`) 與互動** | **PASS** — 觸發 `GetObjectString` 與右下角 `TextWindows[3]` 察看敘述（`se_p0_06_look.png`） | **PASS** — `Look` 觸發 `GetObjectString(965)` → `"You see a porthole."`；`Use` 觸發 `"porthole can't be used."`（`md_p0_03_look.png`） |
| **移動／碰撞與存檔 (`Ctrl+S`)** | **PASS** — 方向移動、碰撞與 `Ctrl+S` 存檔流程完成（`se_p0_07_move.png`, `se_p0_08_save.png`） | **PASS** — 方向移動與 `Ctrl+S` → `y` 存檔完成（`md_p0_07_save.png`） |

---

## 6. P0 Gate 檢查總結

- [x] 兩作合法 GOG 原版檔案完整、雜湊 100% 核對無誤且原始目錄唯讀未改。
- [x] `git` 忽略規則與 `tools/baseline_audit.py audit-tracked` 稽核就緒，原版檔與未授權上游完全隔離。
- [x] 上游 5 個研究庫 checkout 至計畫固定 commit，授權狀態逐一登記於 [THIRD_PARTY_REGISTER.md](../THIRD_PARTY_REGISTER.md)。
- [x] 兩作原版 DOS 實機皆完成開場、創角、主遊戲、對話、裝備、察看、互動、移動與存檔煙霧測試。
- [x] 靜態研究候選清單 [hook_candidates.md](../hook_candidates.md) 完成。
- [x] Legacy toolchain 缺失已據實標為 `PARITY_BUILD_NOT_RUN`，依計畫允許 Route A 進入 P1。
