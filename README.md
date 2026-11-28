# Worlds of Ultima 繁體中文化專案 (`Worlds-of-Ultima-for-zh`)

本專案為 GOG 原版 DOS 經典名作 *Worlds of Ultima* 兩部外傳打造**高解析度繁體中文（zh-TW）**與現代化鍵鼠／手把體驗：

- ***Worlds of Ultima: The Savage Empire***（創世紀外傳：洪荒帝國，**SE**）— 可顯示文字覆蓋率 **100.0%（3,676 / 3,676）**
- ***Worlds of Ultima: Martian Dreams***（創世紀外傳 2：火星之旅，**MD**）— 可顯示文字覆蓋率 **100.0%（5,491 / 5,491，含全 31 本書籍與 6 段過場）**

採用 **Route A 架構（原版零修改）**：4 支 GOG 原版執行檔（`SAVAGE.EXE`、`GAME.EXE`、`MARTIAN.EXE`、`GAME.EXE`）**0 位元組修改**，完整保留原版事件、任務、碰撞、戰鬥、MD VROOMM 覆寫段與存讀檔相容性，並透過 DOSBox-X 宿主側原生語意掛鉤與 FreeType 向量字型繪製清晰的高解析繁體中文（640×400 2× ～ 1600×1000 5×）。

> **版本說明（`v1.0.0-beta.1`）**：兩作全部可顯示文本已達 100.0% 覆蓋並通過自動化 QA、C++/Python 單元測試與雙作實機回歸驗證；因完整從開場至結局的人工全線通關潤稿仍在持續推進中，依專案規範標示為 **`v1.0.0-beta.1`** 公開測試版。

---

## 快速開始（Windows 10/11 x64，開箱即玩）

