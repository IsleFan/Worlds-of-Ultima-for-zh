# Phase 1 Report (`docs/phases/P1_REPORT.md`)

> **階段**：P1 — 對話資料與 Runtime 文字路徑研究（SE 與 MD 雙作實機驗證與路線選型）
> **日期**：2026-11-21
> **結論**：**PASS**（兩作皆取得實機可重現的語意級文字路徑、對話資料統計與異常清單、高解析 2×/4× 繁中尾端合成煙霧驗證、MD VROOMM overlay 實機證據，並產出可執行之 [ADR-001](../decisions/ADR-001-runtime-route.md) 選擇 **Route A**；目前停於 P1 審查門檻，靜待人類批准後進入 P2）。

---

## 1. 兩作對話資料抽取與語料統計（本機私本，不進 Git）

以唯讀模式於合法本地遊戲工作副本執行上游 `dialogue_export.py --check`（僅用於本地研究，輸出 `private/se_dialogue.json`、`private/md_dialogue.json` 與 `private/dialogue_stats.json`，絕不提交至公開倉庫）：

| 指標 | The Savage Empire (SE) | Martian Dreams (MD) |
|---|---:|---:|
| Exporter `--check` 驗證 | **68 scripts ok, 0 with problems** | **99 scripts ok, 0 with problems** |
| 文字段落總數（`total_text_segments`） | 2,558 | 4,133 |
| 獨立文字段落數（`unique_text_segments`） | 2,490 | 3,932 |
| 總字元數（`total_chars`） | 236,392 | 360,908 |
| 單段最長字元數（`max_segment_len`） | 274 | 428 |
| 共享腳本與對應 | Scripts 62–72（11 個部族）各由 8 位 NPC 共享（`0x40..0x97`）；Scripts 73–76 由臨時生物共享 | 以各角色／物件腳本索引對應，99 支腳本 |
| 已知原版異常 Opcode | Script 54（NPC 56 / `0x38` Kunawo）含原版異常 `bad_let` 編碼（P3 須保留原樣記錄，不得靜默跳過） | 未見解析失敗 opcode；含多組條件分支與書籍連動 |
| 主要控制／動態 Token 統計 | `@keyword` (762)、`$P` (420)、`$N` (61)、`$Y` (33)、`\` (23)、`$Z` (21)、`#0` (17)、`#1` (8)、`*` (5)、`$9` (5)、`#2` (4)、`/` (3)、`$A` (2)、`#3` (2) | `@keyword` (1,183)、`$P` (209)、`$G` (168，性別稱謂)、`#0` (64)、`\` (56)、`#1` (28)、`$Y` (14)、`$T` (1)、`/` (1) |
| 主要腳本動作 Opcode 統計 | `wait` (968)、`show_converse` (265)、`set` (205)、`setmode` (28)、`giveobj` (21)、`clr` (18)、`event` (18)、`takeobj` (15) | `wait` (1,410)、`set` (200)、`show_converse` (196)、`giveobj` (52)、`takeobj` (48)、`clr` (45)、`event` (36) |

---

## 2. 兩作 Runtime 語意文字路徑實機驗證摘要

詳盡位址表、指令簽名、暫存器／堆疊／段佈局與視窗生命週期請見 [SE_TEXT_PATH.md](../hooks/SE_TEXT_PATH.md) 與 [MD_TEXT_PATH.md](../hooks/MD_TEXT_PATH.md)：

