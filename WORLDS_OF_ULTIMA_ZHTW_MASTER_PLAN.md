# Worlds of Ultima 繁體中文化 Master Plan

> **版本：v1.0｜2026-11-20｜狀態：READY FOR AGENT — P0/P1 ONLY**  
> **目標作品：Worlds of Ultima: The Savage Empire（創世紀外傳：蠻荒帝國，SE）與 Worlds of Ultima: Martian Dreams（創世紀外傳：火星歷險，MD）**  
> 建議專案名稱（暫定）：`Worlds-of-Ultima-for-zh`；本文不要求建立或推送遠端 Repository。  
> 執行環境：Windows 10/11 x64 優先，Python 3、Git、Visual Studio/C++、既有 DOSBox-X MCP Debugger；可視需求採 WSL2 或原版 DOS 工具鏈。  
> 本計畫為技術執行規格，不是實作完成證明。所有外部專案的宣稱、可用性及相容性均須本地驗證。

---

## 0. 給 AI Agent 的首要指令

1. 先完整閱讀本文件；檢查目前工作區、既有 `AGENTS.md`、Git 狀態、使用者本機提供的合法遊戲檔與工具，保留現有工作，不覆寫使用者檔案。
2. **先執行 P0（環境／原版基線／授權）與 P1（文字路徑、最小技術驗證及選型）。** 完成報告後再依第 8 節選型門檻進入 P2；若尚有關鍵阻塞，不得自行假設成功或進行大規模翻譯。
3. 本專案不是 ScummVM 相容性修復專案，也不是重製整套遊戲。優先保留原版 DOS 引擎，使原版遊戲事件、碰撞、操作、戰鬥、任務與存讀檔照常運作。
4. 使用兩款新反編譯成果作為研究參考，配合日文化補丁的公開成果與現有 DOSBox-X MCP Debugger。不要重新從零逆向已知模組，也不要假設未經證實的符號、位址、API 或授權。
5. 自第一個中文 PoC 即以 **獨立高解析度中文字層** 為目標。不先製作低解析中文版再重做。兩款遊戲都要提早有實機畫面；不得只在桌面測試程式展示文字。
6. **禁止長時間等待式燒機測試**：採明確事件觸發、可重現存檔、有限步數與有界追蹤；逾時就輸出診斷，不得用長時間靜置當成主要驗收。
7. 無權處置的內容不應公開散布：原版遊戲、反編譯程式碼、第三方補丁、編譯器、手冊、字型等遵循第 4 節。可讀不代表可再授權。不要上傳遊戲資料或含原版大量文本的轉存檔。
8. 保持每一階段可重現、可回退。提交前先跑相關測試；不自動 `git push`、不改使用者其他專案、不改系統全域環境。

## 1. 專案目標與非目標

### 1.1 最終目標

- SE、MD 均有可公開發行的繁體中文化補丁／啟動方案，使用者自行提供合法 GOG DOS 遊戲。
- 維持原版遊戲的可玩性、任務邏輯與存檔格式；不以替換成未完成的引擎作為主要發行方式。
- NPC 對話、人物名稱、物品／裝備介面、察看及物品說明（以原版各作實際存在的功能為準）、系統訊息、戰鬥、開場、角色建立、書信／文獻及結局等可見文本全面納入翻譯清單。圖像內嵌文字獨立列冊。
- 兩作共用翻譯管理、Unicode 字型與排版、顯示層、測試工具；各作的資源解析和執行期轉接器分離。
- 可切換原文模式、快速停用補丁；未命中譯文或不支援版本時安全回退。原遊戲安裝目錄唯讀使用、工作副本與存檔分離。
- 以台灣既有《創世紀》譯名為系列術語基礎，但外傳時代、地名、人名和角色語氣獨立校訂。

### 1.2 非目標

- 不重製地圖、美術、音樂、戰鬥系統或修改遊戲難度。
- 不強制把原版遷移到 32/64-bit 原生引擎；不把 ScummVM 補齊全部外傳功能當成本專案前置工作。
- 不承諾支援所有磁片、EGA、Tandy 或舊版 EXE；先以 GOG DOS VGA 版為基準。
- 不要求原版不存在的物品 tooltip、額外 UI 或新功能；額外便利功能另案規劃。
- 不將日文譯文轉成中文作為主要翻譯來源；以合法持有的英文原版為基礎。

## 2. 現有證據與限制（2026-11-20）

### 2.1 上游與固定參考版本

