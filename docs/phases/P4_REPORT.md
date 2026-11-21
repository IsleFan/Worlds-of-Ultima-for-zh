# P4 階段完成報告：雙作全量繁體中文化、互動輸入升級、書籍／過場／啟動器支援（`P4_REPORT.md`）

- **階段**：`P4`（Full Localization, Interactive Input UX, Books/Cutscenes & Launchers）
- **狀態**：`PASS`（待人類覆核實機體驗後進入 `P5` 全線通關與發佈封裝）
- **權威依據**：[AUTHORITY_STYLE_GUIDE.md](file:///d:/git/Worlds-of-Ultima-for-zh/docs/authority/AUTHORITY_STYLE_GUIDE.md) 與 [authority_glossary.json](file:///d:/git/Worlds-of-Ultima-for-zh/translations/glossary/authority_glossary.json)（188 條鎖定權威詞條）
- **字型**：`jf-openhuninn-2.1.ttf`（`SIL OFL 1.1`，經純 Python TTF `cmap` 檢查全語料零缺字）

---

## 1. 雙作全量翻譯覆蓋率（100.0% Displayable Coverage）

透過 `python -m tools.wou extract/lint/build/report --game all` 實測統計（排除非顯示項目 `EXCLUDED` 及圖像內嵌文字 `BLOCKED`）：

| 類別 | *The Savage Empire* (SE) | *Martian Dreams* (MD) | 備註 |
|---|---|---|---|
| **NPC 姓名 (`npc_name`)** | **68 / 68 (100%)** | **99 / 99 (100%)** | 含 MD 夢境／變身底線 `_` 變體 |
| **NPC 開場描述 (`talk_desc`)** | **68 / 68 (100%)** | **99 / 99 (100%)** | 與「你看見」無縫連貫接續 |
| **全角色對話 (`talk_text`)** | **2,707 / 2,707 (100%)** | **4,141 / 4,141 (100%)** | 含 SE 印坦亞 9 題／MD 特斯拉 9 題手冊防拷問答 |
| **世界物件／地形 (`look_tile`)** | **461 / 461 (100%)** | **587 / 587 (100%)** | 單複數模板全展開 |
| **遊戲介面／戰鬥／解謎 (`game_ui`)** | **313 / 313 (100%)** | **524 / 524 (100%)** | 採 `ui_h` 雜湊鍵值（零英文原文外洩）＋通用 `%s/%d/%c/%x` 參數代換 |
| **書籍與文件 (`book_text`)** | — | **31 / 31 (100%)** | `MDTEXT.LZC` 全 31 本書（331 段）經 `UseRead` 重排渲染 |
| **過場與創角劇本 (`cutscene_text`)** | — | **6 / 6 (100%)** | `SCENETXT.LZC` 全 6 段（179 行）於 `MARTIAN.EXE` 渲染 |
| **啟動器文本 (`launcher_text`)** | **59 / 59 (100%)** | **4 / 4 (100%)** | `SAVAGE.EXE` 故事／甦醒／美德測驗／結局與 `MARTIAN.EXE` |
| **總可顯示覆蓋率** | **3,676 / 3,676 (100.0%)** | **5,491 / 5,491 (100.0%)** | **雙作總計 9,167 / 9,167（100.0%）** |
| **合併執行期語言包條目數** | **3,629 條** (`se/wou_zhtw.woupack`) | **5,823 條** (`md/wou_zhtw.woupack`) | 修改 `.woupack` 不需重編 DOSBox-X |
| **中文輸入別名表 (`input_aliases.json`)** | **171 條** | **185 條** | 由權威詞庫自動產生 |
| **顯式排除 (`EXCLUDED`)** | 1,325 條 | 2,075 條 | `0xEF`/`0xF8` 關鍵字與 `ASKC` 過濾、磁片標籤、C 執行期內部字串 |
| **圖像內嵌文字 (`BLOCKED`)** | 4 項 (`TITLE/CREATE/INTRO/ENDGAME.LZC`) | 4 項 (`MDSCREEN/MDMENU/TITLE/CREDITS.LZC`) | 明確標示於報告，保留於 P5 決定是否繪製覆蓋層 |

---

## 2. P4 核心功能實作清單

### 2.1 互動式輸入體驗升級（經人類核准）
1. **滑鼠點擊紅字關鍵詞**：對話中的 `{kw:中文(English)}` 自動登記互動熱區，滑鼠移入顯示底線提示，左鍵點擊即自動送出對應英文關鍵詞（支援多詞手冊解答如 `(Time Capsule)`）。
2. **底部快捷關鍵詞列**：在「你說：」輸入等待時，Window 2 底部自動顯示 `[F5姓名] [F6職業] [F7再見] [F8是] [F9否]`，滑鼠點擊或按 `F5–F9` 即可一鍵發問。
3. **Windows 中文輸入法直打轉譯**：透過 SDL 1.x `SDL_FlushIMString` 接收 Windows 注音／倉頡等中文輸入法組字，於 `Enter` 時查表 [se/input_aliases.json](file:///d:/git/Worlds-of-Ultima-for-zh/translations/se/input_aliases.json) / [md/input_aliases.json](file:///d:/git/Worlds-of-Ultima-for-zh/translations/md/input_aliases.json) 自動轉譯為原版英文關鍵詞送交 `GAME.EXE`；亦 100% 保留直接輸入英文。

### 2.2 動態 UI、書籍與雙作啟動器掛鉤（Route A 原版零修改）
1. **雜湊鍵值 `ui_h` 與通用 `CON_printf` 參數代換**：支援 medium-model `%s/%d/%u/%c/%x` 參數讀取與自動物件／NPC／方向名翻譯，並追蹤 `win3_last_ended_nl` 精準處理多段串接訊息。
2. **MD `UseRead` 書籍與宣誓書渲染**：不需額外 VROOMM 補丁，直接於 Window 2 攔截 `UseRead` 的 `CON_printf("%s", line)`，自動重排英文 70 欄硬斷行為流暢繁中段落並保留原版 `*` 分頁停頓。
3. **SE / MD 啟動器獨立 Profile 與 `R10` 切換**：
   - `SAVAGE.EXE` (`764e75a0...`) 掛鉤 `ResetText` / `FadeOut` / `TXT_puts`。
   - `MARTIAN.EXE` (`15e781a0...`) 掛鉤 `PrintText` / `FadeOut` / `TXT_puts`。
   - 透過 DOS `INT 21h/4Bh` (`WOU_ZH_OnDosExecute`) 自動清空狀態並無縫切換至 `GAME.EXE` Profile，完全保留原版 4 支 GOG 執行檔零位元組修改。

---

## 3. 自動化 QA 與實機驗證結果

- **`python -m tools.wou lint --game all`**：**0 Errors**（共檢查 **19,465** 條目，含 188 條權威詞彙、雙作全部 `.woupack` 與 `canonical.json`；零缺字、零簡體字、零權威譯名漂移、零動態佔位符遺漏）。
- **`python -m unittest discover -s tests -p "test_*.py" -v`**：**11 / 11 PASS**。
- **`build/test_wou_zh_core.exe`**：**6 / 6 PASS**（涵蓋 4 支 GOG EXE 版本守衛、`ui_h` 查詢、完整合併包載入 SE=3,629 / MD=5,823、別名解析與紅字熱區）。
- **`python tools/baseline_audit.py audit-tracked`**：**PASS**（零侵權英文原文或私本外洩）。
- **實機驗證（`tools/p2_verify.py --game all --mode zh2x` & `tools/p2_regression_test.py`）**：SE 與 MD 全量合併包實機驗證與回歸測試（`R01/R02/R08/R09/R11/R14`）全數通過。

---

## 4. 下一步（進入 P5）

通過 P4 審核後，P5 將執行：
1. SE／MD 實機抽測（含啟動器、MD 書籍、中文輸入法／滑鼠點紅字實戰體驗）與玩家反饋潤飾。
2. 評估 `BLOCKED` 圖像文字（如 MD 左下角銅桿標籤、主選單按鈕）是否需於 P5 補上高解析覆蓋標籤。
3. 產出完整使用手冊、乾淨發佈套件（不含原版遊戲與字型侵權物，提供一鍵啟動腳本）與最終驗證清單。
