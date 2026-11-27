# Worlds of Ultima 繁體中文化專案 — 換機與跨階段交接文件（Handoff）

> **更新日期**：2026-11-27  
> **版本階段**：`P5 (v1.0.0-beta.1)` — 持續實機通關測試與細節打磨中  
> **最新 Commit**：`8c22f74`（工作樹乾淨；修補版 `dosbox-x.exe` 已同步編譯至最新）  
> **架構原則（已鎖定 Route A）**：GOG 原版 4 支 DOS 執行檔（`SAVAGE.EXE`、`SE/GAME.EXE`、`MARTIAN.EXE`、`MD/GAME.EXE`）**0 位元組修改**，完全透過已修補之 DOSBox-X 原生語意掛鉤（`runtime/dosboxx/wou_zh_dosbox.cpp`）與 FreeType 高解析度字層合成顯示。

---

## 1. 目前已完成項目摘要

### A. 現代化 Ultima VII 風格滑鼠操作（`control_scheme=u7`，SE／MD 共用，預設啟用）
- **右鍵（RMB）**：地圖移動；當處於目標選取或指令等待狀態時直接取消（`Esc`）。
- **左鍵單擊（LMB）**：於地圖與右側裝備／背包格位執行「察看（Look）」（220ms 判別視窗）；所有 UI 按鈕、頭像、隊伍列與紅色關鍵字維持 0ms 原生點擊。
- **左鍵雙擊**：
  - 地圖上智慧判定：友善活著的 NPC →「交談（Talk）」；門、物件、敵對生物 →「使用（Use）」（絕不自動觸發攻擊）。
  - 背包 4×4 格位智慧判定：食物／藥草／書籍／工具等非裝備且非容器物品 → 直接「使用（Use）」；武器、防具、容器與紙娃娃格位 → 原生裝備／卸下／開啟。
- **自動走近目標（`U7ActStage::AutoWalk`）**：非戰鬥狀態下雙擊或拾取／移動較遠目標時，自動走近再執行動作（附青色目標格框、卡住偵測、點擊或 `Esc` 即時取消）。
- **左鍵拖曳**：
  - 地圖 → 地圖：移動（Move）。
  - 地圖 → 主角格 `(5,5)` 或右側面板：拾取（Get）。
  - 地圖 → 夥伴（地圖上或已開啟之夥伴背包）：「交給夥伴」（暫切獨行模式 → 自動走近拾取 → 驗證還原 `SoloMember` 回隊伍模式；取消亦保證還原）。
  - 背包 → 地圖上夥伴：「交給夥伴（Move）」。
  - 夥伴或主角背包 → 地圖地面：「丟棄至此」（透過 HUD 丟棄鈕保留夥伴 `StatusMember` 目標）。
  - 背包內／背包間：整理移動（Move）。

### B. SE《洪荒帝國》實機打磨
- **翻譯與文本清理**：
  - 全面交叉驗證 `SE/TALK.LZC`、`OBJLIST` 與 `talk.c`/`gfx.c` 全部 68 名具名角色與 59 個部族隨機村民名，修正男性村民偏女性化譯名：`Kolia` → `科力亞`、`Filamai` → `費拉邁`、`Skefon` → `斯凱馮`、`Nimar` → `尼馬爾`、`Fiehn` → `費恩`。
  - 修復察看物品多出 `%d`、補譯 `To `／`Location: `／方向詞、消除英文冠詞（`a`/`an`/`the`/`some`）與搜尋列連接詞（`, ` → `、`、` and ` → `與`）。
- **右下角訊息框（Window 3）互動與提示**：
  - 補上數量詢問（`數量(Enter全選)：`）、休息詢問（`日出嗎？(Y/N)`、`日落嗎？(Y/N)`、`休息幾小時(1-9)？`）與存／讀／離（`儲存進度？(Y/N)`、`讀取進度？(Y/N)`、`離開遊戲？(Y/N)`）提示。
  - 新增 `CON_EchoChar` 即時數字與 Backspace 回顯及閃爍游標。
- **隊伍清單排版**：所有隊伍成員（含玩家自訂名稱）改為高解析字型統一靠左對齊，並與右側 HP 數字對齊同一水平列。
- **Window 1 滑鼠懸停無殘影（Commit `8c22f74`，SE／MD 共用修正）**：於 `CON_DrawCharCb` 抑制 `CON_printf` 無換行標籤（如 `RANGE`/`CMND`/`CLOSE`/`E:`/`I:`/`HP:`）延遲刷新至 VGA 的底層英文字元，並強化 `RestoreMouseCursorOverRect32()` 邊緣檢查，避免按鈕深色邊框誤判為游標本體而滲出舊英文字母頂部像素。

