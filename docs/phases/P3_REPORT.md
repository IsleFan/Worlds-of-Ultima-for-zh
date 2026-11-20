# P3 階段報告：權威檔建立、全語料盤點與翻譯自動化管線

- **階段**：`P3`（權威檔與詞彙表 → 乾淨獨立全文本盤點抽取器 → 翻譯 QA Linter → 公開封裝與雙向輸入別名建置器 → 覆蓋率與異常報表）
- **狀態**：`PASS`（等待人類覆核「權威檔／詞彙表」與 P4 翻譯範圍定案，核准後再展開 P4 正式全量翻譯與點擊／中文輸入法升級）
- **版本**：`extractor/builder v1.0.0`（`wou-p3-1.0.0`），權威詞庫修訂 `2026-11-21-p3-authority-v1`

---

## 1. 權威檔與機器可讀詞彙表（優先建立）

依專案主持人指示與計畫第 6 節，我們先建立雙層權威檔作為全專案唯一詞彙與風格基準（Source of Truth）：

1. **人類審閱用權威指南**：`docs/authority/AUTHORITY_STYLE_GUIDE.md`
   - 確立四級權威順序：**T1（人類專案主持人裁決） > T2（台灣《創世紀》系列既有權威，參照 `u6-cht` / 1992 聖者之書特別版，`CC BY-SA 4.0` 標註來源） > T3（台灣正體歷史人物、天文地理與古生物標準譯名） > T4（本專案外傳原創角色／部族／火星科學統一譯名）**。
   - 明確區分雙作語氣（**嚴禁將 U6 古文「汝／卿」套用於 SE／MD**）：SE 採 1990s 探險流暢現代繁中＋伊歐頓部族第三人稱自稱；MD 採 1893 維多利亞時代紳士／學者／歷史群像優雅繁中（搭配 `$G` 動態稱謂）。
   - 明定台灣正體中文、全形直角引號、動態佔位符（`$P`/`$N`/`$G`/`$Y`/`$Z`/`#0..#9`）、紅字關鍵詞 `{kw:中文(English)}` 與三軌輸入規格（**滑鼠點擊紅字／快捷詞 ＋ 中文輸入法別名轉譯 ＋ 原版英文直打**）。
   - 透明列出 16 項核心譯名決策供人類最終覆核或隨時覆寫。
2. **機器可讀單一權威詞庫**：`translations/glossary/authority_glossary.json`
   - 首版共收錄 **188 條權威詞條**（`common: 27`、`se: 81`、`md: 80`；按權威層級 `T2: 15`、`T3: 43`、`T4: 130`；按類別：角色 `118`、關鍵詞 `18`、生物／恐龍 `13`、SE 全部 11 部族 `11`、道具 `9`、地點 `8`、系統動詞 `8`、概念 `3`）。
   - 涵蓋 **SE 全部 68 腳本角色與 11 部族**、**MD 全部主要歷史人物（特斯拉、佛洛伊德、奈莉·布萊、居禮、愛迪生、羅斯福、卡內基、赫斯特、普立茲、羅威爾、梅里愛、威爾斯、厄普、蒂芙尼、列寧、卡弗、克萊門斯、皮里、伯恩哈特、拉斯普丁、高德曼、水牛比爾、災星簡等）與火星種族**。
   - 每條皆附 `aliases_zh`（自動生成雙向中文輸入別名表：`se/input_aliases.json` 171 條、`md/input_aliases.json` 185 條）與 `avoid`（供 `lint` 自動攔截詞彙漂移，如禁止混用「阿瓦塔」「弗洛伊德」「居里」「普利策」「拉斯普京」）。

---

## 2. Clean-Room 全文本盤點與翻譯管線 CLI（`python -m tools.wou`）

所有工具皆為獨立 clean-room Python 3 實作（零複製未授權反編譯程式碼），完全遵守 `docs/ASSET_POLICY.md`（原文語料僅存於 gitignored `private/corpus/`；公開 `translations/` 僅含 ID/雜湊/繁中譯文/別名表與 `manifest.json`）：

