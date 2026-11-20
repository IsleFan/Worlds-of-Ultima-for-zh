# Third-Party Notices & Attributions (Draft)

> 本文件為 P0 草稿，將於公開發行（P5）前完成最終法律與授權稽核。

## 商標與原版著作權

- *Ultima*、*Worlds of Ultima: The Savage Empire*、*Worlds of Ultima: Martian Dreams* 為 Electronic Arts Inc. 之註冊商標或著作權資產（原開發：Origin Systems, Inc., 1990–1991）。
- 本專案為非官方繁體中文化研究與補丁專案，與 Electronic Arts Inc. 或 GOG.com 無關。本專案不包含亦不散布任何原版遊戲執行檔或資料檔，使用者須自行提供合法取得之 GOG DOS 版遊戲。

## 上游開源軟體與參考致謝

- **DOSBox-X**（GPL-2.0）：若最終發行包含客製化 DOSBox-X 執行檔，須依 GNU General Public License v2.0 提供對應完整原始碼／補丁與 `COPYING` 全文。
- **FreeType**（FTL / GPL-2.0）：DOSBox-X 內建字型渲染依賴，遵循其授權條款。
- **u6-cht**（[wicanr2/u6-cht](https://github.com/wicanr2/u6-cht)）：系列術語參考與 16×16 原生中文 overlay 設計啟發（文件 CC BY 4.0、詞庫／譯文 CC BY-SA 4.0、工具 MIT、引擎 patch GPL-3.0+；若後續直接引用詞庫條目，將依 CC BY-SA 4.0 保留署名與相同方式分享）。
- **pu6e-reloaded**（[Shin-Aska/pu6e-reloaded](https://github.com/Shin-Aska/pu6e-reloaded)，GPL-2.0-or-later）：遊戲資料結構參考工具。
- **DOSBox-X-MCP-Debugger**（[pmanyeh/DOSBox-X-MCP-Debugger](https://github.com/pmanyeh/DOSBox-X-MCP-Debugger)）：研發期實機除錯與自動化證據蒐集工具（`dosbox-src` 子模組為 GPL-2.0；Python `ai/` 尚未選定授權，僅作本機研發工具呼叫，不內嵌於本專案發行物）。
- **繁體中文字型（P2 鎖定）**：**jf open 粉圓 2.1**（`jf-openhuninn-2.1.ttf`，[justfont/open-huninn-font](https://github.com/justfont/open-huninn-font)，`SIL Open Font License 1.1`），發行時將隨附原始 OFL-1.1 授權全文與署名。

> 註：`u6se-decompiled`、`u6md-decompiled`、`ultima-ja` 目前僅列為本機 `REFERENCE_ONLY` 研究參考，未納入本專案原始碼或發行物。