### C. MD《火星之旅》實機打磨
- **標題主選單高解析繁中覆層（`MDMENU.LZC`，Commit `a8d31ba` + `22f441c`）**：
  - 掛鉤 `LoadLzc("mdmenu.lzc", 0)` 與 `FadeOut()`（`0x05C5`），僅覆蓋內側英文文字區（`x=60..258`），**100% 保留原版金色維多利亞雕花括號與上下雙橫線**，顯示 `觀看開場動畫`、`建立新角色`、`繼續冒險`、`關於《火星之旅》`，支援鍵盤與滑鼠點擊及淡入零閃爍。
  - 修正中斷「關於《火星之旅》」製作人員字幕（`ScrollCredits()`）返回主選單時殘留舊字幕並遮斷中文選單的問題（載入 `mdmenu.lzc` 與場景切換時清空 `launcher_captions`）；另已由 `SRC_S/main.c` 確認 SE《洪荒帝國》無此問題。
- **Intro 開場 6 張金色默片字幕卡（`CREDITS.LZC[0..5]`）中文化**：
  - 掛鉤 `MARTIAN.EXE` 的 `LoadLzc`（`0x04FE:0x0197`），只覆蓋文字區純黑背景、完整保留復古棕褐相框插畫。
  - 自動載入系統復古襯線中文字型（Windows 依序探測 `%SystemRoot%\Fonts\NotoSerifTC-VF.ttf` 粗體 `wght=700` → `kaiu.ttf` → `mingliu.ttc`，無則回退主字型，亦可由環境變數 `WOU_ZH_TITLE_FONT` 指定），搭配暖金漸層＋深棕立體陰影。
  - 針對 `MARTIAN.EXE` 256 色掃描轉場（`0x0cb7:0x0001`）實作兩階段偵測：載入後第一幀即刻覆蓋顯示中文、下段動畫載入後自然退場。
- **佛洛伊德創角問答（`SCENETXT[5]`）修正**：
  - 修正 `PrintText` 換行寬度計算，長句正確折行置中不再超出右邊界。
  - 新增動態 `$P` 玩家名稱擷取與範本回填（完整覆蓋全部 7 句含 `$P` 台詞）。
  - 修正垂直區間清除邏輯：換句必先清除舊字幕防止中英重疊，同時保留 `y=160` 詢問姓名提問不被 `y=184` 黃色游標清除。
- **遊戲內介面修正**：
  - 黃銅拉桿中文標籤後加入 8 連通軟體游標還原，確保放大鏡／準星游標永遠浮在中文標籤最上層且不露底層英文字。
  - 隊伍清單人名（含玩家名稱）統一靠左對齊且與右側 HP 數字排在同一水平列；角色狀態／背包標題列精準置中。

### D. 統一啟動頁面、雙作獨立設定頁、密技開關與原版手冊權威校對（Commit `eb8ed14`..`22f441c`，全數已提交）
- **統一啟動器 GUI（`tools/wou_launcher.py` + `scripts/launch_wou_zhtw.bat`）**：
  - 參考《地下創世紀》繁中版黑金雙卡首頁風格，並排顯示《創世紀外傳：洪荒帝國》（SE）與《創世紀外傳 2：火星之旅》（MD），已修正高 DPI 下橫幅裁切與雙卡片等高對齊，顯示 SHA-256 驗證狀態、設定摘要與一鍵啟動（遊玩時自動隱藏、結束自動返回）。
  - **SE / MD 各自獨立設定頁**（持久化於 gitignored `config/user_settings.json` schema v2，向下相容 v1）：
    - 遊戲路徑瀏覽與即時 SHA-256 驗證、TTF/OTF/TTC 字型選擇＋**即時中文預覽**（MD 另含開場金色字幕卡字型）。
    - 語言模式（繁中／原版英文）、視窗倍率（2×–5×）、全螢幕、高解析 HUD 中文標籤開關。
    - 滑鼠模式（U7 現代／經典 1990）與細粒度功能開關：**滑鼠左鍵拖曳物件**（`WOU_ZH_U7_DRAG`）、**自動走近開門與互動**（`WOU_ZH_U7_AUTOWALK`）、**左鍵雙擊智慧交談／使用／裝備**（`WOU_ZH_U7_DBLCLICK`）、啟動自動關閉中文輸入法（`WOU_ZH_DISABLE_IME`）。
    - 略過官方主選單（`-DirectGame`）、啟動前自動備份存檔（`-BackupSaves`）、一鍵開啟存檔資料夾。
    - **密技與除錯（預設全部關閉）**：原版官方密技模式（`WOU_ZH_CHEAT_DEBUG_KEYS`，自動設 `TalkFlags[1] |= 0x40` 解鎖 `Alt+2xx` 與 SE 特里奧洛 `cheat` 選單）、全隊無敵（`WOU_ZH_CHEAT_GOD_MODE`）、穿牆模式（`WOU_ZH_CHEAT_NOCLIP`），並附該作專屬熱鍵速查表。
  - 已同步 `runtime/dosboxx/wou_zh_dosbox.cpp` 至 `build/dosbox-x-wou` 並以 MSBuild Release x64 重編 `dosbox-x.exe`（Exit 0）。
