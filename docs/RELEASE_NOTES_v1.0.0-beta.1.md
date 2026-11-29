# Worlds of Ultima 繁體中文化 `v1.0.0-beta.1`（Windows ＋ macOS 開箱即玩公開測試版）

本版本為 GOG 原版 DOS 經典《創世紀外傳》雙作提供**高解析度繁體中文（zh-TW）**與現代化鍵鼠／手把體驗，且對原版遊戲執行檔維持 **0 位元組修改**、存檔與原版英文及 Windows／macOS 跨平台 **100% 互通**。

- **《創世紀外傳：洪荒帝國》（The Savage Empire, SE）**：可顯示文本覆蓋率 **100.0%（3,676 / 3,676）**
- **《創世紀外傳 2：火星之旅》（Martian Dreams, MD）**：可顯示文本覆蓋率 **100.0%（5,491 / 5,491，含全 31 本書籍與 6 段過場）**

---

## 下載對應版本（開箱即玩）

下方 Assets 已內附編譯完成的繁中宿主 `dosbox-x` 與 SIL OFL 1.1 開源「jf open 粉圓 2.1」字型，請依作業系統下載對應壓縮包：

| 作業系統 | 下載檔名 | 解壓根目錄啟動入口 |
|---|---|---|
| **Windows 10 / 11 (x64)** | `Worlds-of-Ultima-zhTW-v1.0.0-beta.1-win64.zip` | `開始遊玩_創世紀外傳繁中版.bat` |
| **macOS Apple Silicon (M1–M4, arm64)** | `Worlds-of-Ultima-zhTW-v1.0.0-beta.1-macos-arm64.zip` | `開始遊玩_創世紀外傳繁中版.command` |

