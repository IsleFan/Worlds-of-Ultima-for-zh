# P2 階段報告：共同核心與雙作（SE / MD）高解析繁中實機 PoC

- **階段**：`P2`（P2A 共同核心與 DOSBox-X 原生掛鉤 / FreeType 合成層 → P2B *The Savage Empire* 實機 PoC → P2C *Martian Dreams* 實機 PoC）
- **狀態**：`PASS`（等待人類審核實機截圖與 P2 Gate，未經核准不進入 P3）
- **路線**：ADR-001 **Route A**（DOSBox-X 原生掛鉤 + 持久化 FreeType 高解析文字合成層；原版 GOG 執行檔與磁碟資產 0 位元組修改）
- **使用字型**：`jf-openhuninn-2.1.ttf`（jf open 粉圓 2.1，授權 `SIL OFL 1.1`，SHA-256 `9d5bf4932d31fe94c18cd8cfddc98bc1b14ce10f4e354c682179db290a99c825`，透過本機 gitignored `config/local.json` 的 `font_path` 載入，並已登錄於 `docs/THIRD_PARTY_REGISTER.md` 與 `NOTICE.md`）

---

## 1. P2A 共同核心與 DOSBox-X 原生合成層實作

### 1.1 模組架構

| 檔案 | 職責 |
|---|---|
| `runtime/dosboxx/wou_zh_core.h` / `.cpp` | 純 C++17 核心（零 DOSBox-X 依賴，可獨立單元測試）：RFC 6234 SHA-256、嚴格 UTF-8 解碼、`.woupack` 載入器（嚴格驗證 `@game` 與 `@exe_sha256`）、語境感知雜湊鍵、`$`/`#` 動態佔位符展開（`$P`/`$N`/`$G`/`$Y`/`$Z`/`#0..#9` 與 `{kw:...}` 紅字關鍵詞）、Two-Stage Commit Gate（含缺字拒收與中文避頭尾排版）、`WindowOverlay` 與 `PanelLabelSpan` 狀態機、GOG 執行檔版本守門員。 |
| `runtime/dosboxx/wou_zh.h` / `wou_zh_dosbox.cpp` | DOSBox-X 原生掛鉤與 FreeType 合成層：監控 `DOS_Execute` / `DOS_Terminate`、`CON_DrawCharCb`、`CON_printf`、`CON_putch`、`CON_EchoChar`、`CON_prompt`、`GetObjectString`、`STAT_ShowParty` / `STAT_ShowPortrait` / `STAT_ShowInventory` 與 `TalkDriver`（MD 含 VROOMM `stub+0x10` 追蹤）；於 2×（`640×400`）與 4×（`1280×800`）輸出緩衝區直接光柵化原生 FreeType 字形並保留原版軟體滑鼠游標。 |
| `runtime/dosboxx/apply_patch.py` | 冪等 GPL-2.0 補丁套用腳本：將上述原始檔與最小侵入掛鉤套用至本機獨立建置樹 `build/dosbox-x-wou/`（gitignored，不修改上游 `<dosbox_x_ai_dir>`），同時修正 `debug_ai.cpp` 的 `CAPTURE_FLAG_DBLW` 截圖位移 bug，並為 UTF-8 原始檔加上 MSVC `/utf-8` 編譯參數。 |
| `tests/test_wou_zh_core.cpp` | 獨立 C++17 單元測試（5 項測試全數 PASS）。 |

### 1.2 關鍵技術突破與除錯實證

1. **零修改客體程式碼的 `CON_DrawCharCb` 抑制機制**：
   - 兩作 `CON_DrawCharCb`（SE `05D0:028B`、MD `2238:02FF`）尾聲均驗證為精確 Pascal `RETF 6`（`5E 8B E5 5D CA 06 00`）。
   - 當 Two-Stage Commit Gate 成功提交高解析中文排版後，`WOU_ZH_OnInstruction()` 在 `CON_DrawCharCb` 入口直接彈出 `ret_ip` / `ret_cs` 並推進 `SP += 6`，乾淨略過低解析 VGA 英文繪製，客體 RAM 與磁碟 `GAME.EXE` 均 **0 位元組改動**。
2. **兩段式提交門檻（Two-Stage Commit Gate）**：
   - 未命中譯文、UTF-8 損毀、字型缺字、佔位符異常或版面溢位時，一律拒絕提交並**保留原版英文顯示**（絕不先抹白視窗再失敗）。
3. **32-bpp 渲染快取與軟體滑鼠游標保留**：
   - DOSBox-X `svga_s3` Mode 13h 的 `scalerSourceCacheBuffer` 為 32-bpp `B,G,R,0`（`cachePitch = 1280`）。`RestoreMouseCursorOverRect32()` 同時相容 32-bpp 與 8-bpp 快取，於疊層之上精確還原非羊皮紙背景的游標像素，消除 4-byte 條紋瑕疵。