- **1990/1991 台灣軟體世界原版手冊權威校對**：
  - SE（`eb8ed14`）：`The Savage Empire` → **洪荒帝國**、`moonstone` → **月之石**（U6–U9 統一）、`Eodon` → **伊歐登**、`Dr. Rafkin` → **瑞弗金**、三大圖騰 → **海路茲 / 阿法茲 / 摩塔茲**；`Shaman` 維持「薩滿」。
  - MD（`87f02d2`）：`Martian Dreams` → **火星之旅**；歷史人物、天文地名與科幻核心詞維持現行 T3/T4 標準。
  - 舊譯名均已加入 `authority_glossary.json` 的 `avoid` 清單（防混用）與 `aliases_zh`（支援新舊中文輸入）。
- **腳本與單元測試**：
  - `scripts/play_wou_zhtw.ps1` 維持純 ASCII（CP950 安全），支援 v2 雙作獨立設定、新 U7 與密技環境變數、本機已驗證隔離工作副本離線啟動，並以 `[object]` + `ConvertTo-WouBool` 修正 PowerShell 5.1 `-File` 布林參數綁定（`1d4b964`）。
  - 新增 `tests/test_wou_launcher.py`；目前 Python 單元測試 **14 / 14 PASS**、C++ 核心測試 **6 / 6 PASS**、無頭啟動器測試與 `audit-tracked`（87 檔）全數通過。

---

## 2. 換新電腦後如何接續環境

### 必要前置準備（這些檔案在 `.gitignore` 中，不會隨 Git 同步）
1. **Clone 專案**：
   ```powershell
   git clone https://github.com/pmanyeh/Worlds-of-Ultima-for-zh.git
   cd Worlds-of-Ultima-for-zh
   ```
2. **準備未入版控的本機資產**：
   - GOG 原版 *The Savage Empire* 與 *Martian Dreams* 安裝目錄（**不修改原版任何檔案**）。
   - 繁體中文字型檔（建議 `jf-openhuninn-2.1.ttf`，SIL OFL 1.1；MD Intro 標題卡會自動選用 Windows 內建 `NotoSerifTC-VF.ttf`／`kaiu.ttf`／`mingliu.ttc`）。
   - 建立 `config/local.json`（複製 `config/local.example.json` 並填入新電腦實際路徑）：
     - `gog_se_dir`、`gog_md_dir`、`font_path`、`dosbox_x_exe`、`dosbox_x_python`（可選）。
   - （選用）複製 `config/user_settings.example.json` 為 `config/user_settings.json` 自訂視窗倍率、操作模式等。
   - （選用，延續進度）從舊電腦複製 `local/play/se/SAVAGE/SAVEGAME/` 與 `local/play/md/MARTIAN/SAVEGAME/`。
3. **取得或重編修補版 `dosbox-x.exe`**：
   - **最快方式**：直接從舊電腦複製 `build/dosbox-x-wou/bin/x64/Release/dosbox-x.exe`（與同目錄必要 DLL）到新電腦對應位置並在 `config/local.json` 設定 `dosbox_x_exe`。
   - **從原始碼重編**（需 Visual Studio 2022/2026 C++ Desktop 工具組 + DOSBox-X 原始碼樹置於 `build/dosbox-x-wou`）：
     1. 套用掛鉤補丁：`python runtime/dosboxx/apply_patch.py --dosbox-dir build/dosbox-x-wou`
     2. 若僅修改 `runtime/dosboxx/wou_zh_dosbox.cpp`，同步複製到 `build/dosbox-x-wou/src/misc/wou_zh_dosbox.cpp`（注意該處是複本，非符號連結）。
     3. 先確認無執行中的 `dosbox-x.exe`，再用 MSBuild 建置：
        ```powershell
        $msbuild = & "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -latest -requires Microsoft.Component.MSBuild -find "MSBuild\**\Bin\MSBuild.exe" | Select-Object -First 1
        & $msbuild "build\dosbox-x-wou\vs\dosbox-x.vcxproj" /p:Configuration=Release /p:Platform=x64 /p:PlatformToolset=v145 /p:BuildProjectReferences=false /m /v:minimal
        ```
        *(若新電腦為 VS 2022，將 `PlatformToolset` 改為 `v143` 即可。)*

