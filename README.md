# Worlds of Ultima 繁體中文化專案 (`Worlds-of-Ultima-for-zh`)

本專案為 GOG 原版 DOS 經典名作 *Worlds of Ultima* 兩部外傳打造**高解析度繁體中文（zh-TW）**與現代化鍵鼠／手把體驗，支援 **Windows PC** 與 **macOS（Apple Silicon）** 雙平台開箱即玩：

| 作品 | 繁中可顯示文本覆蓋率 | 特色內容 |
|---|---|---|
| ***Worlds of Ultima: The Savage Empire***<br>《創世紀外傳：洪荒帝國》（**SE**） | **100.0%（3,676 / 3,676）** | 十一原始部族對話、道具、物件觀察、主選單與石雕 HUD 標籤 |
| ***Worlds of Ultima: Martian Dreams***<br>《創世紀外傳 2：火星之旅》（**MD**） | **100.0%（5,491 / 5,491）** | 歷史名流對話、全 31 本書籍、6 段默片金色字幕卡、黃銅拉桿直式中文 |

本專案採用 **Route A 架構（原版零修改）**：4 支 GOG 原版 DOS 執行檔（`SAVAGE.EXE`、`GAME.EXE`、`MARTIAN.EXE`、`GAME.EXE`）維持 **0 位元組修改**，完整保留原版事件、任務、碰撞、戰鬥、MD VROOMM 覆寫段與存讀檔相容性；所有繁中字層與現代化介面皆於 DOSBox-X 宿主側透過 FreeType 向量字型原生合成（**640×400 2× ～ 1600×1000 5×**）。

