# ADR-001: Worlds of Ultima (SE / MD) 繁體中文高解析執行期技術路線選型

- **狀態**：Proposed（P1 結論，待人類審核後始可進入 P2）
- **日期**：2026-11-21
- **適用範圍**：*Worlds of Ultima: The Savage Empire* (SE) 與 *Worlds of Ultima: Martian Dreams* (MD)
- **依據文件**：[WORLDS_OF_ULTIMA_ZHTW_MASTER_PLAN.md](../../WORLDS_OF_ULTIMA_ZHTW_MASTER_PLAN.md) 第 7–8 節、[P0_REPORT.md](../phases/P0_REPORT.md)、[SE_TEXT_PATH.md](../hooks/SE_TEXT_PATH.md)、[MD_TEXT_PATH.md](../hooks/MD_TEXT_PATH.md)

---

## 1. 決策摘要

**選擇主路線：Route A（原版 EXE 磁碟零修改 ＋ DOSBox-X 原生 C++ Semantic Hook 與持久性 FreeType 高解析繁中合成層）**，兩作（SE 與 MD）共用同一套獨立撰寫的 `runtime/common`（TextEvent、Translation Pack Resolver、Token/Template 引擎、高解析 FreeType Layout & Persistent Overlay Compositor），僅在 `adapters/se` 與 `adapters/md` 隔離各自的位址表與 VROOMM 追蹤邏輯。

**明確退路**：保留 **Route B1（最小可逆 guest shim）** 作為唯一工程備案；**排除 Route B2**（目前缺合法 legacy toolchain，`PARITY_BUILD_NOT_RUN`，且反編譯上游無授權不可用於公開發行）與 **Route C**（ScummVM/Nuvie 重寫引擎成本與相容風險過高）。**Route J**（`ultima-ja`）經核實為純靜態 HTML 說明、無 SE/MD 原始碼且無授權，列為 `REFERENCE_ONLY`，不納入執行期依賴。

---

## 2. 路線選型矩陣（依據 P0 / P1 實測證據，無主觀配分）

依計畫第 8 節規定，所有欄位僅以 `PASS` / `FAIL` / `BLOCKED` / `NOT_RUN` 及對應實證記錄，授權、原版行為一致、未知版本安全與英文可回退為**硬門檻**：

| 評估項 | Route A（主選：不改 EXE + DOSBox-X 原生 Hook） | Route B1（備選：最小可逆 guest shim + Host Overlay） | Route B2（反編譯原始碼重編） | Route C（ScummVM / Nuvie） |
|---|---|---|---|---|
| **原版邏輯保留方式** | **PASS**：原版 GOG EXE 磁碟 0 byte 變更，100% 跑原始 16-bit x86 邏輯與碰撞／存檔 | **PASS（條件式）**：需在記憶體或可逆補丁注入最小 trampoline，原遊戲邏輯保留 | **BLOCKED**：必須重新編譯完整 EXE | **FAIL / NOT_RUN**：引擎重寫，缺乏兩作完整行為相容證據 |
| **工具鏈前置條件** | **PASS**：VS 18 Community（MSBuild 18.7.8）已驗證；`DOSBox-X` 編譯組態已內建 `C_FREETYPE=1`、`C_OPENGL=1`、`C_DIRECT3D=1` | **PASS**：僅需組譯小型 16-bit stub + DOSBox-X host bridge | **BLOCKED (`PARITY_BUILD_NOT_RUN`)**：本機無 Borland Turbo C++ 1.00/1.01 與 MASM 3.0，無法建立 parity 基線 | **NOT_RUN**：未建置 ScummVM 測試分支 |
| **獨立全文／Context 捕獲（SE & MD）** | **PASS**：兩作實機皆已驗證 `parse_statement` / `TalkDriver` / `CON_printf` / `GetObjectString` + 常駐 DGROUP (`IsInConversation`, `TalkNpcs`, `Talk_PC`, `VarStr`, `CurClip`) | **PASS（理論可行，未實作）**：可與 A 使用相同語意點 | **BLOCKED**：受工具鏈與授權阻塞 | **NOT_RUN** |
| **原文繪製抑制與 Invalidation** | **PASS（設計就緒，P2 實測）**：於 `CON_DrawCharCb` / `CON_ScrollUpCb` / `CON_setClip` 控制；僅在譯文與排版驗證完成後才抑制對應視窗之原英文繪製，失敗則原英文完整繪出 | **PASS（設計就緒）**：由 guest shim 直接回報 draw/clear 事件 | **BLOCKED** | **NOT_RUN** |
| **高解析（2×/4×）合成可行性** | **PASS**：`RENDER_EndUpdate()`（`src/gui/render.cpp:476`）在縮放後、送交 `GFX_EndUpdate()` 前提供單一 640×400 / 1280×800 RGBA 尾端合成點；P1 已完成 2×/4× 高解析繁中合成煙霧驗證 | **PASS**：共用與 A 相同之 DOSBox-X host compositor | **BLOCKED** | **NOT_RUN** |
| **MD VROOMM 17 Overlays 安全** | **PASS**：實機證明 `console.c`、`object.c`、`status.c` 與所有 DGROUP 狀態皆常駐；`stub_talkdr+0x10`（word 8）即時記錄載入之 RAM 段（`0000→4942`），可動態追蹤不綁死實體段 | **PASS（風險較高）**：需在 guest 端小心避開 VROOMM stub 與 64 KiB DGROUP 限制 | **BLOCKED**：17 overlays linker script 與重編風險極高 | **N/A**（無 DOS overlay，但需處理 MD 全遊戲邏輯） |
| **未知版本安全與英文回退** | **PASS**：啟動前核對 EXE SHA-256 + 執行期檢查 `FAR_DATA=="critical!\n"` 與函式前 10 bytes 簽名；任一不符即關閉所有 hook，100% 退回原版英文 | **PASS**：patcher 拒絕不符 SHA-256 之檔案，host 未回應時跳過 shim | **FAIL**：直接替換 EXE 風險高 | **NOT_RUN** |
| **授權可公開性（硬門檻）** | **PASS**：自有 DOSBox-X C++ patch 依 GPL-2.0 公開對應原始碼；自有翻譯／工具採明確開源授權；完全不複製 `u6se/u6md-decompiled`、`ultima-ja` 或原版遊戲檔 | **PASS（需法律審核）**：僅發布自有 binary diff / loader 與 GPL-2.0 engine patch | **BLOCKED（硬阻斷）**：`u6se-decompiled` 與 `u6md-decompiled` 皆無 LICENSE 檔且含原版衍生反編譯碼，不可公開發行重建 EXE | **PASS（GPL，但未選）** |

