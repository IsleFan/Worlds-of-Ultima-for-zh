# Third-Party Register (`docs/THIRD_PARTY_REGISTER.md`)

> P0 授權與上游參考清冊（2026-11-20 本地驗證）。原則：可讀不代表可再授權；凡未確認明示公開授權者一律標為 `REFERENCE_ONLY`，不得複製程式碼或納入發行物。

| 代號 | 專案／來源 | 本地狀態與固定版本 | 授權檢查結果 | 允許用途 | 禁止用途 | P0 決策 |
|---|---|---|---|---|---|---|
| SE-DEC | [KarlClinckspoor/u6se-decompiled](https://github.com/KarlClinckspoor/u6se-decompiled) | `upstream/u6se-decompiled`（gitignored）<br>commit `d53afb00591c086836a6abbeeb065d0c17ad276f`（2026-11-13） | Repo 根目錄與子目錄未見 `LICENSE` / `COPYING` 檔，原版遊戲衍生權利未明 | 本機靜態閱讀、研究記憶體佈局與呼叫約定、以唯讀方式於合法本機副本驗證 `dialogue_export.py` | 複製程式碼至本 repo、vendoring、直接重編後對外發布、提交其 `dialogue.json` 至本 repo | `REFERENCE_ONLY` |
| MD-DEC | [KarlClinckspoor/u6md-decompiled](https://github.com/KarlClinckspoor/u6md-decompiled) | `upstream/u6md-decompiled`（gitignored）<br>commit `a2d268301ecd165cf22c39eef87df64bb957ae67`（2026-11-15） | 同上，未見明示公開授權檔 | 本機靜態研究（含 17 個 VROOMM overlays 結構）、唯讀驗證 `dialogue_export.py` | 複製程式碼至本 repo、vendoring、直接重編後對外發布、提交其 `dialogue.json` | `REFERENCE_ONLY` |
| JA | [higesho/ultima-ja](https://github.com/higesho/ultima-ja) | `upstream/ultima-ja`（gitignored）<br>commit `8e4381c484d460e5b877a7cf96a91e95fdce01da`（2026-11-19）<br>參考釋出：`savage-v1.1`、`martian-v1.1` | 公開 repo 僅含靜態文件 HTML，無 SE/MD 補丁原始碼與再授權條款（字型另為美咲／東雲） | 閱讀公開文件、研究非覆寫式安裝概念與輸入 UX 設計 | 散布其 ZIP、`.COM`/`.DAT`/`.PAT`/`.LZJ`、`opengl32.dll` 或轉譯其日文譯文為主翻譯來源 | `REFERENCE_ONLY`（不依賴） |
| U6-CHT | [wicanr2/u6-cht](https://github.com/wicanr2/u6-cht) | `upstream/u6-cht`（gitignored）<br>commit `95a5c6249cb1ceb530f8518d22d4beff06f1fce5`（2026-11-03） | 明確分段授權（`LICENSE`）：<br>- ScummVM patch：`GPL-3.0-or-later`<br>- 工具：`MIT`<br>- 譯文／詞庫／風格：`CC BY-SA 4.0`<br>- 文件：`CC BY 4.0`<br>- 字型衍生（文泉驛）：`Apache-2.0` | 參考 16×16 persistent overlay 設計與台灣《創世紀》系列術語規範；若未來引用詞庫或工具，須嚴格保留署名與授權 | 未保留署名／ShareAlike 即引用；誤將 U6 patch 套用於 DOS 版或假設作者可授權原遊戲英文 | `APPROVED_DESIGN_AND_GLOSSARY_REF`（引用時遵守對應授權） |
| PU6E | [Shin-Aska/pu6e-reloaded](https://github.com/Shin-Aska/pu6e-reloaded) | `upstream/pu6e-reloaded`（gitignored）<br>commit `0bc3af2aac7abf96d2d6aa8d866153578bbbb7e1`（2026-09-19） | `GPL-2.0-or-later`（`LICENSE` + `NOTICE.md`） | 遊戲資料結構、地圖、物件、LZW 格式研究參考 | 違反 GPLv2+ 義務納入閉源分發 | `APPROVED_REFERENCE` |
| MCP | [pmanyeh/DOSBox-X-MCP-Debugger](https://github.com/pmanyeh/DOSBox-X-MCP-Debugger) | 本機既有路徑（透過 `config/local.json` 指向）<br>HEAD：`c89933650892dfa9d9da575bb88e1bcbf154c72b`（dirty：`M docs/dosbox-ai-bridge.md`、`?? .mcp.json`）<br>`dosbox-src` 子模組：`f27fb08fc0a1b831d8cad47a8bb134302ee7e762`（clean） | - `dosbox-src`（DOSBox-X fork）：`GPL-2.0`<br>- Python `ai/` & `tests/`：作者明確宣告**尚未選定授權（All Rights Reserved）** | 本機研發與自動化實機除錯／驗收（不降版、不修改該專案）；若 P2 基於 DOSBox-X GPL-2.0 延伸客製版，須遵守 GPL-2.0 對應原始碼義務 | 複製未授權的 `ai/` Python 碼至本專案對外散布；修改使用者原有 MCP 專案 | `LOCAL_DEV_TOOL_ONLY`；DOSBox-X 客製底層另依 `GPL-2.0` 獨立維護 |
| GOG-SE / GOG-MD | GOG DOS 版原版遊戲（使用者合法取得） | 本機唯讀來源（透過 `config/local.json` 指向）與 `local/work-copy/{se,md}` 工作副本 | 專有商業軟體（Electronic Arts Inc. / Origin Systems） | 本機唯讀基線雜湊比對、隔離工作副本實機測試與本地原文抽取至 `private/` | 上傳任何原版 EXE、`.LZC`、存檔、手冊、完整原文語料或未審核原圖至 Git／公開 release | `LOCAL_PRIVATE_ONLY` |
| Legacy DOS Tools | Borland Turbo C++ 1.00/1.01、MASM 3.0、TLINK 3.0 | 本機未配置（`legacy_tools_dir: null`） | 歷史專有商業軟體（非自由軟體） | 若使用者合法持有，僅作本機選配基線重建驗證 | 尋找不明來源下載、納入 repo 或作為必過門檻 | `NOT_PRESENT`（`PARITY_BUILD_NOT_RUN`） |

## 補充說明

1. **為何本地 MCP commit 與計畫表 2.1 不同**：計畫表 2.1 記錄之快照為 `c12b3e5a`（2026-09-30），使用者本機既有可運作版本為 `c8993365`（Phase 7E，提供 37 個工具與 Phase 6A–7E 能力）。依計畫第 2.1 節規定「不要求使用者的既有 MCP 專案降版；以現有可工作的本機版本優先」，本機版本完整保留並詳細記錄如上。
2. **中文字型（P2 階段鎖定）**：預計採用具明確可再散布授權之繁體中文字型（如 `SIL OFL 1.1` 之 Noto Sans CJK TC，或 `Apache-2.0` 之文泉驛正黑），將於 P2 正式選定並登記檔名、SHA-256 與授權全文。