| 代號 | 專案／連結 | 固定參考 | 角色 |
|---|---|---|---|
| SE-DEC | [KarlClinckspoor/u6se-decompiled](https://github.com/KarlClinckspoor/u6se-decompiled) | `d53afb00591c086836a6abbeeb065d0c17ad276f`（2026-11-13） | DOS C/ASM 反編譯、原始行為與符號、對話匯出 |
| MD-DEC | [KarlClinckspoor/u6md-decompiled](https://github.com/KarlClinckspoor/u6md-decompiled) | `a2d268301ecd165cf22c39eef87df64bb957ae67`（2026-11-16） | DOS C/ASM 反編譯、VROOMM overlays、事件與對話 |
| JA | [higesho/ultima-ja](https://github.com/higesho/ultima-ja) | `8e4381c484d460e5b877a7cf96a91e95fdce01da`；[SE v1.1](https://github.com/higesho/ultima-ja/releases/tag/savage-v1.1)、[MD v1.1](https://github.com/higesho/ultima-ja/releases/tag/martian-v1.1)（2026-11-09） | DOS 東亞文字補丁參考；並非已確認可重用原始碼 |
| U6-CHT | [wicanr2/u6-cht](https://github.com/wicanr2/u6-cht) | `95a5c6249cb1ceb530f8518d22d4beff06f1fce5`；[v2.0](https://github.com/wicanr2/u6-cht/releases/tag/v2.0) | 16×16 原生中文 overlay、翻譯查詢模式、術語規範 |
| PU6E | [Shin-Aska/pu6e-reloaded](https://github.com/Shin-Aska/pu6e-reloaded) | `0bc3af2aac7abf96d2d6aa8d866153578bbbb7e1`（2026-09-19） | 遊戲資料、物件、地圖、NPC、書籍研究工具 |
| MCP | [pmanyeh/DOSBox-X-MCP-Debugger](https://github.com/pmanyeh/DOSBox-X-MCP-Debugger) | `c12b3e5a040bfcbf71666e19a0e82907799ab17c`（2026-09-30） | 原版實機追蹤、breakpoint、frame capture、輸入注入 |
| NUVIE | [nuvie/nuvie](https://github.com/nuvie/nuvie)、[scummvm/scummvm](https://github.com/scummvm/scummvm) | P0 記錄實際查閱 commit；無須為此建置全套 ScummVM | 補充格式、事件、對話、資源研究 |
| U6-DEC | [ergonomy-joe/u6-decompiled](https://github.com/ergonomy-joe/u6-decompiled) | P0 記錄實際查閱 commit | 共同引擎歷史及符號參照 |

以上固定版本為已查到的參考快照，**不要求使用者的既有 MCP 專案降版**；以現有可工作的本機版本優先，另記錄其 commit、dirty state、DOSBox-X submodule revision、build flags。不要不經驗證追蹤最新 main。

### 2.2 反編譯專案的重要成果

- SE-DEC README 宣稱 `SAVAGE.EXE`（開場／角色建立／結局）與 `GAME.EXE` 可逐位元組重建，`INSTALL.EXE` 尚未開始；主程式 53 個模組。`tools/se/dialogue_export.py` 可匯出 `TALK.LZC`，README 記載 68 個 script entries（不是 68 位 NPC，有共用腳本）。
- MD-DEC README 宣稱 `MARTIAN.EXE` 與 `GAME.EXE` 完成逐位元組重建；主程式共 77 模組，含 17 個 Borland VROOMM overlays，launcher 72 模組。`tools/md/dialogue_export.py` 可匯出 `TALK.LZC`。
- MD 的 `GAME.EXE` overlay 絕對不能當作常駐程式碼；同一 RAM 位址可能載入不同模組，必須取得 overlay ID、載入區段／世代、符號和 runtime 指紋，而非硬編固定 CS:IP。
- SE 與 MD 共同主程式候選：`SRC/console.c`、`SRC/talk.c`、`SRC/talkdr.c`、`SRC/status.c`、`SRC/objcmd.c`、`SRC/object.c`、`SRC/gfx.c`。SE 有 `SRC/msgs.c`，MD 有 `SRC/MSGS.ASM`、`SRC/objtype.c`、`SRC/use*.c` 等。launcher 分別為 `SRC_S/` 與 `SRC_M/`，可能有不同低階 `TXT*` 文字路徑。`CON_printf`、`TALK_talkTo`、`TalkDriver` 等為已見名稱，**僅為候選，不代表已驗證 hook**。
- 反編譯專案缺少明確可用的公開授權聲明（目前查閱範圍內），先當研究參考；原遊戲及反編譯內容的權利仍需另行確認。

### 2.3 日文化專案

- 兩作 v1.1 為 GOG DOS 版補丁；公開說明顯示啟動器／COM、翻譯補丁、首次產生 LZJ 資源與可選 8/12 點字型，Windows 端亦有視窗和字型設定。
- 參考 [SE 說明](https://higesho.github.io/ultima-ja/savage/index.html) 與 [MD 說明](https://higesho.github.io/ultima-ja/martian/index.html)。原版 ROM／EXE 不被覆寫是作者宣稱，實測時比對雜湊。
- 公開 repo 不是已確認含 DOS 補丁完整原始碼的專案；第一步只研究獨立工作副本的檔案清單、啟動方式、資源讀取、實機顯示行為。不可把 DLL 名稱推定為某種確切渲染架構，不可直接換 font 就宣稱支援繁中。
- 不依賴日文補丁成為最終發行的必要元件。若作者提供授權及來源，再評估 reuse；否則只參考可觀察行為。不要執行未知宿主 DLL 在日常主機上；先做靜態清單與雜湊檢查，若需執行採隔離 VM、離線環境、合法來源。

### 2.4 u6-cht 與 ScummVM 的限制

- u6-cht v2.0 有 640×400 persistent overlay、原生 16×16 bitmap、dirty region invalidation、中文字寬與換行；原版 C/ASM DOS 遊戲無法直接套用 ScummVM C++ patch，但可學習其設計。
- 查閱公開 patch 發現引用 `cht_translate.cpp/h` 而未見這兩個檔案實作，不能保證 fresh clone 可重建。U6 的 `initU6()`、WOU 的 `initWOUSystemFont()` 與 cutscene font 分支不同；不直接套用 U6 patch。
- ScummVM/Nuvie 的兩作完整通關與事件相容性尚未證實。Reddit [討論串](https://www.reddit.com/r/Ultima/comments/1h5syz3/ultima_savage_empire_and_martian_dreams/) 的穿牆、事件等回報屬待重現的社群證據，不直接當成最新版本確定缺陷。
- MCP README 在固定參考版本宣告 51 個通用工具及 guest frame/composited frame 等功能，但歷史 Phase 5C 正式 bounded-agent acceptance 為 NOT PASS；須以實際 capability probe 為準，不把它當成產品已全部驗證的依據。

## 3. 架構與技術原則

### 3.1 建議架構（先以 A 路線驗證）

```mermaid
flowchart TD
    O[合法 GOG 原版 DOS 資料及 EXE] --> E[原版 DOS 遊戲邏輯／DOSBox-X]
    E --> V[原有 VGA 遊戲畫面]
    E --> A[SE / MD 專屬語意文字轉接器]
    A --> R{版本與翻譯鍵驗證}
    R -->|不命中／不相容| F[完整原版繪製與互動]
    R -->|命中| L[共用 Unicode 翻譯解析與排版]
    L --> C[高解析 CJK layer]
    V --> P[最終合成畫面]
    F --> V
    C --> P
    T[本地原文抽取 + 已校訂繁中資料] --> L
    Q[原版／中譯雙軌測試] --> E
    Q --> P
```

原版遊戲維持控制權；顯示轉接器只處理已驗證的顯示事件。流程圖的「原版繪製」指未命中時原實作照常執行，不是再執行一次繪製或重複呼叫原遊戲邏輯。Semantic hook 若不可行，使用 B 路線的 guest marker，仍維持同一套 runtime interface。

### 3.2 核心接口（概念規格；P1 選型後定稿）

`TextEvent` 包含 schema version、game_id、build_id、executable_role、screen_epoch、surface_id、context（NPC／script entry／opcode offset／物品 ID／UI 元件／場景、視實際可用）、完整英文原文或原始 bytes、原始控制 token、logical rect、style/color、line/page lifecycle、序號。

- `GameAdapter`：SE／MD 各自實作，識別 EXE、語意位置、字串格式、overlay 與 UI 座標。未知版本禁止套用位址。
- `TranslationResolver`：UTF-8 內容提供穩定識別；以 game/context/source fingerprint/matching raw bytes 為主；不能將相同英文但不同語境的句子粗暴合併。候選匹配失敗保留英文；允許顯示端 fallback，禁止改 quest state。
- `TokenParser`：在語意層保留 `$P`、`#K`、`*`、`@word` 及各遊戲實際控制碼、換行、顏色、動態欄位等。不能假設 SE 與 MD opcode 相同；不可讓中文 bytes 再進入原版 VM 當 opcode。
- `LayoutEngine`：中文字寬、混排、禁則、行／頁與 clipping；不要把 Big5 byte 長度當成字元寬。以實際 box 的 logical bounds 量測，不靠硬編每句位置。分頁發生在顯示端，不得吞掉或重複送出原版 replay/continue 所需按鍵。
- `TextCompositor`：保留原版低解析 VGA 畫面，使用 host-side persistent CJK layer；支援清除、重繪、視窗 resize、aspect correction、cursor、遮擋與 dirty region。只遮掩已匹配的原字區域，不能遮掉底圖、原生 UI、指標或其他尚未翻譯區域。
- `Capture/Evidence`：使用實際合成 frame 證明中文字體，不得用事後圖片後製或外部 mock 當作實機驗收。

### 3.3 高解析規格

- 原版 logical framebuffer 通常為 320×200 VGA（逐場景確認）；不改遊戲內部解析度、滑鼠座標與地圖繪圖邏輯。
- **PoC 最低基準：640×400 native output／真正 16×16 glyph（不是放大低解析 glyph）；目標 1280×800 或等比例視窗／32×32 glyph 可選。** 若採常見 4:3 aspect correction，則原版畫面及 CJK layer 必須使用同一 transform。字高、行距按面板實際容量調整，不能要求每處都固定 16/32 px。
- 選一套有明確再散布權的繁中字型（例如 Noto Sans CJK TC 的 OFL 版本，實際確認字型檔及授權），使用 FreeType 或現有可用且合規的 Unicode renderer。避免為了照搬 Big5 造成缺字或 opcode 衝突。PoC 必須包含繁中複雜筆畫、標點、英文及數字。
- 優先 host UTF-8／Unicode，guest 側維持原版英文及 bytecode；若 B 路線需傳送 guest ID 或編碼，使用獨立有版本的協議，不把 Big5/UTF-8 直接灌入原版腳本。若需 guest 字型備案，須另行驗證編碼、記憶體與版面，不自動降級為最終方案。
- 字層與原圖同一合成輸出，可被實機 frame capture 看見。不可依賴外部透明桌面視窗當作正式方案（除非另經選型、驗收）。

### 3.4 對話輸入相容性

- 保留原版英文命令及 keyword（包含縮寫、大小寫等原版規則）。譯文顯示關鍵字時提供可辨識的英文／中文對照或清單。第一版可讓玩家選中文提示但送原版英文 token；不可把中文鍵入本身列為 PoC 阻塞。
- 玩家輸入與 NPC 劇情腳本是不同資料。控制碼、角色替代變數、條件分支、quest flag、動態數字、姓名與性別皆需保真。
- 對跨語系遊戲行為比較，採相同初始存檔、明確操作序列和關鍵狀態；允許顯示差異及合理時間/RNG 差異，不允許因補丁修改任務判定。

## 4. 授權、資產與分發邊界（硬性 gate）

| 內容 | 使用原則 |
|---|---|
| GOG 原版 EXE、資源、原英文抽取、存檔、截圖、舊手冊 | 使用者合法取得，本機隔離。不要提交完整原始資料、原文 corpus；公開截圖及文本節錄須另核權利。測試 fixtures 優先人工合成。 |
| SE-DEC/MD-DEC | 目前未確認明確授權；不直接複製、vendoring、公開 fork 衍生修改或重新授權；獨立實作前先記錄研究與來源。若要以其程式碼重建後發行，需作者授權及原權利人／適用法規評估。 |
| higesho 日文化 | 先分析公開說明及本地合規測試；不直接散布其 ZIP、DLL、COM、資源或譯文。確認授權才可 reuse。 |
| u6-cht | 公開 LICENSE 區分 GPL v3+ 引擎 patch、MIT tools、CC BY-SA 4.0 譯文與 CC BY 4.0 文件；字型另有授權。查核實際被移植部分及上游相容性。保留署名／相同授權要求；不假設作者能授權原遊戲英文。 |
| DOSBox-X / MCP / ScummVM / PU6E | 核對各 repo `LICENSE`、依賴、連結與衍生分發條件。尤其 GPL 衍生二進位及對應原始碼義務。 |
| Turbo C++、MASM 等 legacy 工具 | 使用合法持有版本，不將歷史工具視為自由軟體；不以取得不明來源工具作為必過門檻。 |

P0 要產生 `docs/THIRD_PARTY_REGISTER.md`（來源、revision、授權、允許用途、禁止用途、決策）、`NOTICE.md` 草稿、`docs/ASSET_POLICY.md`、`.gitignore` 與 git tracked 檔案檢查器。若授權未定，標 `REFERENCE_ONLY`，不阻塞獨立 runtime PoC，但阻塞複製第三方程式及公開發行。補丁最終仍需檢查原始文本／衍生作品權利；非商業並不自動免除義務。

## 5. Repository 與本地目錄建議

```text
Worlds-of-Ultima-for-zh/
  AGENTS.md                      # 取本計畫第 0 節規則，保留既有內容
  WORLDS_OF_ULTIMA_ZHTW_MASTER_PLAN.md
  README.md
  .gitignore
  config/                        # 範本、game profiles、固定版本與 hash 白名單
  docs/
    THIRD_PARTY_REGISTER.md
    ASSET_POLICY.md
    STATUS.md
    decisions/                  # ADR，選型／技術限制／回退
    phases/                     # P0, P1, ... 報告
    hooks/                      # 自行驗證的語意／ABI／位址圖與證據摘要
    translation/                # 風格指南、流程規格
  tools/                         # 獨立撰寫的 CLI、抽取、驗證、打包
  runtime/
    common/                     # resolver、token、layout、compositor
    adapters/se/
    adapters/md/
    dosboxx/                    # 可公開自有 patch 或 bridge（授權通過後）
  translations/
    common/                     # 經許可共用詞庫、原創規範
    se/                         # own translation IDs + zh（公開政策通過後）
    md/
  tests/                        # 自創 synthetic fixtures、測試清單、比較器
  upstream/                     # gitignored；只供本地研究，個別 clone
  local/                        # gitignored；game-original, work-copy, legacy-tools
  private/                      # gitignored；原文 dump、第三方工具輸出、手冊
  evidence/                     # gitignored；錄影、截圖、記憶體資料、logs
  build/                        # gitignored；中間檔
  dist/                         # gitignored；發行輸出，經審核才公開
```

不得把 `upstream/` 內的 repo 自動加入主 repo submodule 或複製其內容。使用者若另有放置位置，以本機設定檔／環境變數調整，不能硬編私人絕對路徑。所有指令與輸出使用 PowerShell 及 Python 可重現；如使用 WSL2，明列跨 Windows 路徑轉換方式。

## 6. 執行階段與驗收

### P0 — 機具、版本、原版基線與授權

**目標：兩作原版可執行、可檢查、可重現，明確劃分研究與可發行程式碼。**

工作：

1. 建立／檢查工作目錄、Git 及 ignore 設計。只 clone 可讀的上游到 `upstream/`；逐一 checkout 表 2.1 固定 revision，記錄來源 URL、實際 commit、日期、read-only／授權標記。既有 MCP 先查現況，不必重新 clone。
2. 使用者提供合法 GOG SE/MD，建立原版唯讀目錄與遊戲工作副本；記錄 EXE（`SAVAGE.EXE`、`MARTIAN.EXE`、各自 `GAME.EXE`）與關鍵資源 SHA-256、size、版本、DOS config。保存原版 hash manifest 私本，禁止把原遊戲檔放 Git。
3. 以普通 DOSBox 或 DOSBox-X（原版、不加中文）啟動兩作；分別確認開場、角色建立、進主遊戲、對話、物件察看／裝備、碰撞、1 例關鍵物件互動、存讀檔。以可重現短流程為主，記錄版本與畫面。若使用原 DOSBox 與 DOSBox-X，須記錄兩者的配置差異。
4. 安裝或沿用現有 MCP，讀 `AGENT_GUIDE.md`，驗證 server tool inventory、啟動／連線、status、breakpoint、read_memory、disassemble、輸入與 guest/composite frame capture 能力。只用可用、經查證的操作；不要捏造 API。將實驗限定在測試程序與合法遊戲副本。
5. 靜態查閱兩反編譯專案的 README、`SRC/DECOMP.md`、launcher 的 DECOMP、`docs/MAP.md`、`docs/MECHANICS.md`、`docs/FINDINGS.md`、`modules.txt` 與 exporter。記錄對話與 UI 候選 symbol；不要直接採信 comment。
6. 若已有合法 legacy 工具，使用獨立工作副本復現 upstream parity：SE `tools/se/setup.py`、`sebuild.py --target savage/game`；MD `tools/md/setup.py`、`mdbuild.py --target martian/game`，分別執行 `secheck.py`/`mdcheck.py`。依各版本 README 指定參數、依賴與 host OS，自行適配 Windows/WSL2；不可憑空補缺工具。輸出 SHA-1（對照作者）與 SHA-256／byte compare。
7. 若 legacy toolchain 缺失／授權不明，標記 `PARITY_BUILD_NOT_RUN`，允許 A 路線繼續，以原 EXE 實機追蹤驗證符號；不能聲稱已復現重建。初步比對日文化補丁 ZIP manifest（本機 SHA-256、license、檔名、設定），若安全且獲授權再隔離試跑。

已知 upstream 參考值（非本地實測）：

| EXE | SHA-1（作者文件） | 其他 |
|---|---|---|
| SE GAME.EXE | `8d6c103d12fbe93d4fc4f4f74ccecbe571bca1a9` | 3,240 relocations，53 模組 |
| MD MARTIAN.EXE | `5e0e77776cdfe1222254ae4663c9f252a2271780` | 118,480 bytes；72 模組 |
| MD GAME.EXE | `6b6b91fd6291d6d4d7b91615e5b6333c3e2b68a8` | 341,712 bytes；3,202 relocations；含 17 overlays |
| SE SAVAGE.EXE | 由固定 commit 文件及本地合法 EXE 擷取 | 不臆測 hash |

交付：`docs/phases/P0_REPORT.md`、`docs/THIRD_PARTY_REGISTER.md`、本地 baseline manifest、各作 smoke test 流程及實機證據摘要、`docs/hook_candidates.md`、`docs/STATUS.md`。

**P0 Gate：** 兩作可在原版 DOS 執行並完成上述最小場景；確定 MCP 或可替代的原生 debugger 可提供必要 runtime evidence；版本清楚；資產保護已設置。任一遊戲檔缺失即標 BLOCKED，另一作可先驗證但不得宣稱雙作完成。legacy parity build 不強制阻塞 A，對 B 的重建方式則必須另確認。

### P1 — 對話資料與 runtime 文字路徑研究（先 SE，立即驗 MD）

**目標：以最少逆向定位語意級文字，在原版執行中取得可靠的文字、context 與重繪訊號；選擇發行底座。**

1. 只讀執行上游 exporter（授權允許的本地研究）於合法遊戲資料副本，檢查 `-d`、`--check` 等各作實際支援參數；比較 static script walk 數量、分支、控制 token、重用 scripts、異常 opcode、NPC mapping。不可從公開 repo 直接複製完整 `dialogue.json` 當作公開素材。產生本地 canonical corpus、統計、異常列表、少量自創 fixture。
2. SE `GAME.EXE`：以 `talkdr.c`、`talk.c`、`console.c` 對照模組及原始 EXE，優先定位 script 文字解碼／格式化後完整輸出與最終字元繪製路徑。`CON_printf` 可能含多種輸出及格式碼，不宜直接對 format string 做整句翻譯或攔截所有字元。
3. MD `GAME.EXE`：在相同概念下定位對話與 `CON_printf` 等對應函式。取得 VROOMM overlay load/evict lifecycle、stub 對應、實際 resident／overlay 位址證據。至少測試兩次卸載及重新載入的場景（用確定事件觸發，不等待）。
4. 記錄每作至少三句實際 NPC 對話、2 個動態 token／值的實例、1 個物件名稱與 1 則察看／描述或同等原版訊息；對話含長句或跨行。分析 keyword 輸入是否與輸出共用 buffer。不得以低階字元拼接當最終方案，除非測試證明可穩定重組行／上下文。
5. 對每個候選 hook 提供 evidence：原版 exe hash、role、mapping strategy、指令簽名、關鍵 register/stack/segments、字串 bytes、資料長度與生命週期、來源 context、至少兩次重現、原則上的 register/flag 保存。記錄實際 CS:IP（不是通用地址）、MD overlay identity/generation。實機執行只做必要觀測，先 read-only。
6. 追蹤文字區域的繪製、清除、scroll、page、開啟／關閉 inventory、滑鼠指標遮擋與重繪；確認能否定位精確區域，是否有背景 restoration。對每種輸出分類：可 hook、需獨立處理、未標定。
7. 導入獨立寫的 `TextEvent` log-only adapter（如果 MCP 可直接觀測，先走外部研究程式，不必先修改 emulator core）。同一事件能穩定記錄 full message、非遞迴、無明顯遊戲行為改變。原版文字照常顯示。
8. 測試可控的 host overlay API 或現有 runtime tail composition 機制；可先用獨立 synthetic glyph smoke（僅基礎驗證）證明最終 composited frame 有高解析輸出。不假設 MCP capture 等同於已有文字 compositor，也不直接依賴 MCP 作正式執行期 RPC。
9. 比較 A/B/C 路線，填寫第 8 節選型矩陣、每作證據與風險。P1 必須給出可操作的 ADR 與最小施工步驟，不執行完整翻譯。

交付：`docs/phases/P1_REPORT.md`、`docs/hooks/SE_TEXT_PATH.md`、`docs/hooks/MD_TEXT_PATH.md`、`docs/decisions/ADR-001-runtime-route.md`、local export 統計、log-only adapter/測試（若授權允許）、baseline comparison。

**P1 Gate：** 每作至少一條可重現的語意文字路徑與對話資料抽取證據、文字區域/生命週期與版本辨識方案、MD overlay handling 證據；A 或 B 至少有可驗證 PoC 路徑，未證明者標 BLOCKED。不要以 GUI OCR、截圖手工合成或只印 console log 判定中文化完成。

### P2 — 兩作高解析繁中 PoC（最高開發優先）

**目標：盡快看到有意義、較大量的繁中 PoC，不只顯示一行「你好世界」。**

P2A 共用核心：

- 建立最小 UTF-8 詞條庫、font cache、layout、translation gate、persistent overlay 和 invalidation；單元測試 malformed UTF-8／未知 key／missing glyph／字寬／標點／混排／頁面生命週期。
- 確定 untranslated 原版路徑完整保留。只在整段譯文與 layout 均有效、渲染已準備時 commit replacement；失敗則原英文照常繪製。不能先抹除英文再因渲染失敗留白。
- 先做 layout 的 screen logical/native transform；驗證 2× 與 4×（或實際可用的兩種視窗大小）、aspect、游標與遮擋。中文模式與英文模式可切換（若即時切換不安全，允許重啟切換，並明示）。

P2B 蠻荒帝國 SE：

- 以 2–3 位可達 NPC、至少 12 條完整對話（含互動式 keyword、分支、長句）、至少 10 個不同物件／裝備名稱及 3 則察看／文字說明、至少 10 條常用 UI／系統訊息作 PoC。可用起始村落／初期存檔；具體 NPC/物件 ID 由 P1 evidence 決定。
- 物品／裝備欄、察看或原版已有的等效訊息要是真實遊戲情境；若原遊戲沒有獨立描述框，改驗 Look/物品用途訊息，不能宣稱新增原有功能。
- 額外驗證至少一段開場或角色建立文字；若 launcher 路徑尚未完成，列入 P4，不能無證標 PASS。P2 的最低通過需主遊戲三情境全部達成。

P2C 火星歷險 MD：

- 同一個 common core，按 MD 實際語意轉接器完成相同量級及三情境。優先初期 NPC 對話與物件操作、艙門或另一個可重現的任務／機關事件，以及至少兩次對話／use overlays 切換。
- 若 MD 資料中某類項目不存在，以原版等效情境替代，說明理由；不能用 SE 截圖代替 MD 證據。
- 完成至少一個 MD 專屬動態訊息的模板處理，避免只移植 SE 的靜態字串。

**實機 PoC 截圖最小驗收清單（每作至少 6 張）：**

| ID | 畫面 | 必備證據 |
|---|---|---|
| C1 | 與 NPC 實際對話 | 多句連續中文、可辨識 keyword、NPC context |
| C2 | 長段對話／分頁 | 上下行無重疊，原版互動繼續 |
| C3 | 物品及裝備／隊伍欄 | 多個繁中名稱、狀態不被遮蔽 |
| C4 | Look／物品說明 | 中文敘述、正確物品／動態值 |
| C5 | 重繪測試 | 切換面板、scroll／mouse 後不殘影 |
| C6 | 放大顯示＋回退 | 同一場景 native glyph 細節、英文安全回退；可用 2 張前後比較 |

額外：開場或角色建立截圖（若已完成）；至少一組 guest frame + composited frame 對照檢查字層為真實高解析輸出，並標出 logical rect/scale（報告註記即可，禁止修改證據原圖）。保存前後原始畫面、短操作序列、commit、配置與 runtime log，畫面私本，公開前檢查權利。每作手動覆核一個長段落和一個裝備操作。

**P2 Gate：** 兩作均有上述真實三情境；中文 render 一般不觸及原版 VM 及保存狀態；至少原版 event/碰撞／物品／存讀檔 smoke 對照 PASS；沒有明顯破圖、English/Chinese 疊字、殘影、游標錯位或卡死。允許未完成取樣之外文本與 launcher，但必須逐項列出。若使用 provisional 16×16 PoC，只能說明實際輸出，不能宣稱已完成 32×32 全面 UI。

交付：`docs/phases/P2_REPORT.md`、`docs/phases/P2_SHOWCASE_INDEX.md`、每作 evidence 及可重現命令、prototype 與測試、下一階段 checklist。**P2 完成後交人類看實際畫面，再擴大到 P3。**

### P3 — 全文本盤點與翻譯系統

**目標：建立可重複匯出、翻譯、驗證與打包，而非反覆手動找文字。**

- 清冊涵蓋對話 `TALK.LZC`、共享 script、NPC 名稱、物件名稱／描述、地圖／地名、原始 EXE 內 UI/message strings、開場文本、cutscene、書信與書籍、結局、圖像內嵌字。確認每作實際檔名與格式；不能套用 U6 的 `CONVERSE.A`、`BOOK.DAT` 假設。
- 各作 parser 分離；保留 raw bytes、resource member ID／script ID／offset、控制 token、原版編碼、來源 EXE hash、抽取器版本、動態參數與未知 opcode 清單。不對未知 opcode 自動跳過當作成功。來源資料留 `private/`。
- 建立穩定的 context-aware ID 與 fingerprint，不以人工排序或譯文當身分。例（純合成示例）：`se:dialogue:script-000:node-001`、`md:ui:inventory:label-001`；真正 ID 由資源格式與 byte offset 定義。
- 建議私有 canonical schema：`id`, `game`, `kind`, `source_locator`, `source_sha256`, `source_raw_hash`, `source_text`（本地）、`tokens`, `context`, `zh_tw`, `status`, `reviewer`, `notes`, `revision`。公開包只含必要 ID/hash/譯文/必要 token metadata；不要暴露整段英文，hash 本身不是授權證明。
- 翻譯狀態：`UNTRANSLATED`→`DRAFT`→`REVIEWED`→`VERIFIED_IN_GAME`；`BLOCKED`（上下文／格式未明）、`EXCLUDED`（有證據的非顯示文本）。統計分母按已確認可顯示的 unique entries，另示 runtime coverage 與待發現 dynamic entries，不把重用 entries 當成全覆蓋。
- 專案自建 CLI（以下命令是期望介面，尚未存在）：`python -m tools.wou extract --game se`、`... lint --game all`、`... build --game all`、`... report --game all`。P3 實作 CLI help、error codes、輸出與 fixtures；如另採名稱，文件同步。
- 翻譯驗證：控制 token 丟失／多出、未解析 placeholders、超長／截斷、無 glyph、混用簡體、重複 key、hash collision／原文 drift、非法控制字元、意外原文漏翻、來源不明與版面超界。必要 token 順序依原版語意，不盲目強制字面位置；有錯不得發行。
- 導入 [u6-cht CONTEXT](https://github.com/wicanr2/u6-cht/blob/main/CONTEXT.md) 與 `dumps/glossary.json` 的權威來源概念；共同角色 Avatar 應優先對照「聖者」等台灣既有譯名，若系列詞庫與外傳台灣手冊衝突由人類裁決。術語來源標級；建立 SE 部族／恐龍／工具詞庫與 MD 維多利亞時代人物／科學術語庫。不要套用 U6 的「汝／卿」到所有外傳角色。
- 將譯文單獨打包；修改譯文不應重編 emulator。建立 versioned manifest、資料檔完整性校驗與原文 fallback。測試不同 game pack 不會串用、未命中可安全回退。

**P3 Gate：** 全類型 inventory table 及 coverage baseline；兩作 dialogue extractor 可重複且差異可解釋；lint/build/report 路徑具單元測試；權威詞庫可追溯；未知類別或未解 opcode 不被靜默忽略。交付 `P3_REPORT.md`、schema、CLI、coverage/exception report、詞庫與翻譯指南。

### P4 — 正式翻譯與兩作專屬功能

- 優先 SE 推進完整翻譯，MD 可平行分批進行，但共用核心變更需對兩作回歸。先 NPC＋物品＋UI 主體，再劇情與次要文本；每批先校訂後打包。
- 補全兩作分別 launcher 與 cutscene 路徑。確認 `SAVAGE.EXE` / `MARTIAN.EXE` 到 `GAME.EXE` 的 session 切換、font/control code、開場與角色名輸入、結尾。不要將 main GAME hook 誤認為覆蓋 launcher。
- SE：以原版機制為準驗部族對話、材料與物件組合、任務事件、戰鬥及終局。MD：以原版機制為準驗夢境、機械開關／艙門、use 複合動作、任務狀態、文獻及結局；overlay identity 不得串用。
- 為動態訊息、書籍、狹小 UI、圖片文字各建立適當顯示路徑；圖像文字可採獨立 overlay 或合規 patch，圖像處理不阻塞主遊戲文字先驗收，但必須標記 release scope。
- 翻譯未完成的範圍、已知不能翻譯的圖像、未命中的 runtime 記錄透明列出。採樣不代替對全量 corpus 的格式與詞彙驗證。

**P4 Gate：** release scope 中可顯示文本 100% reviewed、所有控制碼與必要 glyph 通過；每個劇情文字類別都有實機驗證，且未知／未完成項目有清單及處置。不能宣稱全面中文化若大類缺失。交付每作 coverage、翻譯版本、主線關鍵情境報告。

### P5 — 正確性、回歸、完整通關與發行

- 以有界事件測試覆蓋原版／繁中相同行為：碰撞、防止穿牆、NPC keyword 及拒絕條件、quest flag、容器／裝備、戰鬥、物件／機關、區域切換、存讀檔、原版 EXE 切換、MD overlay 載入卸載、開場至結局。
- 先用可重現存檔／場景做短回歸，最後每作至少一次以繁中版本從新遊戲到結局的實際 playthrough 或經完整狀態可串聯、證明所有必要關卡的人工驗證；對正式「可通關」宣告優先完整 playthrough，存檔跳躍不得冒充連續通關。若缺完整通關則發為 beta，明確標未驗證。
- 比較補丁開關後存檔相容、原版可讀；若原始遊戲時間/RNG 造成二進位不同，採語意狀態比較，不強求存檔每 byte 一致。記錄原版 bug 與中譯新增 bug 的差別。
- 確認 Win10/11 x64（實際可用環境；未測者標明）、視窗 resize、aspect、DPI、滑鼠、全螢幕、控制台、輸入。Steam Deck/Linux 為次要相容性候選，不讓它阻塞 Windows 首發，除非人類另定。
- 建立安裝、解除安裝、原文模式、支援版本 manifest、校驗錯誤時拒絕安裝、備份與復原；驗證 fresh install、無原版資料時清楚提示、更新保留存檔。只在隔離工作副本執行，release 不含原版 EXE 或遊戲資源、非合規第三方 binary。
- 發行前權利稽核、SBOM/NOTICE、GPL 對應 source/patch、字型授權與第三方致謝；產出可重現 build/publish instructions。Agent 不自動 push 或發布 release，需人類審核。

**P5 Gate：** 每作功能回歸、授權、安裝回退、範圍覆蓋、通關證據齊全；有任何阻斷主線／存檔破壞／嚴重顯示 bug 為 NO-GO。交付 `P5_REPORT.md`、release checklist、最終已知限制、版本包、本地驗收記錄。

## 7. 技術路線及決策門檻

### A — 主選：原版 EXE 不修改＋DOSBox-X 宿主側 semantic hook

- 以反編譯資料作定位輔助，用 MCP 在原版 EXE 定位與驗證。獨立開發 game-profile adapter 與 host Unicode overlay，不需要將舊 C/ASM 編譯器當最終依賴。
- 正式 hook 優先 emulator native integration（執行期可用的事件捕捉／可靠指令入口辨識），MCP 主要用於研發與驗收，不作每 frame 必需的外部 LLM/RPC。host 內部消息／原生 callback 要限長、檢查位址、避免阻塞 VM thread、避免遞迴、可停用。
- 真正語意行／段落辨識、抑制原英文繪製或重建底圖、原始 control flow、scroll/page/cursor 與 overlay lifetime 是難點，不能只 hook `CON_printf` 就算完成。
- **保留原版 EXE 磁碟 bytes，不代表 runtime 行為自然相同**；版本 guard、測試、英文 fallback、輸入保真仍必需。未知版本直接 disable，不允許猜測位址。

### B — 備選：最小 guest shim / marker + DOSBox-X 高解析 host overlay

- 當 A 無法穩定取得完整語意與文字區域時，採最小 guest instrumentation，提供清楚的文字事件、繪製區、原版 draw 保留/抑制策略。原版 EXE 只在本機工作副本，以可驗證 hash、可逆 patch 或獨立 loader 處理。
- 優先獨立撰寫最小 shim／binary patch；只有在 legacy toolchain、基線重建、第三方與原版權利均符合時才評估從反編譯原始碼修改並重編（B2）。原始 parity 用來確認基線，不要求已改版 binary 等於原版。
- guest→host 協議要能協商版本、capability、長度、序號、ACK/fallback、bounds，明確保存 register/FLAGS、DS/ES/SS:SP、calling convention、interrupt 安全與 ROM/OS 介面不衝突。先以 synthetic guest 程式測試，不任意劫持中斷或 I/O port；若 host 不支援時不得崩潰或吞原文。
- SE/MD 啟動 EXE／主 EXE profile 分離；MD 17 overlays、relocations、DGROUP、常駐與 transient buffer、16-bit stack/heap、EMS 限制都要專門測試。新增資料盡量放 host，不擴大 64 KiB guest data segment。
- 正式分發僅合規補丁／自有 shim／engine patch，使用者自行處理合法原版檔。不可直接發布重建或修改的原版 EXE。若授權無法釐清，B2 不可用於公開發行。

### C — 研究與最後備案：ScummVM/Nuvie

- 只作參考，必要時用相同基線短測 collisions / quests / save / main sequence。
- 除非兩作原版行為以及關鍵任務相容性獲充分證據，且 A/B 已被實際證明不可行，才提案改以 ScummVM 發行。是否接受重新實作整個引擎的工作量由人類決定。

### J — 日文化研究分支（不列獨立必要 runtime）

- 在可合法取得且安全隔離的情況下觀察 JA 的啟動流程、patch/LZJ 生成流程、資料格式、字型設定、英文 keyword 以及 save compatibility。
- 若可取得作者明確授權、完整必要 source 且功能經測試，再提交 J 作為 A/B 的可重用元件提議。無授權或僅有二進位，一律不依賴且不延誤獨立 PoC。

## 8. P1 選型 Gate（必填 ADR，不能用主觀打分掩蓋 blocker）

| 評估項 | A | B1 shim | B2 rebuild | C |
|---|---|---|---|---|
| 原版邏輯保留方式 | 原版 EXE，host 攔截 | 最小可逆 guest 變更 | 原始碼重建後改動 | 重新實作，需相容性證據 |
| 工具前置 | MCP/native bridge | patch + bridge | legacy parity + 許可 | ScummVM build |
| 獨立全文／context 捕獲 | P1 實測 | P1 實測 | P1 實測 | 可查 source，仍需實測 |
| 原文 draw/invalidation | 必須驗證 | 必須驗證 | 必須驗證 | 必須驗證 |
| 高解析合成 | PoC 證據 | PoC 證據 | PoC 證據 | PoC 證據 |
| MD overlay 安全 | 必須驗證 | 必須驗證 | 必須驗證 | 不適用 DOS overlay；仍需 MD 遊戲機制 |
| 授權可公開 | 獨立實作＋GPL 審核 | patch 法律審核 | 高風險，需單獨授權 | GPL 與其他授權審核 |

**決策規則：**

1. A 能取得兩作可靠語意 hook／context、可正確繪製或回退且原版行為一致，優先 A。
2. A 經明確的兩輪不同方法（如上游 symbol mapping 與實機完整字串追蹤）仍無法滿足，將具體失敗 evidence 寫入 ADR，轉 B1。不是以等待天數判定失敗。
3. B1 無法提供可靠事件或必要 guest 行為，要有合法 toolchain、未修改 baseline byte parity 與權利確認才能提出 B2；缺少任一項不得假設可直接重編發行。
4. A/B 可以不同作採不同 adapter／hook 術，但應共用 resolver、layout、compositor 與資料 schema；不必為了表面一致逼兩作同一路徑。
5. C 只有經充分驗證且人類同意才可取代 A/B。若均 BLOCKED，保留既有成果、列下一個最小可執行研究任務，停止大規模翻譯投入。
6. 選型以 evidence 的 PASS/FAIL/BLOCKED/NOT_RUN 為準，授權、原版行為、未知版本安全及可回退是硬條件，不能用總分補償。

## 9. 測試與自動化規範

### 9.1 測試層

- Unit：合成資料涵蓋控制碼、Unicode、key matching、bounds、glyph coverage、wrap、色彩、動態 template、層生命週期、invalid pack、錯誤 game id。
- Integration：用 synthetic guest／adapter fixture 驗證 event protocol、版本拒絕、host 不可用時英文字保留、overlay 清除、自有組件初始化和釋放。
- Live：原版合法副本，MCP/實機輸入、frame capture、必要時 state watch；記錄 exact save、game hash、EXE role、input receipt（可用時）、實際 observation、guest/composite frame。不可偽造輸出或以 screenshot 代替 gameplay 判斷。
- Differential：相同遊戲版本、可重現初始狀態、同序列操作、中文開關各走一次，比對關鍵語意結果。按需排除原本的隨機性、clock 差異，記錄排除理由。

### 9.2 最小回歸矩陣（兩作）

| ID | 測試 | 通過條件 |
|---|---|---|
| R01 | 無翻譯包／錯誤 EXE hash | 不 hook 未知位置，英文完整可用 |
| R02 | 翻譯命中／不命中／破損包 | 命中正確，不命中或失敗原文完整可用 |
| R03 | NPC 分支、keyword、動態 token | 與原版判定一致且顯示符合語意 |
| R04 | Look、inventory、equip/unequip | 原版物品/隊伍狀態不變異，中文不遮其他 UI |
| R05 | 碰撞、門／機關、任務事件 | 原版與中譯的關鍵狀態一致 |
| R06 | 戰鬥／訊息、區域切換 | 按需實測，context 不串用 |
| R07 | Scroll、page、clear、遮擋、游標 | 無殘字、閃爍、重疊、遺失背景，游標座標正確 |
| R08 | 2×、4× 或兩個實際視窗尺寸 | 原生 glyph、比例和輸入 coordinate alignment 正確 |
| R09 | Save/Load、退出後重入 | 原版與中譯存檔可互讀（實測並說明限制） |
| R10 | Launcher→GAME、結局 | EXE profile 正確切換，不沿用過時的 pointer/overlay |
| R11 | MD overlay load/evict/reload | hook 只作用於正確模組，每次載入仍可穩定捕捉 |
| R12 | 缺字、超長譯文、失效 host renderer | 可控提示或完整英文回退，不崩潰、不卡死 |
| R13 | 相同英文不同語境／不同 game pack | 不串譯、原文 fingerprint 不符回退 |
| R14 | 關閉翻譯或移除補丁 | 原版檔未變、存檔仍可用、英文正常 |

每個 phase 只跑有關新增與受影響的回歸；P5 才要求全矩陣。每次測試設定明確 steps/timeouts（如等待事件若超過 30 秒先檢查狀態並縮短重現，依原版實際開場動畫可調整）；禁止無界 continue/trace、自動長時間 idle 等候。短時效能量測只用明確動作序列與 frame-time 記錄（若可用），不能以長時間燒機替代真實回歸。

## 10. 里程碑順序與範圍管理

| 優先 | 里程碑 | 輸出 |
|---|---|---|
| M0 | P0 | 兩作原版基線、授權、工具 probe |
| M1 | P1 | 兩作語意路徑、對話抽取、ADR |
| M2 | P2A+B | SE 高解析 NPC＋物品／裝備＋察看 PoC |
| M3 | P2C | MD 使用共用核心達到同等 PoC（兩作交叉驗收） |
| M4 | P3 | 全部文本盤點、共用翻譯 pipeline |
| M5 | P4 | SE、MD 正式翻譯、launcher/cutscene、專屬互動 |
| M6 | P5 | 兩作完整回歸、通關、打包與發行審核 |

不要求 P0/P1 先重建完整引擎；不為開場字幕延誤主遊戲 PoC。SE 先導是建議的執行順序（其主 EXE 無 MD 的 17 個 VROOMM overlay 複雜性）；不要把 MD 拖到 SE 全翻譯才開始驗證。工時不做未經 P1 證明的精確承諾；P1 依 actual evidence 更新下一階段 effort、風險與尚需人類輸入。

## 11. Agent 報告、提交與人類驗收

每次階段結束更新 `docs/STATUS.md`，格式：

```yaml
phase: P0
status: PASS | PARTIAL | FAIL | BLOCKED | NOT_RUN
commit: <actual git sha or uncommitted>
upstream_revision_manifest: <actual local path>
SE: <per-game status>
MD: <per-game status>
verified_commands: []
artifacts: []
blockers: []
risks: []
next_phase: <exact next step>
```

報告應包含：目標、實際完成及未完成項、實際使用版本及 hash（可公開摘要）、已執行命令／exit code、測試案例逐項結果、runtime 證據位置、已知限制、決策與對下一階段影響。證據要可查驗，私有原文／原圖／memory dump 不進公開 Git。避免大段未確認的推論。

Commit 分小批：`chore(p0): ...`、`research(p1): ...`、`feat(p2): ...`、`test: ...`。已有使用者更動不納入自己的 commit；不清除既有檔案、不強制更新 submodule、不生成包含未授權內容的 Git commit。`git status`、tracked file audit 先於每次 commit。Agent 可以在本地 commit 乾淨的自有文件／程式，遠端 push/release 由人類確認。

### 11.1 人類必須審核的節點

- P0：若遊戲／工具缺失、授權未取得，請一次列出最小必要輸入，不要求重複提供已存在資料。
- P1：ADR（A/B 選型、不可逆修改、若需授權或替換底座）；在 P0/P1 完成後回報並等待下一階段執行指示，除非人類已明示可按 gate 自行進入 P2。
- P2：實際 SE/MD 三類中文畫面與重繪證據，人類確認視覺及互動才投入全量翻譯。
- P3/P4：權威詞庫／風格、翻譯 scope、原版外新增便利功能均需核可。
- P5：公開發行／對外發布，需人類確認權利、通關與已知問題。

## 12. 第一輪可直接交給 AI Agent 的命令文字

```text
請完整閱讀 WORLDS_OF_ULTIMA_ZHTW_MASTER_PLAN.md v1.0，並遵守現有 AGENTS.md。
本輪只執行 P0 與 P1，不要進行全面翻譯，也不要先把 ScummVM 當正式引擎。
優先保留合法 GOG DOS 原版遊戲及現有 DOSBox-X MCP Debugger。請先檢查現有工作區、
遊戲副本、MCP 工具與 git 狀態，不重新下載已有資源。依計畫查閱固定 revision 的
u6se-decompiled、u6md-decompiled、ultima-ja、u6-cht、pu6e-reloaded；未明確授權內容
只在 gitignored 目錄研究，不提交任何原始遊戲或第三方補丁。

P0：交付兩部外傳的原版可重現基線、工具 capability probe、授權清單與實機證據。
如 legacy 工具已合法備妥，可驗證 binary parity；缺失時標 NOT_RUN，繼續 A 路線研究。
P1：先 SE，再立刻 MD，使用反編譯符號和實機 MCP 訊號找出 NPC 對話完整文字輸出、
物品/察看字串、畫面區域與重繪生命週期；MD 必須確認 VROOMM overlay identity 和再載入。
匯出本地 TALK.LZC 統計及控制碼，建立初步 log-only adapter／證據；不編造位址、
不以讀到原始碼或能啟動遊戲當作成功。以 A 原版 EXE + host-side hook 為首選，
必要時依 ADR 門檻切 B，不要先花時間修復 ScummVM。

不要執行長時間等待式燒機測試；以實際操作、有限 trace、save fixture 和畫面證據驗證。
本輪交付 docs/phases/P0_REPORT.md、P1_REPORT.md、docs/hooks/SE_TEXT_PATH.md、
MD_TEXT_PATH.md、docs/decisions/ADR-001-runtime-route.md 以及 docs/STATUS.md。
逐項列 PASS/FAIL/BLOCKED/NOT_RUN；若無法完成，說明最小阻塞及仍可進行的研究。
完成 P0/P1 後停止，提交一份具體的 P2 高解析繁中 PoC 實作建議及驗收步驟，
等待我確認下一階段。不要 git push，不要發布 release。
```

## 13. 參考閱讀索引（以固定 commit 為準）

- SE：[README](https://github.com/KarlClinckspoor/u6se-decompiled/blob/d53afb00591c086836a6abbeeb065d0c17ad276f/README.md)、[GAME.EXE DECOMP](https://github.com/KarlClinckspoor/u6se-decompiled/blob/d53afb00591c086836a6abbeeb065d0c17ad276f/SRC/DECOMP.md)、[console.c](https://github.com/KarlClinckspoor/u6se-decompiled/blob/d53afb00591c086836a6abbeeb065d0c17ad276f/SRC/console.c)、[dialogue_export.py](https://github.com/KarlClinckspoor/u6se-decompiled/blob/d53afb00591c086836a6abbeeb065d0c17ad276f/tools/se/dialogue_export.py)。
- MD：[README](https://github.com/KarlClinckspoor/u6md-decompiled/blob/a2d268301ecd165cf22c39eef87df64bb957ae67/README.md)、[GAME.EXE DECOMP](https://github.com/KarlClinckspoor/u6md-decompiled/blob/a2d268301ecd165cf22c39eef87df64bb957ae67/SRC/DECOMP.md)、[console.c](https://github.com/KarlClinckspoor/u6md-decompiled/blob/a2d268301ecd165cf22c39eef87df64bb957ae67/SRC/console.c)、[dialogue_export.py](https://github.com/KarlClinckspoor/u6md-decompiled/blob/a2d268301ecd165cf22c39eef87df64bb957ae67/tools/md/dialogue_export.py)。
- JA：[README](https://github.com/higesho/ultima-ja/blob/8e4381c484d460e5b877a7cf96a91e95fdce01da/README.md)、[SE Release](https://github.com/higesho/ultima-ja/releases/tag/savage-v1.1)、[MD Release](https://github.com/higesho/ultima-ja/releases/tag/martian-v1.1)。
- U6-CHT：[16×16 overlay](https://github.com/wicanr2/u6-cht/blob/95a5c6249cb1ceb530f8518d22d4beff06f1fce5/docs/phase3-cjk-native-16x16.md)、[patch](https://github.com/wicanr2/u6-cht/blob/95a5c6249cb1ceb530f8518d22d4beff06f1fce5/patches/scummvm-u6cht.patch)、[LICENSE](https://github.com/wicanr2/u6-cht/blob/95a5c6249cb1ceb530f8518d22d4beff06f1fce5/LICENSE)。
- PU6E：[README](https://github.com/Shin-Aska/pu6e-reloaded/blob/0bc3af2aac7abf96d2d6aa8d866153578bbbb7e1/README.md)。
- MCP：[README](https://github.com/pmanyeh/DOSBox-X-MCP-Debugger/blob/c12b3e5a040bfcbf71666e19a0e82907799ab17c/README.md)、[AGENT_GUIDE](https://github.com/pmanyeh/DOSBox-X-MCP-Debugger/blob/c12b3e5a040bfcbf71666e19a0e82907799ab17c/AGENT_GUIDE.md)。

---

**核心決策：保留原版遊戲、共用繁中字層、以反編譯及實機證據縮短研究，先完成兩作有意義的中文 PoC，再擴大翻譯。**