---

## 3. 為什麼選擇 Route A

1. **兩作核心架構高度一致且皆以常駐 `console.c` 為匯流點**：
   - SE 與 MD 使用完全相同的 4 個 `TextWindows[4]` 視窗座標與 `CON_printf` → `CON_putch` → `CON_putch0` → `CON_DrawCharCb` / `CON_ScrollUpCb` 管線。
   - 即便 MD 擁有 17 個 VROOMM overlays，所有文字輸出函式、物件字串函式與對話狀態變數（`IsInConversation`、`TalkNpcs`、`Talk_PC`、`LinesBeforeMore`、`VarStr`）**全數常駐記憶體**，徹底消除「hook 寫入被 overlay 覆寫或遺失」的根本風險。
2. **原生 DOSBox-X C++ Hook 效能與可控性遠勝外部 RPC**：
   - 依計畫規定，MCP 僅用於研發、反組譯與自動化驗收，不作為正式執行期 RPC。
   - 在 DOSBox-X CPU 指令／函數入口分派器中以「已驗證之 16-bit `(CS, IP)` 白名單」掛載原生 C++ callback，命中成本極低、零 IPC 延遲、無遞迴、且可直接存取 guest 記憶體與 `RENDER_EndUpdate()` 縮放後畫面緩衝區。
3. **不依賴絕版 DOS 編譯器，授權邊界完全乾淨**：
   - 整個建置只需現代工具鏈（Windows Visual Studio 2022/18 + Python 3），與無授權的反編譯 C 原始碼維持嚴格的 clean-room 界線（僅參考已自行於原版實機驗證過的位址與資料結構）。
4. **發現並可於自有分支修復既有 MCP 截圖 bug**：
   - P0 期間發現本機 MCP 子模組 `<dosbox_x_ai_dir>/dosbox-src/src/debug/debug_ai.cpp:1300-1306` 在 `CAPTURE_FLAG_DBLW`（VGA 320×200 倍寬至 640×400）下計算寫入位址漏乘 2，導致右側出現條紋。P2 建立自有乾淨 DOSBox-X 補丁分支時，可一併修正該截圖函式以確保驗收截圖（C1–C6）與合成畫面檢核正確。

---

## 4. 關鍵技術難點與 Route A 處理方案