### 常用建置與驗證指令
```powershell
# 1. 重建 SE / MD 翻譯包與 manifest.json（修改 translations/*.woupack 後執行，免重編 C++）
python -m tools.wou build --game all

# 2. 翻譯品質與字型缺字檢查（應為 0 errors）
python -m tools.wou lint --game all

# 3. 單元測試（Python 14/14 + C++ 6/6）
python -m unittest discover -s tests -v
.\build\test_wou_zh_core.exe

# 4. 受版控檔案邊界稽核（每次 commit 前必跑）
python tools/baseline_audit.py audit-tracked

# 5. 一鍵啟動實測（統一啟動頁與個別設定）
.\scripts\launch_wou_zhtw.bat
.\scripts\play_se_zhtw.bat
.\scripts\play_md_zhtw.bat
```

---

## 3. 下一步待驗證與待辦清單（新對話 Session 接續重點）

1. **驗證最新修正與啟動器體驗**：
   - 透過 `.\scripts\launch_wou_zhtw.bat` 啟動《火星之旅》（MD），確認點進「關於《火星之旅》」並中途按鍵返回後，中文主選單乾淨還原且無製作人員字幕殘留（`22f441c`）。
   - 實測各項新設定頁開關（特別是密技開關：官方 `Alt+2xx`／SE 特里奧洛 `cheat` 選單、全隊無敵、穿牆，以及 U7 拖曳／自動走近／雙擊開關）。
2. **繼續《火星之旅》（MD）與《洪荒帝國》（SE）實機連續通關測試**：
   - MD：Intro 6 張金色字幕卡零延遲效果、太空艙內對話、撬開艙門、裝備防寒衣物、氧氣／燃料操作、背包雙擊「使用」與拖曳交換、書籍閱讀（`MDTEXT.LZC`）、火星莓果心靈天賦圖示與左對齊隊伍清單是否重疊，以及夢境世界流程。
   - SE：確認啟動主選單「關於《洪荒帝國》」及遊戲內《洪荒帝國》／伊歐登／月之石／瑞弗金／海路茲／阿法茲／摩塔茲新譯名，並持續中後期任務與部族對話測試。
   - 記錄任何未翻 UI 字串、排版裁切、U7 滑鼠互動異常或名詞潤飾建議。
3. **可選翻譯微調（等待人類確認）**：
   - SE 具名／部族男性 NPC 偏柔字元候補：`Larrifin`（拉里芬，出現 32 次）、`Wamap`（瓦瑪普，11 次）、`Mawalan`（馬瓦蘭）— 目前維持原譯，待實玩決定是否微調。
4. **收尾與發版**：
   - 兩作實機測試穩定後，重新執行 `tools/p2_verify.py`、`tools/p2_regression_test.py`、`tools/package_release.py`（注意納入 `tools/wou_launcher.py` 與 `scripts/launch_wou_zhtw.bat`）更新正式版發佈封包與 `docs/RELEASE_CHECKLIST.md`。

---

## 4. 開發踩坑備忘（給下一位 Agent／開發者）
- **嚴守授權與路徑邊界**：不可在任何 Git 受版控檔案硬編私人絕對路徑，不可將 GOG 原版檔、私本存檔、截圖、反編譯碼（`upstream/`、`private/`、`local/`、`evidence/`、`build/`）提交入庫。
- **啟動腳本純 ASCII 與 `-File` 布林陷阱**：`scripts/play_wou_zhtw.ps1` 不可包含任何非 ASCII 字元（CP950 安全）；且 PowerShell 5.1 以 `-File` 由外部程式呼叫時一律傳入字串，因此布林開關必須宣告為 `[object]` 並經 `ConvertTo-WouBool` 轉換，不可改回 `[bool]`。
- **修改 `wou_zh_dosbox.cpp` 必同步**：受版控檔案位於 `runtime/dosboxx/wou_zh_dosbox.cpp`，建置前必須覆蓋複製到 `build/dosbox-x-wou/src/misc/wou_zh_dosbox.cpp`，且先確認無執行中的 `dosbox-x.exe`。
- **遊戲內存讀檔快捷鍵**：`Ctrl+S` 存檔、`Ctrl+R` 讀檔、`Ctrl+Q` / `Alt+X` 離開（原版單槽存檔，可用 DOSBox-X 選單 Save State 或啟動器 `-BackupSaves` 多槽備份）。