> **目前版本（`v1.0.0-beta.1`）**：兩作全部可顯示文本已達 100.0% 覆蓋，並通過語料自動化檢查、C++/Python 單元測試與雙作實機驗證；因從開場到結局的全支線人工潤稿仍在持續進行，目前標示為公開測試版。歡迎至 [GitHub Issues](https://github.com/pmanyeh/Worlds-of-Ultima-for-zh/issues) 回報翻譯潤稿或操作建議！

---

## 下載發布版本（Windows 與 macOS 分開發布）

請依您的作業系統前往 [GitHub Releases](https://github.com/pmanyeh/Worlds-of-Ultima-for-zh/releases) 下載對應的**開箱即玩壓縮包**（皆已內附編譯完成的 DOSBox-X 繁中宿主與 SIL OFL 1.1 開源「jf open 粉圓 2.1」字型）：

| 平台 | Release 標籤 | 下載檔名 | 根目錄啟動入口 |
|---|---|---|---|
| **Windows 10 / 11 (x64)** | [`v1.0.0-beta.1-win64`](https://github.com/pmanyeh/Worlds-of-Ultima-for-zh/releases/tag/v1.0.0-beta.1-win64) | `Worlds-of-Ultima-zhTW-v1.0.0-beta.1-win64.zip` | `開始遊玩_創世紀外傳繁中版.bat` |
| **macOS Apple Silicon (M1–M4, arm64)** | [`v1.0.0-beta.1-macos`](https://github.com/pmanyeh/Worlds-of-Ultima-for-zh/releases/tag/v1.0.0-beta.1-macos) | `Worlds-of-Ultima-zhTW-v1.0.0-beta.1-macos-arm64.zip` | `開始遊玩_創世紀外傳繁中版.command` |

---

## 第一步：免費取得 GOG 原版遊戲

本專案**不包含**、也**絕不修改**任何原版遊戲檔案。兩部《創世紀外傳》皆已在 GOG.com 官方提供**免費領取（Free）**：

- **《創世紀外傳：洪荒帝國》**：[GOG 官方免費下載頁（Worlds of Ultima: The Savage Empire）](https://www.gog.com/en/game/worlds_of_ultima_the_savage_empire)
- **《創世紀外傳 2：火星之旅》**：[GOG 官方免費下載頁（Ultima Worlds of Adventure 2: Martian Dreams）](https://www.gog.com/en/game/ultima_worlds_of_adventure_2_martian_dreams)

---

## 快速開始：Windows 10 / 11 (x64)

1. 前往上方 GOG 連結免費領取並安裝《洪荒帝國》與／或《火星之旅》。
2. 下載並解壓縮 **`Worlds-of-Ultima-zhTW-v1.0.0-beta.1-win64.zip`**。
3. 選擇以下任一種方式啟動（皆自動在隔離資料夾 `local\play\{se,md}` 執行，**絕不修改 GOG 原版資料夾**）：
   - **方式 A — 圖形化啟動器（推薦，需 Python 3）**：
     直接雙擊解壓縮根目錄的 [開始遊玩_創世紀外傳繁中版.bat](開始遊玩_創世紀外傳繁中版.bat)（或執行 `python tools/wou_launcher.py`）。可為 SE／MD 分別指定 GOG 路徑、即時預覽繁中字型、調整視窗倍率／全螢幕，並逐項開關所有現代化功能與原版密技。
   - **方式 B — 免裝 Python 直接啟動（僅需 Windows 內建 PowerShell）**：
     - 若 GOG 安裝在預設路徑（`C:\GOG Games\The Savage Empire`、`C:\GOG Games\Martian Dreams`），直接雙擊 [scripts/play_se_zhtw.bat](scripts/play_se_zhtw.bat) 或 [scripts/play_md_zhtw.bat](scripts/play_md_zhtw.bat) 即可遊玩。
     - 若安裝在其他磁碟機，先將 `config\local.example.json` 複製為 `config\local.json` 並填入 `gog_se_dir`／`gog_md_dir`，再雙擊上述 `.bat`。

<details>
<summary>Windows PowerShell 進階啟動參數範例（點擊展開）</summary>

```powershell
# 啟動 SE（預設 4x 1280x800 高解析 + 啟動自動切回英文輸入法 + 官方主選單）
.\scripts\play_wou_zhtw.ps1 -Game se

# 啟動 MD（可選 2x / 3x / 4x / 5x、全螢幕與啟動前自動備份存檔）
.\scripts\play_wou_zhtw.ps1 -Game md -Scale 4x -BackupSaves
.\scripts\play_wou_zhtw.ps1 -Game se -Fullscreen

# 跳過主選單直接進入上次存檔（GAME.EXE）
.\scripts\play_wou_zhtw.ps1 -Game se -DirectGame

# 原版英文回退模式（隨時切回純英文，存檔 100% 互通）
.\scripts\play_wou_zhtw.ps1 -Game se -Mode en
```

</details>

---

## 快速開始：macOS Apple Silicon (M1 / M2 / M3 / M4)

> macOS 開箱即玩包已內建獨立封裝的 arm64 SDL2 `dosbox-x` 與所有相依 `.dylib`、以及開源粉圓字型，**一般遊玩不需安裝 Homebrew**。

1. **準備 GOG 原版遊戲資料夾（取得 `SAVAGE/` 與 `MARTIAN/`）**：
   GOG 下載的離線安裝檔為 Windows `.exe` 格式，您可用以下任一方法取得資料夾：
   - **方法 A（在 Mac 上用 `innoextract` 直接解壓，推薦）**：
     ```bash
     brew install innoextract
     innoextract setup_the_savage_empire_*.exe -d "$HOME/GOG Games/The Savage Empire"
     innoextract setup_martian_dreams_*.exe -d "$HOME/GOG Games/Martian Dreams"
     ```
   - **方法 B**：直接從 Windows PC 複製已安裝好的 `The Savage Empire`（含 `SAVAGE/`）與 `Martian Dreams`（含 `MARTIAN/`）資料夾至 Mac 的 `~/GOG Games/`。
2. **解壓並解除首次 Gatekeeper 隔離檢疫**：
   下載並解壓 **`Worlds-of-Ultima-zhTW-v1.0.0-beta.1-macos-arm64.zip`**；因本開源測試版未購買 Apple 付費公證憑證，請在「終端機（Terminal）」進入解壓後的資料夾執行一次：
   ```bash
   xattr -cr .
   ```
3. **雙擊啟動遊玩**：
   - **方式 A — 根目錄入口（推薦）**：雙擊 [開始遊玩_創世紀外傳繁中版.command](開始遊玩_創世紀外傳繁中版.command)。
     - 若系統裝有含 Tkinter 的 Python 3（例如官網 Python 或 `brew install python-tk`），會自動開啟**圖形化啟動器與設定頁**。
     - 若未安裝 Python／Tk，會自動顯示**終端機互動選單**，輸入 `1`（洪荒帝國）或 `2`（火星之旅）即可直接啟動！
   - **方式 B — 直接啟動單款遊戲**：雙擊 [scripts/play_se_zhtw.command](scripts/play_se_zhtw.command) 或 [scripts/play_md_zhtw.command](scripts/play_md_zhtw.command)（若資料夾不在 `~/GOG Games/`，請將 `config/local.example.json` 複製為 `config/local.json` 填入路徑）。

<details>
<summary>macOS / POSIX Bash 進階啟動參數範例（點擊展開）</summary>

```bash
# 啟動 SE（預設 4x 1280x800 高解析）
bash scripts/play_wou_zhtw.sh --game se

# 啟動 MD 並指定全螢幕與啟動前自動備份存檔
bash scripts/play_wou_zhtw.sh --game md --fullscreen --backup-saves

# 若已安裝 innoextract，甚至可直接指向 GOG .exe 安裝檔自動解壓至隔離目錄
bash scripts/play_wou_zhtw.sh --game se --game-dir ~/Downloads/setup_the_savage_empire_2.0.0.10.exe

# 隨時切回純原版英文模式（存檔 100% 互通）
bash scripts/play_wou_zhtw.sh --game md --mode en
```

</details>

---

## 繁中版專屬現代化功能

以下所有便利系統皆可在**啟動器設定頁**（兩款遊戲各自獨立設定）或**遊戲內 `Esc` 選單**中自由開啟／關閉，偏好原汁原味 1990 體驗的玩家也可隨時關閉：

### 1. 高解析繁體中文與智慧對話系統
- **2×（640×400）～ 5×（1600×1000）** FreeType 向量高解析繁中字層，完整保留原版像素美術與介面佈局。
- 參照 1990／1991 台灣官方手冊與權威詞彙表統一專有名詞，並支援 MD 開場 6 張維多利亞金色默片字幕卡（可自訂宋體／明體字型）與高解析中文主選單。
- **紅字關鍵詞點擊**：對話中所有紅字關鍵詞（包含原版防拷題答案）皆可直接點擊發問，支援鍵盤 `←`/`→` 與手把選詞。
- **線索話題列與歷史回看**：對話框底部自動記錄已發現線索並支援 512 行滾輪回看。
- **中文輸入法直打轉譯**：支援 Windows 注音／倉頡與 macOS 中文輸入法，直接輸入繁體中文關鍵詞即自動對應原版英文話題送出。

### 2. Ultima VII 現代滑鼠與浮動互動選單（可切回經典 1990 滑鼠）
- **右鍵移動**：在地圖區按住右鍵即八方向連續移動；準星選目標時按右鍵快速取消（`Esc`）。
- **左鍵單擊／`E` 鍵浮動選單**：點選地圖或背包物件即彈出高解析互動選單（交談、使用、察看、裝備、開啟容器、移交夥伴等）；使用鍵盤方向鍵遇阻時也會**原地轉向**，按 `E` 即可對正前方一格互動。
- **雙擊、拖曳與自動走近**：雙擊 NPC 交談、雙擊門／物件自動走近並使用、左鍵拖曳即可拾取、給隊友或丟棄（附高解析虛線與中文動作標籤）。

### 3. 原生手把完整支援（Windows XInput ＋ macOS SDL2 GameController）
- 支援 **Xbox、PS4 / PS5 DualSense、Switch Pro** 等主流控制器隨插即玩（USB 與藍牙皆可），從主選單、創角（`LB` 一鍵填預設名稱）、探索、對話選詞、休息時數／守夜／MD 複合槍模式提示到戰鬥瞄準，全程可免鍵鼠遊玩。
- 右搖桿提供備用虛擬游標（`R3` 左鍵點擊）與對話／日誌捲動；未接手把或切回鍵鼠時，底部手把提示列會自動隱藏不干擾畫面。

### 4. 武器／防具／保暖／彈藥即時數值檢視
- 直接對照反編譯驗證的原版數值表，於**主畫面懸停提示框**、**背包管理視窗（`I`）**、**容器視窗**即時顯示裝備部位、攻擊傷害、射程、防禦 AC、《火星之旅》衣物保暖度（Warmth）、背包剩餘彈藥數與用途說明。
- **隊伍狀態視窗（`P`）**同步彙整每位隊員的主武器傷害、總防禦 AC 與總保暖度。

### 5. 一鍵真實消耗治療（`H` 鍵／手把 `RT`／隊伍視窗按鈕）
- 自動鎖定最殘血的存活隊員，並真實消耗隊伍背包中的原版醫療物資（**SE 消耗 1 條布條**回復 1–5 HP；**MD 消耗 1 瓶含氧氣瓶**回復體力），完全遵守原版物件鏈結與釋放規則，絕非作弊補血。

### 6. 進階 RPG 整合介面
- **雙窗格背包與夥伴交換（`I`）**：連續穿脫裝備不跳出視窗、雙向即時移交物品、**巢狀容器展開（`◆ 背包` 麵包屑返回）**、即時負重條與一鍵「全部拿取」。
- **隊伍總覽與戰鬥 AI（`P`）**：單一畫面檢視全隊血量、屬性、負重、裝備、切換戰鬥 AI 戰術（`C`）與單人／全隊行動（`S`）。
- **遠程瞄準自動鎖定**：按 `A` 攻擊時自動鎖定射程內最近敵人，並可以 `Q`／`[`／`]`（手把 `LB`／`RB`）循環切換目標。
- **戰爭迷霧互動探索地圖（`Tab`）**：自動記錄已探索區域，支援地表與 B1–B5 樓層切換、縮放平移並標示隊伍／NPC／敵人位置。
- **冒險日誌（`J`）**：自動保存與各 NPC 的對話紀錄與已發現線索。
- **高解析 HUD、戰鬥血條跳字與 `Esc` 整合選單**：MD 8 支黃銅拉桿直式中文／SE 9 個石雕微標籤、戰鬥血條與傷害／治療跳字、**6+2 多槽存讀檔管理**與 5 分頁操作說明。

---

## 常用快捷鍵與手把速查表

| 功能 | 鍵盤 / 滑鼠 | 手把（Xbox / PS） |
|---|---|---|
| 八方向移動／原地轉向 | 方向鍵 / 小鍵盤 1–9 / 右鍵按住 | 左搖桿 / 十字鍵 |
| 正前方互動選單 | `E` / 左鍵單擊物件 | `A` / `✕` |
| 待機跳過一回合／取消 | `Space` / `Esc` / 右鍵 | `B` / `○` |
| 攻擊（自動鎖定最近敵人） | `A`（瞄準中 `Q`/`[`/`]` 切目標） | `X` / `□`（瞄準中 `LB`/`RB` 切目標） |
| 背包／裝備／夥伴交換 | `I` | `Y` / `△` |
| 全隊狀態／屬性／戰鬥 AI | `P` | `RB` / `R1` |
| 戰鬥模式開關 | `B` | `LB` / `L1` |
| 紮營休息 | `R` | `LT` / `L2` |
| 一鍵快速治療（消耗醫療物資） | `H` | `RT` / `R2` |
| 戰爭迷霧探索地圖 | `Tab` | `Back` / `Share` |
| 冒險日誌 | `J` | `Start` → 冒險日誌 |
| 系統總選單／多槽存檔／即時設定 | `Esc` | `Start` / `Options` |
| 循環切右上區塊／備用虛擬游標 | `O` / 滑鼠 | `L3` / 右搖桿＋`R3` |

---

## 常見問題（FAQ）

<details>
<summary><strong>1. 我要怎麼重開一個全新的角色／新遊戲？</strong></summary>

原版遊戲一旦存過檔，標題畫面的「建立新角色」會被停用。您只要開啟圖形化啟動器 → 進入該遊戲的「**⚙ 遊戲設定**」→ 點選「**備份並重設存檔（開新遊戲）**」，程式會先自動把目前進度備份到 `SAVEGAME_BACKUP_時間戳`，再還原乾淨的初始存檔（絕不動原版 GOG 資料夾）。

</details>

<details>
<summary><strong>2. 存檔放在哪裡？可以和英文原版或另一台電腦（Windows ↔ macOS）互通嗎？</strong></summary>

可以 **100% 互通**！所有存檔都保存在隔離工作目錄 `local/play/se/SAVAGE/SAVEGAME` 與 `local/play/md/MARTIAN/SAVEGAME`（以及 `Esc` 多槽存檔 `local/play/{se,md}/slots/`），格式與 GOG 原版 DOS 完全一致。在啟動器設定頁點「開啟存檔資料夾」即可直接打開。

</details>

<details>
<summary><strong>3. macOS 雙擊時顯示「無法打開」或「已損毀」怎麼辦？</strong></summary>

這是因為本開源專案未購買 Apple 付費開發者公證憑證，macOS Gatekeeper 會為網路下載的 ZIP 加上隔離旗標（quarantine）。在「終端機（Terminal）」進入解壓縮後的專案資料夾，執行一次：
```bash
xattr -cr .
```
即可正常啟動。

</details>

<details>
<summary><strong>4. 遊戲內按字母快捷鍵（如 I / P / A）沒反應？</strong></summary>

通常是系統輸入法停留在中文模式。啟動器預設已開啟「**啟動時自動切回英文輸入法**」；若您在對話中切到中文輸入法打字，結束對話後切回英數模式（Windows `Shift`／macOS `中/英`）即可恢復單鍵快捷鍵。

</details>

<details>
<summary><strong>5. 可以更換自己喜歡的繁體中文字型，或修改翻譯文字嗎？</strong></summary>

- **更換字型**：在啟動器「遊戲設定」中可挑選系統內任意 `.ttf` / `.otf` / `.ttc` 繁中字型並即時預覽；MD 另可單獨指定開場默片字幕卡的宋體／明體字型。
- **修改譯文免重編**：所有譯文均以純文字格式儲存於 `translations/{se,md}/wou_zhtw.woupack`，編輯後重開遊戲即可立即生效，不需重新編譯 DOSBox-X。

</details>

---

## 安全、授權與合規保證

- **原版零修改（Version Guard）**：啟動腳本每次執行前皆自動核對 GOG 原版 `GAME.EXE` / `SAVAGE.EXE` / `MARTIAN.EXE` 的 SHA-256 雜湊；若偵測到未知或已修改執行檔，拒絕掛鉤並安全回退原版英文。
- **零原版資產散布**：本倉庫與所有 Release 壓縮包均通過 `tools/baseline_audit.py` clean-room 稽核，絕不含任何 GOG 原版檔案或劇本原文；*Ultima* 與 *Worlds of Ultima* 為 Electronic Arts Inc. 之註冊商標。
- **開源授權**：
  - 隨附之已修補 `dosbox-x` 執行檔依 **GNU GPL-2.0** 授權散布，完整授權書見 `dosbox-x/COPYING`，對應補丁原始碼完整隨附於 [runtime/dosboxx/](runtime/dosboxx/)。
  - 隨附之「jf open 粉圓 2.1」（`fonts/jf-openhuninn-2.1.ttf`）依 **SIL Open Font License 1.1** 授權散布，詳見 [docs/licenses/OFL-1.1-jf-openhuninn.txt](docs/licenses/OFL-1.1-jf-openhuninn.txt)。
  - 完整第三方元件與致謝清單請參閱 [NOTICE.md](NOTICE.md) 與 [docs/THIRD_PARTY_REGISTER.md](docs/THIRD_PARTY_REGISTER.md)。

---

## 開發者指南：建置、測試與打包

### 共用檢查與翻譯管線（Windows / macOS）
```bash
# 1. 檢查全部語料（缺字、簡體、權威詞庫、動態佔位符）
python3 -m tools.wou lint --game all

# 2. 重新編譯翻譯包與輸入別名表
python3 -m tools.wou build --game all

# 3. 執行 Python 單元測試與受版控檔案 clean-room 稽核
python3 -m unittest tests.test_wou_launcher tests.test_text_event -v
python3 tools/baseline_audit.py audit-tracked
```

### Windows (x64) 打包指令
```powershell
# 編譯 C++ 核心單元測試並驗證
.\build\test_wou_zh_core.exe

# 打包 Windows 開箱即玩發布包（產出 dist/Worlds-of-Ultima-zhTW-v1.0.0-beta.1-win64.zip）
python tools/package_release.py --version v1.0.0-beta.1 --out-of-the-box --platform win64
```

### macOS (Apple Silicon arm64) 從原始碼建置
可透過 GitHub Actions 工作流程 [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml) 自動建置，或於 Apple Silicon Mac 本機執行：
```bash
brew install autoconf automake pkg-config sdl2 freetype libpng dylibbundler

# 1. 取得官方 DOSBox-X 並套用繁中補丁
git clone --depth 1 https://github.com/joncampbell123/dosbox-x.git build/dosbox-x-wou
python3 runtime/dosboxx/apply_patch.py build/dosbox-x-wou

# 2. 編譯 SDL2 + FreeType 版 DOSBox-X
cd build/dosbox-x-wou && ./autogen.sh
BREW_PREFIX="$(brew --prefix)"
PKG_CONFIG_PATH="$BREW_PREFIX/lib/pkgconfig" \
CFLAGS="-O2 -mmacosx-version-min=12.0" CXXFLAGS="-O2 -mmacosx-version-min=12.0" \
CPPFLAGS="-I$BREW_PREFIX/include" LDFLAGS="-L$BREW_PREFIX/lib -mmacosx-version-min=12.0" \
./configure --enable-sdl2 --enable-freetype --disable-sdlnet --disable-slirp \
  --disable-fluidsynth --disable-mt32 --disable-avcodec --disable-x11 --disable-debug
make -j"$(sysctl -n hw.ncpu)"
```

---

## 專案文件索引

- **發布說明**：[Windows 版 (`v1.0.0-beta.1-win64`)](docs/RELEASE_NOTES_v1.0.0-beta.1.md) ｜ [macOS 版 (`v1.0.0-beta.1-macos`)](docs/RELEASE_NOTES_v1.0.0-beta.1-macos.md)
- **發布與專案管理**：[發行檢查清單](docs/RELEASE_CHECKLIST.md) ｜ [專案進度狀態](docs/STATUS.md) ｜ [總計畫](WORLDS_OF_ULTIMA_ZHTW_MASTER_PLAN.md)
- **架構與翻譯規範**：[ADR-001 執行期架構決策](docs/decisions/ADR-001-runtime-route.md) ｜ [權威翻譯風格與詞彙表](docs/authority/AUTHORITY_STYLE_GUIDE.md)
- **授權與第三方清單**：[NOTICE.md](NOTICE.md) ｜ [第三方資產登記表](docs/THIRD_PARTY_REGISTER.md) ｜ [OFL-1.1 授權書](docs/licenses/OFL-1.1-jf-openhuninn.txt)
