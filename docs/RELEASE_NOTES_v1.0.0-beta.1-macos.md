# Worlds of Ultima 繁體中文化 `v1.0.0-beta.1`（macOS Apple Silicon 開箱即玩公開測試版）

本版本為 **macOS（Apple Silicon M1 / M2 / M3 / M4）** 原生編譯之開箱即玩測試版，為 GOG 原版 DOS 經典《創世紀外傳》雙作提供**高解析度繁體中文（zh-TW）**與現代化鍵鼠／手把體驗，且對原版遊戲執行檔維持 **0 位元組修改**、存檔與原版英文／Windows 版 **100% 互通**。

> 如需 Windows PC 版，請前往獨立的 Windows 發布頁：[`v1.0.0-beta.1-win64`](https://github.com/pmanyeh/Worlds-of-Ultima-for-zh/releases/tag/v1.0.0-beta.1-win64)。

- **《創世紀外傳：洪荒帝國》（The Savage Empire, SE）**：可顯示文本覆蓋率 **100.0%（3,676 / 3,676）**
- **《創世紀外傳 2：火星之旅》（Martian Dreams, MD）**：可顯示文本覆蓋率 **100.0%（5,491 / 5,491，含全 31 本書籍與 6 段過場）**

---

## 安裝與啟動（macOS 開箱即玩）

> 本發布包**不包含**任何 GOG 原版遊戲檔案；兩部原版遊戲皆可在 GOG.com **官方免費領取**：
> - 《洪荒帝國》：[GOG 免費下載頁面](https://www.gog.com/en/game/worlds_of_ultima_the_savage_empire)
> - 《火星之旅》：[GOG 免費下載頁面](https://www.gog.com/en/game/ultima_worlds_of_adventure_2_martian_dreams)

### 步驟 1：取得 GOG 原版遊戲資料夾
GOG 提供的原版離線安裝檔為 Windows `.exe` 格式；在 macOS 上可用以下任一種方式取得 `SAVAGE/` 與 `MARTIAN/` 資料夾：
- **方法 A（macOS 直接解壓，推薦）**：使用 Homebrew 安裝 `innoextract` 後解壓 GOG 離線安裝檔：
  ```bash
  brew install innoextract
  innoextract setup_the_savage_empire_*.exe -d "$HOME/GOG Games/The Savage Empire"
  innoextract setup_martian_dreams_*.exe -d "$HOME/GOG Games/Martian Dreams"
  ```
- **方法 B**：從 Windows PC 直接複製已安裝好的 `The Savage Empire`（內含 `SAVAGE/`）與 `Martian Dreams`（內含 `MARTIAN/`）資料夾到 Mac（例如 `~/GOG Games/`）。

### 步驟 2：解壓並解除 macOS 首次隔離檢疫（Gatekeeper）
1. 下載並解壓縮 **`Worlds-of-Ultima-zhTW-v1.0.0-beta.1-macos-arm64.zip`**（已內附獨立打包好的 arm64 SDL2 DOSBox-X 繁中宿主、所有依賴 `.dylib`、以及開源「jf open 粉圓 2.1」字型，**無需安裝 Homebrew 即可直接執行**）。
2. 由於本測試版未購買 Apple 付費開發者公證憑證，請在終端機（Terminal）進入解壓縮後的資料夾，執行一次解除隔離旗標：
   ```bash
   xattr -cr .
   ```

### 步驟 3：啟動遊戲（兩種方式任選）
- **方式 A — 根資料夾直接雙擊（推薦）**：雙擊解壓縮根資料夾中的 **`開始遊玩_創世紀外傳繁中版.command`**：
  - 若系統已有含 Tkinter 的 Python 3（如 `brew install python-tk` 或官網安裝版 Python），會自動開啟與 Windows 版相同的**圖形化啟動器與設定頁**。
  - 若尚未安裝 Python/Tk，也會自動顯示**終端機互動選單**，輸入 `1` 或 `2` 即可直接開玩！
- **方式 B — 直接啟動單款遊戲**：雙擊 `scripts/play_se_zhtw.command`（洪荒帝國）或 `scripts/play_md_zhtw.command`（火星之旅）。若 GOG 資料夾不在 `~/GOG Games/`，請將 `config/local.example.json` 複製為 `config/local.json` 並填入路徑。

---

## 本版重點特色（與 Windows 版功能完全同步）

- **2×（640×400）～ 5×（1600×1000）** FreeType 向量高解析繁中字層，完整保留原版像素美術與 MD 金色默片過場字幕卡。
- **原生 SDL2 `GameController` 搖桿支援**：隨插即玩 Xbox、PS4 / PS5 DualSense、Switch Pro 等 macOS 支援手把（藍牙或 USB 皆可），從主選單、創角（`LB` 一鍵填預設名稱）、探索、對話、休息提示到戰鬥瞄準全程可免鍵鼠遊玩。
- **完整現代化 RPG 便利系統（皆可在啟動器／`config/user_settings.json` 開關）**：
  - Ultima VII 現代滑鼠＋浮動互動選單（可切回 1990 經典滑鼠）
  - 武器／防具／保暖／彈藥即時屬性檢視（懸停提示、背包 `I`、容器、隊伍狀態 `P`）
  - 一鍵真實消耗治療（`H` / 手把 `RT`，SE 消耗布條、MD 消耗含氧氣瓶）
  - 雙窗格背包與巢狀容器、隊伍狀態與戰鬥 AI、戰爭迷霧探索地圖（`Tab`）、冒險日誌（`J`）、戰鬥血條與跳字、`Esc` 整合選單與 6+2 多槽存檔管理
- **智慧對話系統**：點擊紅字關鍵詞（含防拷題）、底部線索話題列、512 行對話歷史滾輪回看；預設停用系統中文輸入法避免攔截快捷鍵（遊戲內僅輸入英文或點擊紅字；於啟動器取消停用輸入法亦可啟用中文關鍵詞轉譯）。

---

## 常用快捷鍵與手把速查

| 功能 | 鍵盤 | 手把（SDL2 GameController） |
|---|---|---|
| 移動／原地轉向 | 方向鍵 / 小鍵盤 1–9 | 左搖桿 / 十字鍵 |
| 正前方互動選單 | `E` | `A` / `✕` |
| 待機跳過一回合 | `Space` | `B` / `○` |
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

- 本版本為 **`beta.1` macOS Apple Silicon（arm64）** 公開測試版（由 GitHub Actions `macos-15` 原生建置）。歡迎 Mac 玩家回報實機畫面、手把、輸入法或翻譯潤稿建議至 [GitHub Issues](https://github.com/pmanyeh/Worlds-of-Ultima-for-zh/issues)！
- 若您使用舊款 **Intel Mac（x86_64）**，亦可利用壓縮包內的 `runtime/dosboxx/` 補丁從原始碼自行建置，或於 Issues 留言回報需求。

## 授權聲明

- 本專案之繁體中文翻譯包、工具腳本與補丁均為獨立創作，絕不含任何原版遊戲資產；*Ultima* 與 *Worlds of Ultima* 為 Electronic Arts Inc. 之註冊商標。
- 隨附之已修補 `dosbox-x` 執行檔依 **GPL-2.0** 授權散布，完整授權書見 `dosbox-x/COPYING`，對應補丁原始碼隨附於 `runtime/dosboxx/`。
- 隨附之「jf open 粉圓 2.1」（`fonts/jf-openhuninn-2.1.ttf`）依 **SIL Open Font License 1.1** 授權散布，完整授權書見 `fonts/OFL-1.1-jf-openhuninn.txt`。
- 詳見 `NOTICE.md` 與壓縮包內 `SHA256SUMS.txt`。