| 指令 | 模組 | 功能摘要 |
|---|---|---|
| `python -m tools.wou extract --game se\|md\|all` | `tools/wou/lzc.py`、`extract.py` | 獨立 9–12 bit LZW 解壓與 LZC 容器讀取、SE/MD 分離抽取 `TALK.LZC` / `LOOK.LZC` / `MDTEXT.LZC` / `SCENETXT.LZC` / `GAME.EXE` / `SAVAGE.EXE` / `MARTIAN.EXE`、自動帶入 P2 實機驗證條目、顯式記錄 `IMAGE_EMBEDDED` 與 `EXCLUDED` 項目及所有位元組碼異常。 |
| `python -m tools.wou lint --game se\|md\|all` | `tools/wou/lint.py` | 檢核權威詞庫完整性、純 Python 解析 `jf-openhuninn-2.1.ttf` `cmap` 全量驗證零缺字、簡體字與大陸用語攔截、`avoid` 詞彙漂移攔截、動態佔位符集合一致性、`{kw:...}` 語法、重複鍵與長度上限。 |
| `python -m tools.wou build --game se\|md\|all` | `tools/wou/build.py` | 先行通過 `lint` 門檻後，由 `authority_glossary.json` 生成雙作隔離之 `translations/{se,md}/input_aliases.json` 與版本化 `translations/manifest.json`（含 SHA-256 校驗；修改譯文完全無須重編 DOSBox-X）。 |
| `python -m tools.wou report --game se\|md\|all` | `tools/wou/report.py` | 輸出完整分類盤點表、以「已確認可顯示條目」為分母的真實覆蓋率與所有異常明細至 `private/corpus/p3_coverage_report.json`。 |

---

## 3. 雙作全文本盤點與基線覆蓋率表（P3 Baseline）

### 3.1 *The Savage Empire*（SE）— `SAVAGE/GAME.EXE` (`19d1b76e...`) & `SAVAGE.EXE` (`764e75a0...`)

| 類別（`kind`） | 來源檔案 | 總條目 | 獨立文本數 | 已實機驗證（P2） | 待翻譯 | 狀態說明 |
|---|---|---:|---:|---:|---:|---|
| `npc_name` | `TALK.LZC`（68 腳本） | 68 | 68 | 2 | 66 | 肖像／隊伍名稱 |
| `talk_desc` | `TALK.LZC`（68 腳本） | 68 | 67 | 2 | 66 | NPC 外貌描述（與「你看見」行內合併） |
| `talk_text` | `TALK.LZC`（68 腳本） | 2,961 | 2,634 | 48 | 2,913 | 完整對話段落與分歧回覆 |
| `look_tile` | `LOOK.LZC`（471 筆） | 471 | 336 | 40 | 421 | 10 筆原版空白佔位標為 `EXCLUDED` |
| `game_ui` | `GAME.EXE` | 362 | 357 | 33 | 329 | 系統、指令、裝備、戰鬥與錯誤訊息 |
| `launcher_text` | `SAVAGE.EXE` | 73 | 66 | 0 | 73 | 啟動器、創角與過場文字（P4 範圍） |
| `talk_keyword` | `TALK.LZC` (`0xEF`) | 1,185 | 469 | — | — | `EXCLUDED`（引擎比對鍵，供別名表參考） |
| `excluded_artifact` | `SE.1`–`SE.8` | 8 | 8 | — | — | `EXCLUDED`（舊磁片卷標檔，非遊戲顯示文字） |
| `image_embedded` | `TITLE/CREATE/INTRO/ENDGAME.LZC` | 4 | 4 | — | — | `BLOCKED`（圖像內嵌字，P4/P5 另行裁決） |
| **SE 可顯示合計** | — | **3,993** | **3,514** | **125（3.13%）** | **3,868** | 總清冊 5,200 筆（含 1,203 `EXCLUDED`、4 `BLOCKED`） |

### 3.2 *Martian Dreams*（MD）— `MARTIAN/GAME.EXE` (`c96758de...`) & `MARTIAN.EXE` (`15e781a0...`)

| 類別（`kind`） | 來源檔案 | 總條目 | 獨立文本數 | 已實機驗證（P2） | 待翻譯 | 狀態說明 |
|---|---|---:|---:|---:|---:|---|
| `npc_name` | `TALK.LZC`（99 有效腳本） | 99 | 98 | 6 | 93 | 肖像／隊伍名稱（含底線名稱如 `Nellie_Bly`） |
| `talk_desc` | `TALK.LZC`（99 有效腳本） | 99 | 93 | 4 | 95 | NPC 外貌描述 |
| `talk_text` | `TALK.LZC`（99 有效腳本） | 4,433 | 3,956 | 46 | 4,387 | 完整對話段落（含 `$G` 動態性別稱謂） |
| `look_tile` | `LOOK.LZC`（623 筆） | 623 | 489 | 38 | 549 | 36 筆原版空白佔位標為 `EXCLUDED` |
| `book_text` | `MDTEXT.LZC`（31 篇） | 31 | 31 | 0 | 31 | 書籍、手冊、報紙、信件與操作指南 |
| `cutscene_text` | `SCENETXT.LZC`（6 篇，LZW） | 6 | 6 | 0 | 6 | 開場與過場劇情旁白腳本 |
| `game_ui` | `GAME.EXE`（常駐＋17 overlays） | 605 | 596 | 25 | 580 | 系統、指令、裝備、夢境與機械互動訊息 |
| `launcher_text` | `MARTIAN.EXE` | 24 | 24 | 0 | 24 | 啟動器與創角文字（P4 範圍） |
| `talk_keyword` | `TALK.LZC` (`0xEF`) | 1,895 | 835 | — | — | `EXCLUDED`（引擎比對鍵，供別名表參考） |
| `excluded_artifact` | `TALK.LZC` member 0 | 1 | 1 | — | — | `EXCLUDED`（原版誤打包之 DOS 建置批次檔 `:tryagain`） |
| `image_embedded` | `MDSCREEN/MDMENU/TITLE/CREDITS.LZC` | 4 | 4 | — | — | `BLOCKED`（含 MD 底部直立英文撥桿等圖像字） |
| **MD 可顯示合計** | — | **5,884** | **5,279** | **119（2.02%）** | **5,765** | 總清冊 7,820 筆（含 1,932 `EXCLUDED`、4 `BLOCKED`） |

