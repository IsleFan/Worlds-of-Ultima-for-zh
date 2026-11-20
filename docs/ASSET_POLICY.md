# Asset Policy & Repository Boundary (`docs/ASSET_POLICY.md`)

> 依 `WORLDS_OF_ULTIMA_ZHTW_MASTER_PLAN.md` 第 4 節制定。所有貢獻者與 AI Agent 必須嚴格遵守。

## 1. 嚴禁納入 Git 版控之資產

以下內容只能存放於本機 gitignored 目錄（`local/`、`private/`、`upstream/`、`evidence/`、`build/`、`dist/`），**禁止**提交至本 Repository：

1. **原版商業遊戲檔案**：GOG / 原版 DOS 的 `SAVAGE.EXE`、`MARTIAN.EXE`、`GAME.EXE`、`INSTALL.EXE`、`*.LZC`、`*.VGA`、`CHUNKS`、`MAP`、`SAVEGAME/`、PDF 手冊與參考卡。
2. **完整原文語料與轉存**：由 `TALK.LZC`、`LOOK.LZC`、`MDTEXT.LZC`、`SCENETXT.LZC` 或 EXE 抽取出的完整英文文本 JSON/TXT（僅保存於 `private/`）。
3. **未確認公開授權的第三方原始碼與二進位**：
   - `u6se-decompiled`、`u6md-decompiled`（目前 repo 內未見明示公開授權條款，列為 `REFERENCE_ONLY`，禁止複製程式碼或 vendoring 至主 repo）。
   - `ultima-ja` 發行壓縮包內的 `.COM`/`.DAT`/`.PAT`/`.LZJ`/`opengl32.dll` 及譯文（未獲授權前禁止納入或散布）。
   - Borland Turbo C++ 1.00/1.01、MASM 3.0、TLINK 等歷史商業工具鏈。
4. **私本實機證據**：含原版遊戲完整畫面之截圖、錄影、記憶體轉存（memory dump）與執行日誌，統一置於 `evidence/`，公開引用前須另行確認權利。
5. **本機個人路徑設定**：`config/local.json`（僅版控範本 `config/local.example.json`）。

## 2. 允許納入 Git 版控之資產

1. 專案原創之文件、研究筆記、自行驗證的位址／結構摘要（僅限符號名、偏移、指令特徵與短片段驗證摘要，不含大段原版遊戲文本）。
2. 專案獨立撰寫之工具程式（`tools/`）、runtime 共用核心與轉接器（`runtime/`）、單元測試與**人工合成（synthetic）測試資料**（`tests/`）。
3. 專案原創之繁體中文詞庫、風格指南與（經公開政策審核後的）僅含 ID/hash/譯文之翻譯資料（`translations/`）。
4. 具相容公開授權且完整保留歸屬聲明之第三方元件（須先於 `docs/THIRD_PARTY_REGISTER.md` 登記並通過稽核）。

## 3. 每次提交前必跑稽核

```powershell
python tools/baseline_audit.py audit-tracked
```

若 `audit-tracked` 回報任何違規檔案，**禁止提交**，須立即移除追蹤並確認 `.gitignore` 規則有效。