| 驗證面向 | SE (`SAVAGE/GAME.EXE`) | MD (`MARTIAN/GAME.EXE`) |
|---|---|---|
| 執行期版本 Guard | **PASS**（SHA-256 + `FAR_DATA=="critical!\n"` / `"Version 1.6\n"` + 17 處前 10B 簽名） | **PASS**（SHA-256 + `FAR_DATA=="critical!\n"` + 13 處常駐簽名 + 6 個 VROOMM stub 簽名） |
| 對話語意路徑 | **PASS**（常駐 `TalkDriver` `17B1:20C8`、`parse_statement` `17B1:1EEC`、`CON_printf` `0DF4:2DB9`、DGROUP 狀態） | **PASS**（常駐 `TalkDriver_STUB` `37AC:0034` + `stub+0x10` 動態段解析 `0000→4942` + 常駐 `CON_printf` `2A5C:33F8` + 常駐 DGROUP 狀態） |
| NPC 對話與動態 Token 實機樣本 | **PASS**（195 筆即時事件 / 80 筆 DOS I/O / `CON_DrawCharCb` Trace PASS；Intanya 4 條 `parse_statement` 實機對話含 `$P`、`$Z`、`@spirits`/`@heals`） | **PASS**（125 筆即時事件 / 120 筆 DOS I/O；Spector NPC 2 與 Nellie Bly NPC 3 兩輪對話；`$P="avatar"`、`$N="Spector"`、`$G="Sir"`） |
| 物件／察看與裝備欄實機樣本 | **PASS**（`GetObjectString(1060)` → `"Look-You see a skin."`；`F1` 裝備欄 `E:0/17s`/`I:0/34s`/`CMND`；`FAR_DATA` 動態訊息 `"You hear something to the Southwest!"`） | **PASS**（`GetObjectString(965)` → `"You see a porthole."`；`Use` → `"porthole can't be used."`；`F1` 裝備欄） |
| 視窗幾何與背景／捲動生命週期 | **PASS**（`TextWindows[0..3]` 於 `DS:B644`，`bg=72`；捕捉 `CON_ScrollUpCb`） | **PASS**（`TextWindows[0..3]` 於 `DS:EBD0`，`bg=220` 夢境切 `7`；捕捉 45 筆 `CON_ScrollUpCb`） |
| Borland VROOMM Overlay 實機證據 | 不適用（無 overlay，53 模組全常駐） | **PASS**（12 筆 `GAME.EXE` `FBOV` overlay DOS I/O 讀取；證明 `stub+0x10` 為載入 RAM 段且 TLINK 同 overlay 呼叫採近跳轉不經 stub） |

---

## 3. 獨立 `TextEvent` 模型、合成單元測試與高解析合成煙霧驗證