> 本發布包**不包含**任何 GOG 原版遊戲檔案；兩部原版遊戲皆可在 GOG.com **官方免費領取**：
> - 《洪荒帝國》：[GOG 免費下載頁面](https://www.gog.com/en/game/worlds_of_ultima_the_savage_empire)
> - 《火星之旅》：[GOG 免費下載頁面](https://www.gog.com/en/game/ultima_worlds_of_adventure_2_martian_dreams)

---

## Windows 10 / 11 (x64) 安裝與啟動

1. 前往上方 GOG 頁面免費領取並安裝原版遊戲。
2. 下載並解壓縮 **`Worlds-of-Ultima-zhTW-v1.0.0-beta.1-win64.zip`**。
3. 選擇以下任一種方式啟動（皆在獨立隔離副本 `local\play\{se,md}` 執行，**絕不修改 GOG 原版資料夾**）：
   - **方式 A — 圖形化啟動器（推薦，需 Python 3）**：雙擊解壓縮根資料夾中的 **`開始遊玩_創世紀外傳繁中版.bat`**，點選遊戲「設定」指定 GOG 資料夾，並自由調整畫面倍率與各項現代化功能開關。
   - **方式 B — 免裝 Python 直接啟動（僅需 Windows 內建 PowerShell）**：
     - 若 GOG 裝在預設路徑（`C:\GOG Games\...`），直接雙擊 `scripts\play_se_zhtw.bat` 或 `scripts\play_md_zhtw.bat`。
     - 若裝在其他磁碟機，先將 `config\local.example.json` 複製為 `config\local.json` 並填入 GOG 資料夾路徑，再雙擊上述 `.bat`。

---

## macOS Apple Silicon (M1–M4, arm64) 安裝與啟動

> 已內建獨立封裝的 arm64 原生 SDL2 `dosbox-x` 與所有相依 `.dylib`，一般遊玩**無需安裝 Homebrew**。

1. **準備 GOG 原版遊戲資料夾（取得 `SAVAGE/` 與 `MARTIAN/`）**：
   - **方法 A（Mac 直接解壓 GOG `.exe`，推薦）**：
     ```bash
     brew install innoextract
     innoextract setup_the_savage_empire_*.exe -d "$HOME/GOG Games/The Savage Empire"
     innoextract setup_martian_dreams_*.exe -d "$HOME/GOG Games/Martian Dreams"
     ```
   - **方法 B**：從 Windows PC 直接複製已安裝好的 `The Savage Empire`（含 `SAVAGE/`）與 `Martian Dreams`（含 `MARTIAN/`）資料夾到 Mac（例如 `~/GOG Games/`）。
2. **解壓並解除首次 Gatekeeper 隔離檢疫**：
   下載解壓 **`Worlds-of-Ultima-zhTW-v1.0.0-beta.1-macos-arm64.zip`** 後，於終端機進入解壓資料夾執行一次：
   ```bash
   xattr -cr .
   ```
3. **雙擊啟動**：
   - 雙擊根資料夾的 **`開始遊玩_創世紀外傳繁中版.command`**（有 Python/Tk 會開圖形化啟動頁；未安裝 Python/Tk 會自動進入終端機互動選單，輸入 `1` 或 `2` 即可直接開玩）。
   - 或直接雙擊 `scripts/play_se_zhtw.command`／`scripts/play_md_zhtw.command`。

---

## 本版重點特色（雙平台功能完全同步）

### 高解析繁體中文與原版相容
- **2×（640×400）～ 5×（1600×1000）** FreeType 向量高解析繁中字層，完整保留原版像素美術與視窗結構。
- 參照 1990／1991 台灣官方手冊與權威詞庫統一專有名詞，並支援 MD 開場 6 張金色默片字幕卡與高解析繁中主選單。
- 內建 **智慧對話系統**：點擊紅字關鍵詞（含防拷題答案）、底部線索話題列、512 行對話歷史滾輪回看；預設停用系統中文輸入法避免攔截快捷鍵（遊戲內純英文輸入或點擊紅字；於啟動器取消停用輸入法亦可啟用中文關鍵詞轉譯）。

### 現代化 RPG 便利系統（均可在啟動器獨立開啟／關閉）
- **Ultima VII 現代滑鼠＋浮動選單**：右鍵移動、左鍵／`E` 鍵彈出互動選單、雙擊交談／開門／裝備、左鍵拖曳與自動走近（可一鍵切回 1990 經典滑鼠）。
- **原生手把完整支援（Windows XInput ＋ macOS SDL2 GameController）**：隨插即玩 Xbox、PS4 / PS5 DualSense、Switch Pro 等控制器，從主選單、創角（`LB` 一鍵填預設名稱）、探索、對話、休息提示到戰鬥瞄準全程可免鍵鼠遊玩，右搖桿提供備用虛擬游標與紀錄捲動。
- **武器／防具／保暖／彈藥即時檢視**：懸停提示框、背包管理視窗（`I`）、容器視窗即時顯示原版傷害、射程、防禦 AC、MD 保暖度與背包剩餘彈藥數；隊伍狀態視窗（`P`）同步彙整攻防與保暖總值。
- **一鍵真實消耗治療（`H` / 手把 `RT`）**：自動為最殘血隊員消耗隊伍背包中的真實醫療物資（SE 消耗布條、MD 消耗含氧氣瓶）。
- **完整進階介面**：雙窗格背包／裝備／夥伴交換（`I`，支援巢狀背包展開）、隊伍總覽與戰鬥 AI 切換（`P`）、戰爭迷霧互動探索地圖（`Tab`）、冒險日誌（`J`）、戰鬥血條與跳字、遠程瞄準自動鎖定、`Esc` 整合選單與 6+2 多槽存檔管理。

---

## 常用快捷鍵與手把速查

| 功能 | 鍵盤 / 滑鼠 | 手把（Xbox / PS） |
|---|---|---|
| 移動／原地轉向 | 方向鍵 / 小鍵盤 1–9 / 右鍵按住 | 左搖桿 / 十字鍵 |
| 正前方互動選單 | `E` / 左鍵單擊物件 | `A` / `✕` |
| 待機跳過一回合／取消 | `Space` / `Esc` / 右鍵 | `B` / `○` |
| 攻擊（自動鎖定最近敵人） | `A`（瞄準中 `Q`/`[`/`]` 切目標） | `X` / `□`（瞄準中 `LB`/`RB` 切目標） |
| 背包／裝備／夥伴交換 | `I` | `Y` / `△` |
| 全隊狀態／屬性／戰鬥 AI | `P` | `RB` / `R1` |
| 戰鬥模式開關 | `B` | `LB` / `L1` |
| 紮營休息 | `R` | `LT` / `L2` |
| 一鍵快速治療 | `H` | `RT` / `R2` |
| 戰爭迷霧探索地圖 | `Tab` | `Back` / `Share` |
| 冒險日誌 | `J` | `Start` → 冒險日誌 |
| 系統總選單／即時設定／操作說明 | `Esc` | `Start` / `Options` |
| 循環切右上區塊／備用虛擬游標 | `O` / 滑鼠 | `L3` / 右搖桿＋`R3` |

---

## 已知狀態與回報

- 本版本為 **`beta.1`**，兩作文本覆蓋率已達 100.0%，但從頭到尾全支線人工潤稿仍在進行中；如遇翻譯語氣、錯字、畫面排版或操作建議，歡迎至 [GitHub Issues](https://github.com/pmanyeh/Worlds-of-Ultima-for-zh/issues) 回報並附上截圖。
- 支援 **Windows 10 / 11 (x64)** 與 **macOS Apple Silicon (M1–M4, arm64)**；舊款 Intel Mac 或 Linux 玩家可利用壓縮包內 `runtime/dosboxx/` 補丁從原始碼自行建置。

## 授權聲明

- 本專案之繁體中文翻譯包、工具腳本與補丁均為獨立創作，絕不含任何原版遊戲資產；*Ultima* 與 *Worlds of Ultima* 為 Electronic Arts Inc. 之註冊商標。
- 隨附之已修補 `dosbox-x` 執行檔依 **GPL-2.0** 授權散布，完整授權書見 `dosbox-x/COPYING`，對應補丁原始碼隨附於 `runtime/dosboxx/`。
- 隨附之「jf open 粉圓 2.1」（`fonts/jf-openhuninn-2.1.ttf`）依 **SIL Open Font License 1.1** 授權散布，完整授權書見 `fonts/OFL-1.1-jf-openhuninn.txt`。
- 詳見 `NOTICE.md` 與壓縮包內 `SHA256SUMS.txt`。