4. **面板標籤視窗（Window 1）精細區塊疊合**：
   - Window 1 僅針對已翻譯標籤（如 `裝:`、`物:`、`指令`、`遠程`、肖像名牌與隊員名稱）繪製緊密矩形（`PanelLabelSpan`），絕不覆蓋 NPC 肖像、紙娃娃、裝備槽或物品圖示；進入 `TalkDriver` 時主動清除前一次 Party/Inventory 殘留標籤。
5. **高解析截圖管線修正**：
   - 修正 `debug_ai.cpp` 中 `CAPTURE_FLAG_DBLW` 導致右半畫面條紋的位移錯誤，並提供 `WOU_ZH_RAW_CAPTURE=1`（純客體 VGA 底層畫面）與 `WOU_ZH_ENABLED=0`（純英文回退模式）對照輸出。

---

## 2. P2B（SE）與 P2C（MD）實機涵蓋範圍

兩作翻譯包僅保存 ID/雜湊鍵與繁體中文譯文（零版權英文原文段落）：

| 遊戲 | 翻譯包 | 總條目 | 對話（`dlg_txt`） | 物件/裝備（`obj_id`+`obj_name`） | UI/系統/面板（`ui`） | 方位（`dir`） | 實機涵蓋 NPC |
|---|---|---:|---:|---:|---:|---:|---|
| **SE** | `translations/se/p2_poc.woupack` | **117** | 52 | 32（1+31） | 25 | 8 | Intanya（NPC 33）、Triolo（NPC 9）、Aloron（NPC 16） |
| **MD** | `translations/md/p2_poc.woupack` | **123** | 50 | 35（1+34） | 30 | 8 | Spector（NPC 2）、Nellie Bly（NPC 3）、Tesla（NPC 4）、Garrett（NPC 16）、Dibbs（NPC 19） |

### 2.1 SE（*The Savage Empire*）實機驗證摘要
- **版本守門**：成功辨識 `se-gog-game-1.6`（SHA-256 `19d1b76efdd14b70122d99b74243e37456602a34f8123644a37c2f0ef0ff2122`）與記憶體指紋 `FAR_DATA:0000 == "critical!\n"`。
- **情境 1（對話）**：實機觸發 **Intanya（NPC 33）** 開場劇情、手冊問答驗證、`job` / `spirits` / `jimmy` / `bye` 與 **Triolo（NPC 9）** 對話（`job` / `tribe` / `bye`），累計 20+ 次 `DLG_COMMIT` 命中；長段落分頁、`$P` 動態角色名展開、紅字關鍵詞（`蟻人(Myrmidex)`、`特里奧洛(Triolo)`、`印坦亞(Intanya)`、`精靈(spirits)`、`治療(heals)`）與藍字輸入提示（`你說：`）均清晰無疊字。
- **情境 2（物品與裝備）**：`F1` 裝備欄（`裝: 0/17s`、`物: 0/34s`、`指令`，紙娃娃/小刀/16 格槽位零遮擋）與 `Look` 察看（`aatr>察看-`、`你看見特里奧洛。`）。
- **情境 3（系統 UI 與存檔）**：隊伍切換（`特里奧洛`）、`aatr>交談-特里奧洛`、`aatr>略過！`、`aatr>儲存進度？Y`，對話結束後立即清除 Window 2 零殘影。

### 2.2 MD（*Martian Dreams*）實機驗證摘要
- **版本守門與 VROOMM 追蹤（R11）**：成功辨識 `md-gog-game`（SHA-256 `c96758de1fb64ed223ca818762c82039d9420adca1a9d6a06a95ee9c515df8f3`）。實機日誌完整記錄兩輪對話跨 `Use`/`Rest` overlay 切換的 VROOMM 追蹤：
  - Talk Cycle #1（Spector）：`VROOMM_TRACK [TalkDriver] stub=37AC loaded_seg 0000->4942 gen 0000->0000`（10 次 `DLG_COMMIT`）
  - 介入 `Use` 與 `Rest` 觸發 overlay 交換後 → Talk Cycle #2（Nellie Bly）：`VROOMM_TRACK [TalkDriver] stub=37AC loaded_seg 4942->4942 gen 0000->0104`（8 次 `DLG_COMMIT`）
- **情境 1（對話）**：實機驗證 **Spector（NPC 2）**（`name`、`job`、`mars`、`bye`）與 **Nellie Bly（NPC 3）**（`name`、`job`、`pulitzer`、`bye`），紅字關鍵詞（`普立茲(Pulitzer)`、`布萊克威爾島(Blackwell)`）與混合未譯段落優雅英文回退皆無亂碼或重疊；`$G` 性別/稱謂動態佔位符亦已完成核心支援與單元測試覆蓋。
- **情境 2（物品與裝備）**：`F1` 裝備欄（`裝: 0/25s`、`物: 1/50s`、`指令`，紙娃娃/懷錶/槽位與白色手形滑鼠游標清晰無遮擋）、`Look` + `Use` 舷窗（`察看-`、`你看見舷窗。`、`avatar>使用-舷窗`、`舷窗無法使用。`）。
- **情境 3（系統 UI 與存檔）**：隊伍面板（`史派克特`、`奈莉·布萊`）、動態方向訊息（`你聽見東南方傳來動靜！`）、`avatar>儲存進度？Y`。