| 難點 | P2 實作方案 |
|---|---|
| **1. 原英文抑制與安全回退（禁止先抹白再失敗）** | **兩階段 Commit Gate**：在語意點（`parse_statement` / `CON_printf` / `GetObjectString`）先完成譯文查找、動態 token 代換、UTF-8 檢查、FreeType glyph 檢查與高解析折行排版。**唯有全部通過**，才標記該次輸出之 `suppress_english_draw = true`，使 `CON_DrawCharCb` 直接跳過原 8×8 glyph 像素繪製（仍保留 guest 游標與狀態邏輯），並在 host 高解析層繪製繁中。任一檢查失敗則 `suppress_english_draw = false`，原版英文照常繪出，絕不留白或疊字。 |
| **2. 中英行數差異與 `LinesBeforeMore` 分頁同步** | 原版 `CON_putch0` 依英文折行遞減 `LinesBeforeMore`（SE `DS:B6B6` / MD `DS:EC42`），歸零且 `attr & 0x10` 時呼叫 `CON_getch()` / `CON_WaitKeyOrClick()`。在繁中覆蓋模式下，host 層維持自己的高解析頁內行計數器：未滿高解析頁時將 guest `LinesBeforeMore` 維持於安全正值（防止英文過早觸發 `--More--`），當高解析頁滿或遇到腳本顯式 `*` / `OP_WAIT` 時才觸發原生按鍵等待，確保長段對話不超框、不漏句、不改動腳本控制流。 |
| **3. 高解析尾端合成與背景／滑鼠游標處理** | 在 `src/gui/render.cpp` `RENDER_EndUpdate()` 縮放完成後、`GFX_EndUpdate()` 呈現前，將持久性高解析文字層（支援 2× `640×400` 與 4× `1280×800` 及任意整數倍縮放）依 `TextWindows[1..3]` 精確縮放後矩形合成至輸出緩衝區。底色即時由 `CurClip->bg` 查詢 VGA DAC palette（支援 MD 夢境色盤切換）。當 `CON_setClip` / 面板切換 / 對話結束觸發 invalidation 時即時清除對應層，並在滑鼠游標位置保留原游標可見性。 |
| **4. 關鍵字輸入與遊戲機制保真** | 保留 `CON_gets` 原始英文關鍵字輸入與 `TALK_MatchKeywords` 比對邏輯；對話中 `@keyword` 以高亮顯示「繁中譯詞（English）」或可設定顯示模式，避免玩家不知該輸入何英文關鍵字，同時確保所有分支、拒絕條件、任務旗標與存檔 100% 與原版相容。 |
| **5. MD VROOMM Overlay 切換安全** | 所有常駐點直接掛於 `console.c` / `object.c`；`parse_statement` 透過常駐 `TalkDriver_STUB`（`stub_talkdr:0034`）與 `stub_talkdr+0x10` 動態解析 `(loaded_seg):1756`，當 `loaded_seg` 變動或歸零時自動失效重綁。 |

---

## 5. 回退至 Route B1 的明確觸發條件

P2 實作中若遇到以下**任一**經兩輪不同實作嘗試仍無法解決的硬障礙，立即停止於 Route A 並提交 ADR-002 轉入 Route B1（最小可逆 guest shim）：

1. 兩作任一作之 `CON_putch0` 分頁控制（`LinesBeforeMore` 同步）在 host 側無法穩定與高解析繁中分頁對齊，導致實際遊戲長對話卡死或漏字。
2. 無法在不觸及 guest 指令流的情況下安全區分 `CON_DrawCharCb` 屬於「已被繁中取代之語意文字」或「需保留之原版 UI／輸入回顯／游標」，導致反覆出現中英疊字或殘影。
3. MD 在強制 VROOMM 卸載／重載壓力測試（`R11`）下，host 側無法於 `INT 3Fh` 完成載入前即時辨識新 RAM 段並捕獲首句對話。

---

## 6. 進入 P2 的最小施工步驟

經人類批准本 ADR 後，P2 將嚴格依序執行（不展開全量翻譯）：

1. **P2A — 共用核心（`runtime/common` + DOSBox-X 自有獨立補丁層）**：
   - 建立獨立可編譯之 DOSBox-X 繁中文字外掛模組（GPL-2.0 獨立原始碼目錄，不污染原版 GOG 檔與本機既有 `<dosbox_x_ai_dir>`）：含版本 SHA-256 Guard、UTF-8 詞條載入器、FreeType 字型快取（2×/4× 16px/32px）、兩階段 Commit Gate、持久性高解析合成層（於 `RENDER_EndUpdate()` 合成）與開關機／中英切換設定。
   - 一併修正 `UnpackFrameToRGBA8888()` 的 `CAPTURE_FLAG_DBLW` 截圖 bug 以便輸出無條紋之高解析驗收截圖。
   - 補齊 C++/Python 單元測試（UTF-8 錯誤、缺字、未知 key、超長折行、分頁、層清除、錯誤 EXE hash 拒絕）。
2. **P2B — SE 主遊戲高解析繁中 PoC（`adapters/se` + 少量 PoC 譯文）**：
   - 實作 SE 語意轉接器與高解析覆蓋，驗證起始村落 2–3 位 NPC（含 Intanya 與部落角色，≥12 句含 keyword／分支／長句）、≥10 個物件／裝備名、≥3 則 Look 敘述與 ≥10 條常用 UI／系統訊息。
   - 產出 `C1–C6`（含 2× 與 4× 對照、英文安全回退與原版行為對照回歸）。
3. **P2C — MD 主遊戲高解析繁中 PoC（`adapters/md` + 少量 PoC 譯文）**：
   - 沿用同一共用核心，實作 MD 轉接器（含 VROOMM `stub+0x10` 動態段解析與強制卸載／重載 `R11` 測試、`$G` 專屬動態模板），完成同量級三情境（Spector / Nellie Bly 等初期 NPC、物件／裝備／Look 與艙門／互動訊息）與 `C1–C6` 截圖。
4. **P2 審查門檻**：交付 `P2_REPORT.md` 與 `P2_SHOWCASE_INDEX.md`，停下交由人類檢視兩作實際繁中畫面與互動，確認後才進入 P3 全文本系統。