---

## 4. 顯式異常清冊（零靜默跳過）

1. **SE `TALK.LZC` member 54（NPC 56 `Kunawo`）**：原版 `bad_let` 編碼異常（P1 與 P3 皆顯式記錄，執行期維持原版位元組不改寫）。
2. **SE `TALK.LZC` member 7（NPC 9 `Triolo` @ `pc=0x11E5`）**：罕見位元組 `0x9B`，顯式標記以利 P4 確認不影響文字段界線。
3. **MD `TALK.LZC` member 0**：原版 Origin Systems 打包進封存檔的非腳本 DOS 批次檔（`b':tryagain\r\nmake > talk.log...'`），已明確歸類為 `EXCLUDED`。
4. **MD `TALK.LZC` member 18（NPC 18 `Blood` @ `pc=0x08C3`、`0x0A96`）**：罕見位元組 `0xDF`（醫療檢核段），已顯式標記並保留原位元組。

---

## 5. 驗證結果摘要

| 驗證命令 | 結果 | 備註 |
|---|---|---|
| `python -m tools.wou extract --game all` | **PASS (exit 0)** | SE 5,200 筆 / 68 腳本；MD 7,820 筆 / 99+1 腳本 |
| `python -m tools.wou lint --game all` | **PASS (exit 0)** | `jf-openhuninn-2.1.ttf` 零缺字；188 權威詞條 + 484 譯文 0 Error（3 條 `$P` 重複次數資訊性 Warn） |
| `python -m tools.wou build --game all` | **PASS (exit 0)** | 產出 `translations/manifest.json`、`se/input_aliases.json`（171 條）、`md/input_aliases.json`（185 條） |
| `python -m tools.wou report --game all` | **PASS (exit 0)** | 產出 `private/corpus/p3_coverage_report.json` |
| `python -m unittest discover -s tests -v` | **PASS (11/11)** | 涵蓋合成 LZW/CONVERSE 掃描、非腳本異常、雜湊一致性、5 類 QA 違規攔截、跨作別名隔離 |
| `build/test_wou_zh_core.exe` | **PASS (5/5)** | C++17 核心與真實 P2 翻譯包載入測試 |
| `python tools/baseline_audit.py audit-tracked` | **PASS (exit 0)** | 0 項資產政策違規，無版權英文語料外洩 |

---

## 6. P3 Gate 審核清單（等待人類確認後進入 P4）

- [x] 已優先建立人類可讀權威風格指南（`docs/authority/AUTHORITY_STYLE_GUIDE.md`）與機器可讀權威詞庫（`translations/glossary/authority_glossary.json`，188 條）。
- [x] 已完成 SE 與 MD 獨立 clean-room 全語料盤點（含 `TALK`/`LOOK`/`MDTEXT`/`SCENETXT`/`GAME.EXE`/Launcher/`IMAGE_EMBEDDED`/`EXCLUDED`）與顯式異常報告。
- [x] 已實作 `python -m tools.wou {extract,lint,build,report}` CLI 並通過 11 項 Python 單元測試與 5 項 C++ 單元測試。
- [x] 已產出雙作中英雙向輸入別名表（`translations/{se,md}/input_aliases.json`），準備好在 P4 接入 DOSBox-X 點擊紅字＋快捷詞＋中文輸入法轉譯。
- [ ] **人類審核（P3 Gate）**：請檢閱 `docs/authority/AUTHORITY_STYLE_GUIDE.md` 與 `translations/glossary/authority_glossary.json` 中的重點譯名與語氣規範，確認是否需要調整任何專有名詞，並核准進入 **P4（輸入體驗升級＋分批正式全量翻譯＋Launcher/Cutscene 支援）**。