### 1. 免費取得 GOG 原版遊戲
兩部《創世紀外傳》皆已在 GOG.com 官方**免費領取（Free）**，本專案絕不包含、也不修改任何原版遊戲檔案：
- **《創世紀外傳：洪荒帝國》**：[GOG 免費商店頁面（Worlds of Ultima: The Savage Empire）](https://www.gog.com/en/game/worlds_of_ultima_the_savage_empire)
- **《創世紀外傳 2：火星之旅》**：[GOG 免費商店頁面（Ultima Worlds of Adventure 2: Martian Dreams）](https://www.gog.com/en/game/ultima_worlds_of_adventure_2_martian_dreams)

1. 前往上述 GOG 頁面免費領取並安裝原版遊戲。
2. 從 [GitHub Releases](https://github.com/pmanyeh/Worlds-of-Ultima-for-zh/releases) 下載 Windows 開箱即玩壓縮包 `Worlds-of-Ultima-zhTW-v1.0.0-beta.1-win64.zip` 並解壓縮（已內含已編譯的 `dosbox-x/dosbox-x.exe` 與 SIL OFL 1.1 開源字型 `fonts/jf-openhuninn-2.1.ttf`）。
   - 若從原始碼開發，請另行下載開源繁體中文字型 **jf open 粉圓 2.1**（[justfont/open-huninn-font](https://github.com/justfont/open-huninn-font)）放至 `fonts/jf-openhuninn-2.1.ttf` 或設定於 `config/local.json`。

### 2. 一鍵啟動繁體中文版（絕不修改您的 GOG 原版資料夾）
- **圖形化啟動器與各作獨立設定（推薦，需 Python 3）**：解壓縮後直接雙擊根目錄的 [開始遊玩_創世紀外傳繁中版.bat](開始遊玩_創世紀外傳繁中版.bat)（或執行 `python tools/wou_launcher.py`），可為 SE／MD 分別指定 GOG 路徑、預覽字型、調整畫面倍率，並逐項開啟或關閉所有現代化便利功能與密技。
- **免裝 Python 直接啟動（僅需 Windows 內建 PowerShell）**：
  - 若 GOG 安裝於預設路徑 `C:\GOG Games\...`，直接雙擊 [scripts/play_se_zhtw.bat](scripts/play_se_zhtw.bat) 或 [scripts/play_md_zhtw.bat](scripts/play_md_zhtw.bat) 即可遊玩。
  - 若安裝於其他磁碟機，將 `config/local.example.json` 複製為 `config/local.json` 並填入 `gog_se_dir`／`gog_md_dir` 後再雙擊啟動即可。

進階 PowerShell 選項範例：
```powershell
# 啟動 SE（預設 4x 1280x800 高解析 + 啟動自動切回英文輸入法 + 官方主選單）
.\scripts\play_wou_zhtw.ps1 -Game se

# 啟動 MD（可選 2x/3x/4x/5x、全螢幕與啟動前自動備份存檔）
.\scripts\play_wou_zhtw.ps1 -Game md -Scale 4x -BackupSaves
.\scripts\play_wou_zhtw.ps1 -Game se -Fullscreen

# 跳過主選單直接進入上次存檔（GAME.EXE）
.\scripts\play_wou_zhtw.ps1 -Game se -DirectGame

# 原版英文回退模式（隨時切回純英文，存檔 100% 互通）
.\scripts\play_wou_zhtw.ps1 -Game se -Mode en
```

---

## 繁中版專屬現代化功能（均可在啟動器獨立開關）

1. **Ultima VII 現代滑鼠操作與浮動互動選單（`control_scheme: "u7"`）**：
   - **右鍵**：地圖區按住即八方向移動；準星選目標時按右鍵取消（`Esc`）。
   - **左鍵單擊／`E` 鍵**：彈出高解析浮動互動選單（察看、使用、交談、裝備、開啟容器清單等）；鍵盤方向鍵遇阻也會**原地轉向**，按 `E` 即可對正前方一格互動。
   - **左鍵雙擊／拖曳／自動走近**：雙擊友善 NPC 交談、雙擊門與物件自動走近並使用、左鍵拖曳拾取／交付夥伴／丟棄（附高解析虛線與中文動作標籤）。隨時可切回「經典 1990 原版滑鼠」。
2. **原生 Windows XInput 搖桿完整支援（隨插即玩）**：
   - 支援 Xbox / XInput 控制器零鍵盤／零滑鼠從標題、創角一路玩到通關：左搖桿／十字鍵八方向移動與原地轉向、`A` 正前方互動、`B` 待機／返回、`X` 攻擊（自動鎖定最近敵人）、`Y` 背包與裝備、`RB` 隊伍狀態、`LB` 戰鬥開關、`LT` 休息紮營、`RT` 一鍵治療、`Back` 探索地圖、`Start` 系統選單、`L3` 切換右上視圖、右搖桿備用虛擬游標（`R3`／`RT` 點擊）與對話／日誌捲動。
   - 自動偵測休息時數、守夜、MD 複合槍模式與創角命名等原生 DOS 提示，動態顯示對應手把按鈕（不插手把或切回鍵鼠即自動隱藏提示列）。
3. **武器／防具／保暖／彈藥即時數值檢視**：
   - 直接對照原版反編譯數值表，於**主畫面懸停提示框**、**背包與裝備管理視窗（`I`）**、**容器清單視窗**即時顯示裝備部位、傷害、射程、防禦 AC、《火星之旅》保暖度（Warmth）、剩餘彈藥數與道具用途；**隊伍狀態視窗（`P`）**亦彙整顯示各隊員主武器傷害、總防禦 AC 與總保暖度。
4. **一鍵真實消耗治療（`H` 鍵／手把 `RT`／隊伍視窗按鈕）**：
   - 自動找出最殘血的存活隊員，真實消耗隊伍背包中的原版醫療物資（SE 消耗 1 條布條回復 `1~5 HP`；MD 消耗 1 瓶含氧氣瓶回滿體力），完全遵守原版物件釋放規則。
5. **雙窗格背包／裝備／夥伴物品交換（`I`）與容器清單**：
   - 支援在視窗內連續穿脫裝備不跳出、雙向即時移交物品、**巢狀容器展開（`◆ 背包` 麵包屑返回）**、負重條預覽與一鍵「全部拿取」。
6. **全隊狀態與角色屬性總覽（`P`）＋ 遠程瞄準自動鎖定**：
   - 單一畫面檢視全隊血量、屬性條、負重、穿戴裝備與戰鬥 AI 戰術（點擊或按 `C` 循環切換）、單人／全隊行動切換（`S`）。
   - 按 `A` 攻擊時自動鎖定射程內最近敵人，顯示高解析鎖定準星並可用 `Q`／`[`／`]`（手把 `LB`／`RB`）循環切換目標。
7. **戰爭迷霧互動探索地圖（`Tab`）與冒險日誌（`J`）**：
   - **探索地圖**：支援地表與 B1–B5 樓層切換、縮放平移、自動記錄探索迷霧與顯示隊伍／NPC／敵人位置。
   - **冒險日誌**：自動記錄各 NPC 對話歷史、已發現線索與冒險概況，支援鍵盤／滾輪／手把翻頁。
8. **智慧對話系統（紅字點擊、線索話題列、歷史捲軸、中文輸入法轉譯）**：
   - 紅字關鍵詞可直接點擊發問（含防拷題答案），支援鍵盤 `←`/`→` 與手把選詞、512 行對話歷史捲動，並可用 Windows 注音／倉頡直接輸入中文關鍵詞轉譯送出。
9. **高解析 HUD 標籤、戰鬥血條跳字與 `Esc` 整合選單**：
   - MD 8 支黃銅拉桿直式中文標籤／SE 9 個石雕微標籤、敵我浮動血條與傷害／治療跳字、`Esc` 多槽存讀檔管理、5 分頁操作說明（含手把專頁）與遊戲內即時設定。

---

## 安全與可回退保證

- **原版零修改**：啟動前自動驗證 GOG `GAME.EXE` / `SAVAGE.EXE` / `MARTIAN.EXE` 的 SHA-256，若為未知或已修改版本即拒絕掛鉤並安全回退英文。
- **存檔完全相容**：所有遊戲進度皆在獨立的 `local/play/{se,md}` 工作副本中運作，繁中版與原版英文版存檔 100% 互通。
- **修改譯文免重編**：所有譯文均打包於純文字 `translations/{se,md}/wou_zhtw.woupack`，更新譯文不需重新編譯 DOSBox-X。

---

## 開發、驗證與打包指令

```powershell
# 1. 檢查全部語料（缺字、簡體、權威詞庫、動態佔位符）
python -m tools.wou lint --game all

# 2. 重新合併翻譯包與輸入別名表
python -m tools.wou build --game all

# 3. 執行 C++ 與 Python 單元測試 + 受版控檔案 clean-room 稽核
.\build\test_wou_zh_core.exe
python -m unittest discover -s tests -v
python tools/baseline_audit.py audit-tracked

# 4. 打包開箱即玩發布檔（含 dosbox-x.exe + GPLv2 COPYING + SIL OFL 1.1 粉圓字型 + 補丁原始碼）
python tools/package_release.py --version v1.0.0-beta.1 --out-of-the-box
```

---

## 文件索引

- 發行說明：[docs/RELEASE_NOTES_v1.0.0-beta.1.md](docs/RELEASE_NOTES_v1.0.0-beta.1.md)
- 發行檢查清單：[docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md)
- 專案進度狀態：[docs/STATUS.md](docs/STATUS.md)
- 總計畫：[WORLDS_OF_ULTIMA_ZHTW_MASTER_PLAN.md](WORLDS_OF_ULTIMA_ZHTW_MASTER_PLAN.md)
- 權威翻譯風格與詞彙：[docs/authority/AUTHORITY_STYLE_GUIDE.md](docs/authority/AUTHORITY_STYLE_GUIDE.md)
- 授權與第三方致謝：[NOTICE.md](NOTICE.md)、[docs/THIRD_PARTY_REGISTER.md](docs/THIRD_PARTY_REGISTER.md)、[OFL-1.1](docs/licenses/OFL-1.1-jf-openhuninn.txt)
- 架構決策：[ADR-001](docs/decisions/ADR-001-runtime-route.md)