---

## 3. 驗證與回歸測試矩陣

| 檢查項目 | 指令 / 工具 | 結果 | 關鍵證據 |
|---|---|---|---|
| **C++17 核心單元測試** | `build/test_wou_zh_core.exe` | **PASS (5/5)** | `TestSha256AndVersionGuard`、`TestUtf8StrictAndCommitGate`、`TestPackLoadingAndContextIsolation`、`TestWindowOverlayLifecycle`、`TestRealP2PacksLoadCleanly (SE=117, MD=123)` |
| **Python 單元測試** | `python -m unittest discover -s tests -v` | **PASS (4/4)** | 語境雜湊隔離、SE/MD 佔位符解析、事件記錄、版本守門員 |
| **SE 實機 PoC（C1–C6）** | `python tools/p2_verify.py --game se --mode all` | **PASS** | 2×（`640×400`）`C1/C1b/C2/C3/C4/C5`、4×（`1280×800`）`C6a`、英文回退 `C6b`、原始客體 `C6c` |
| **MD 實機 PoC（C1–C6）** | `python tools/p2_verify.py --game md --mode all` | **PASS** | 2×（`640×400`）`C1/C2/C3/C4/C5`、4×（`1280×800`）`C6a`、英文回退 `C6b`、原始客體 `C6c` |
| **R01 / R14 原檔完整性** | `python tools/p2_regression_test.py` | **PASS** | GOG 原始目錄與工作複本之 SE/MD `GAME.EXE` SHA-256 100% 一致、0 位元組修改 |
| **R02 損毀翻譯包回退** | `python tools/p2_regression_test.py` | **PASS** | `Pack load REJECT (malformed pack line 4) -> pure English fallback.`，畫面呈現完整原版英文 |
| **R08 高解析尺寸與品質** | `python tools/p2_regression_test.py` | **PASS** | 全部 2×（`640×400`）與 4×（`1280×800`）PNG 尺寸精確吻合，實圖目視檢核清晰無條紋 |
| **R09 跨模式存讀檔相容** | `python tools/p2_regression_test.py` | **PASS** | SE（村莊存檔含 Triolo）與 MD（太空艙存檔）於中文模式存檔後，切換 `WOU_ZH_ENABLED=0` 純英文模式均正常載入且狀態一致 |
| **R11 MD VROOMM 追蹤** | `tools/p2_verify.py` (`md_zh2x_wou_zh.log`) | **PASS** | 跨 `Use`/`Rest` 切換後 `TalkDriver` 仍精準攔截並提交中文（`gen 0000->0104`） |
| **受版控檔案稽核** | `python tools/baseline_audit.py audit-tracked` | **PASS** | 0 項資產政策違規、無私本/原版二進位/英文原文外洩、無私人絕對路徑硬編 |

---

## 4. 已知限制與後續階段（P3 / P4）規劃

1. **啟動器與創角介面（`SAVAGE.EXE` / `MARTIAN.EXE`）**：依計畫保留於 **P4** 處理，目前版本守門員僅對 `GAME.EXE` 啟用中文疊層，其他執行檔安全保持原版英文。
2. **全語料翻譯與圖片字**：P2 僅涵蓋兩作高頻驗證場景（SE 117 條、MD 123 條）；全量對話萃取、詞彙表、專有名詞統一、NPC `CONVERSE` 例外（含 SE NPC 56 `bad_let` 編碼異常）與非文字字型/圖片按鈕（如 MD 底部直立英文撥桿標籤）屬 **P3 / P4** 範圍。
3. **兩作獨立性**：SE 與 MD 已驗證共用同一套 C++17 核心與 FreeType 渲染層，僅在 profile 位址表與 MD VROOMM stub 追蹤上參數化分流。

---

## 5. P2 Gate 審核清單（等待人類確認）

- [x] P2A 共同核心與 DOSBox-X 原生高解析渲染層可重複建置並通過全部 C++/Python 單元測試。
- [x] P2B（SE）與 P2C（MD）皆已完成 3 大核心情境（對話、裝備/物件、UI/存檔）實機高解析繁中顯示。
- [x] 雙作皆具備 `C1–C6` 實機截圖（含 2× `640×400`、4× `1280×800`、純英文回退、原始客體對照），索引詳見 `docs/phases/P2_SHOWCASE_INDEX.md`。
- [x] R01 / R02 / R08 / R09 / R11 / R14 回歸驗證全數 PASS。
- [ ] **人類視覺審核**：請審閱雙作 `C1–C6` 實機截圖（每作至少 1 張長段落對話 + 1 張裝備/物品操作 + 1 張 4× 高解析對照），確認字體大小、排版、紅字關鍵詞與視窗整潔度是否滿意，再決定是否核准進入 **P3**。