1. **獨立 `TextEvent` 與版本防護模組**（[runtime/common/text_event.py](../../runtime/common/text_event.py) + [tests/test_text_event.py](../../tests/test_text_event.py)）：
   - 實作 `TextEvent`、`VersionGuard`、SE/MD 控制 token 解析器（`$P`/`$N`/`$G`/`$Y`/`#0..#3`/`@keyword`/`*`/`\`）與 context-aware SHA-256 指紋產生器，以及 JSONL log-only 記錄器。
   - 執行 `python -m unittest discover -s tests -v`：**4/4 PASS**（含相同英文在不同視窗／語境不碰撞、未知 EXE hash 拒絕、token 解析與 JSONL 輸出）。
2. **高解析（2× 與 4×）尾端合成煙霧驗證**（[tools/synthetic_overlay_smoke.py](../../tools/synthetic_overlay_smoke.py)）：
   - 確認 DOSBox-X `src/gui/render.cpp:476` `RENDER_EndUpdate()` 會在將 320×200 VGA 縮放至 `640×400`（`normal2x`）或 `1280×800`（`normal4x`）後，交由 `GFX_EndUpdate()`（`src/gui/sdlmain.cpp:3305`）輸出，且本機 `dosbox-src/vs/config.h` 已啟用 `C_FREETYPE=1`、`C_OPENGL=1`、`C_DIRECT3D=1`，是唯一且乾淨的原生尾端合成接入點。
   - 以人工合成場景於精確 `TextWindows[1..3]` 幾何內繪製 16px（2×）與 32px（4×）繁體中文（輸出私本 `evidence/p1/p1_synthetic_overlay_2x_640x400.png` 與 `p1_synthetic_overlay_4x_1280x800.png`），目視確認 32×32 高解析繁中清晰無毛邊、標點與邊界對齊無溢框。
   - *明確註記*：本項僅證明「目標解析度與文字區域幾何可容納清晰繁中與尾端合成路徑可行」，絕不宣稱已完成實機高解析中文化；真正實機高解析渲染將於 P2 交付 `C1–C6` 截圖驗證。

---

## 4. 路線決策結論（[ADR-001](../decisions/ADR-001-runtime-route.md)）

- **主選路線**：**Route A（原版 EXE 不修改 ＋ DOSBox-X 原生 C++ Semantic Hook 與持久性 FreeType 高解析繁中覆蓋層）**。
- **備選回退**：**Route B1（最小可逆 guest shim）**，具明確觸發門檻（見 ADR-001 第 5 節）。
- **排除路線**：Route B2（缺合法 legacy 工具鏈 `PARITY_BUILD_NOT_RUN` 且反編譯上游無公開授權）與 Route C（ScummVM/Nuvie）。

---

## 5. P1 Gate 檢核表

- [x] SE 與 MD 兩作皆有可重現的語意文字路徑實機證據與完整符號／ABI 文件（[SE_TEXT_PATH.md](../hooks/SE_TEXT_PATH.md)、[MD_TEXT_PATH.md](../hooks/MD_TEXT_PATH.md)）。
- [x] 兩作對話資料抽取統計、控制碼清冊、共享腳本與異常 opcode（SE script 54 `bad_let`）均已建立（私本 `private/dialogue_stats.json`）。
- [x] 兩作視窗幾何、清除／捲動／分頁／游標生命週期與版本 Guard 設計完成。
- [x] MD 17 個 VROOMM overlays 實機載入位址（`stub+0x10`）、DOS I/O 與 TLINK 內部呼叫特性均已查證並訂出安全掛鉤策略。
- [x] 獨立 `TextEvent` 單元測試（4/4 PASS）與 2×/4× 高解析繁中合成煙霧驗證完成。
- [x] 選型矩陣與 [ADR-001](../decisions/ADR-001-runtime-route.md) 完成，無以主觀配分掩蓋硬門檻。
- [x] 全倉庫追蹤檔案稽核通過（`python tools/baseline_audit.py audit-tracked`），零原版檔或私本語料外洩。

---

## 6. 下一階段提案：P2 兩作高解析繁中 PoC 實作與驗收計畫（待人類批准）

為避免盲目展開全量翻譯，經人類確認 [ADR-001](../decisions/ADR-001-runtime-route.md) 後，P2 將依序交付：

1. **P2A 共用核心與 DOSBox-X 原生補丁層**：
   - 於自有獨立 GPL-2.0 補丁模組實作：SHA-256 版本防護、UTF-8 詞條載入器、FreeType 字型快取（採用具明確授權之開源繁中字型，例如 `SIL OFL 1.1` Noto Sans CJK TC 或 `Apache-2.0` 文泉驛正黑）、兩階段 Commit Gate（未命中／失敗完整保留原英文不留白）、`LinesBeforeMore` 分頁同步、以及 `RENDER_EndUpdate()` 2×/4× 持久性高解析合成層。
   - 一併修復 `debug_ai.cpp:1300` `CAPTURE_FLAG_DBLW` 截圖條紋問題（於自有分支，不改動本機既有 `<dosbox_x_ai_dir>`）。
2. **P2B 蠻荒帝國 SE 主遊戲三情境 PoC**：
   - 範圍：起始村落 2–3 位 NPC（含 Intanya 與部落角色，≥12 句完整對話含互動 keyword、分支與長句分頁）、≥10 個物件／裝備名稱、≥3 則 Look 敘述、≥10 條常用 UI／系統訊息。
3. **P2C 火星歷險 MD 主遊戲三情境 PoC**：
   - 範圍：共用同一核心，掛載 MD 轉接器（含 VROOMM `stub+0x10` 動態段追蹤與強制卸載／重載 `R11` 壓力測試、`$G` 專屬動態模板），驗證初期 NPC（Spector、Nellie Bly 等，≥12 句）、≥10 個物件／裝備、≥3 則 Look／艙門或物件互動訊息與 ≥10 條 UI 訊息。
4. **P2 實機驗收標準（每作至少 6 張實機截圖 `C1–C6`）**：
   - `C1` NPC 連續對話與 `@keyword`、`C2` 長段分頁無重疊、`C3` 物品與裝備／隊伍欄、`C4` Look／物件說明、`C5` 切換面板／捲動／滑鼠游標無殘影、`C6` 2× 與 4× 高解析細節對照及英文安全回退；並附原版 vs 繁中事件／碰撞／存讀檔回歸對照表。
   - **P2 完成後即暫停並呈現兩作真實截圖給人類審查，核准後才推進 P3 全文本系統。**
