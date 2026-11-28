# Worlds of Ultima 繁體中文化專案 (`Worlds-of-Ultima-for-zh`)

本專案為 GOG 原版 DOS 經典名作 *Worlds of Ultima* 兩部外傳打造**高解析度繁體中文（zh-TW）**體驗：

- ***Worlds of Ultima: The Savage Empire***（創世紀外傳：洪荒帝國，**SE**）— 可顯示文字覆蓋率 **100.0%（3,676 / 3,676）**
- ***Worlds of Ultima: Martian Dreams***（創世紀外傳 2：火星之旅，**MD**）— 可顯示文字覆蓋率 **100.0%（5,491 / 5,491，含全 31 本書籍與 6 段過場）**

採用 **Route A 架構（原版零修改）**：4 支 GOG 原版執行檔（`SAVAGE.EXE`、`GAME.EXE`、`MARTIAN.EXE`、`GAME.EXE`）**0 位元組修改**，完整保留原版事件、任務、碰撞、戰鬥、MD VROOMM 覆寫段與存讀檔相容性，並透過 DOSBox-X 宿主側原生語意掛鉤與 FreeType 向量字型繪製清晰的高解析繁體中文（640×400 2× 或 1280×800 4×）。

> **版本說明（`v1.0.0-beta.1`）**：兩作全部可顯示文本已達 100.0% 覆蓋並通過自動化 QA 與雙作實機回歸驗證；因完整從開場至結局的人工全線通關尚未全部覆核完畢，依專案規範標示為 **`beta`** 候選版本。

---

## 快速開始（Windows 10/11 x64）

### 1. 準備合法原版遊戲與字型
1. 合法購買並安裝 GOG 版 *The Savage Empire* 與／或 *Martian Dreams*。
2. 下載開源繁體中文字型 **jf open 粉圓 2.1**（`jf-openhuninn-2.1.ttf`，[justfont/open-huninn-font](https://github.com/justfont/open-huninn-font)，`SIL OFL 1.1`）。
3. 複製 `config/local.example.json` 為 `config/local.json`，填入您的本機 GOG 遊戲路徑與 `font_path`（或將字型直接放入 `fonts/jf-openhuninn-2.1.ttf`）。

### 2. 一鍵啟動繁體中文版
雙擊統一啟動頁面即可選擇遊戲，並為兩部作品各自設定遊戲路徑、中文字型、解析度倍率與各項現代化功能開關（**絕不會修改您的 GOG 原版資料夾**）：
- **統一啟動器與設定介面（推薦）**：雙擊 [scripts/launch_wou_zhtw.bat](scripts/launch_wou_zhtw.bat)（或執行 `python tools/wou_launcher.py`）
- **洪荒帝國（SE）直接啟動**：雙擊 [scripts/play_se_zhtw.bat](scripts/play_se_zhtw.bat)
- **火星之旅（MD）直接啟動**：雙擊 [scripts/play_md_zhtw.bat](scripts/play_md_zhtw.bat)

或於 PowerShell 使用進階選項：
```powershell
# 啟動 SE（預設 4x 1280x800 高解析 + 啟動自動關閉中文輸入法 + 官方主選單）
.\scripts\play_wou_zhtw.ps1 -Game se

# 啟動 MD（可選 2x/3x/4x/5x、自訂寬高、全螢幕與啟動前自動備份存檔）
.\scripts\play_wou_zhtw.ps1 -Game md -Scale 4x -BackupSaves
.\scripts\play_wou_zhtw.ps1 -Game se -Scale 5x
.\scripts\play_wou_zhtw.ps1 -Game se -Fullscreen

# 或建立 config/user_settings.json 持久化畫面大小與輸入法設定（範本見 config/user_settings.example.json）

# 跳過主選單直接進入上次存檔（GAME.EXE）
.\scripts\play_wou_zhtw.ps1 -Game se -DirectGame
.\scripts\play_wou_zhtw.ps1 -Game md -DirectGame

# 關閉選用 HUD 圖像標籤（保留原版拉桿／石雕圖樣）
.\scripts\play_wou_zhtw.ps1 -Game md -HudLabels:$false

# 切換操作模式（預設 u7 = Ultima VII 滑鼠操作；classic = 原版 1990 滑鼠）
.\scripts\play_wou_zhtw.ps1 -Game se -ControlScheme classic

# 原版英文回退模式（隨時切回純英文，存檔完全互通）
.\scripts\play_wou_zhtw.ps1 -Game se -Mode en
```

---

## 繁中版專屬互動功能

1. **Ultima VII 風格滑鼠操作（`control_scheme: "u7"`，預設開啟）**：
   - **右鍵**：在地圖區點擊或按住拖移即**移動**（完整保留原版八方向游標與碰撞）；當處於選目標準星狀態時，右鍵即**取消（`Esc`）**。
   - **左鍵單擊**：點地圖或裝備／背包物品格即**察看名稱（Look）**；點擊介面按鈕（底部圖示／拉桿、隊伍、頭像、切換箭頭、對話紅字等）仍維持 **0ms 原生即時反應**。
   - **左鍵雙擊**：智慧區分地圖與背包目標——地圖雙擊**友善 NPC** 自動**交談（Talk）**，雙擊門／拉桿／物件自動**使用（Use）**（敵對目標不誤觸開戰，維持手動點攻擊按鈕）；背包內雙擊**食物／藥水／工具／書本等可使用物**自動**使用（Use）**，雙擊武器防具／容器則**裝備／卸下或開啟**。
   - **自動走近執行**：對地圖上距離超過 1 格的門、箱子、物件或友善 NPC 進行雙擊／拖曳拾取／拖曳移動時（非戰鬥中），角色會自動走到目標旁再執行動作（途中有水藍色目標格標記，隨時點擊滑鼠或按 `Esc` 即可取消，遇阻自動停止）。
   - **左鍵拖曳物件**：提供高解析拖曳虛線與中文動作標籤提示：地圖→人物身上或右側欄（**拾取**）、地圖→地圖（**移動**）、右側欄→地圖夥伴身上（**交給夥伴**）、右側欄→地圖空地（**丟棄**，支援堆疊數量輸入）、右側欄→右側欄（**移動／放入**）。
   - 可於 `config/user_settings.json` 設 `"control_scheme": "classic"` 或傳入 `-ControlScheme classic` 隨時切回原版 1990 操作。
2. **滑鼠點擊紅字關鍵詞與整合「智慧線索話題列」**：對話中的紅色關鍵詞（例如 `精靈(spirits)`、`工具(tools)`）可直接以滑鼠左鍵點擊發問（連 SE 印坦亞與 MD 特斯拉的手冊防拷問答題都附有一鍵紅字答案）；聽過的關鍵詞會自動收錄進本機線索筆記，與其他聽得懂該詞的 NPC（例如蓋瑞特）對話時，底部單列話題列即自動整合**紅字線索按鈕**、`姓名`、`職業`與右側常駐的`再見`按鈕，並僅於 NPC 提出是非題時才顯示`是`/`否`（可於 `Esc` 即時設定切換「線索筆記／全部話題／關閉」；鍵盤仍支援 `F5`–`F9` 快捷詞）。
3. **對話歷史捲軸與滑鼠滾輪**：同一輪對話自動保留最長 512 行歷史紀錄，超出畫面時右側自動出現捲軸；可用**滑鼠滾輪**、**點擊捲軸**或 **`PageUp` / `PageDown` / `End`** 自由回看先前訊息，**回看中的紅色關鍵詞同樣可直接點擊發問**。
4. **Windows 中文輸入法直打轉譯**：直接以注音／倉頡等輸入法輸入中文詞彙（如「太陽能」「時間膠囊」「部落」）按 `Enter`，系統會自動透過 `input_aliases.json` 轉譯為原版英文關鍵詞送出；亦可隨時直接輸入英文。
5. **選用高解析 HUD 標籤浮層（`WOU_ZH_HUD_LABELS`）**：
   - **MD**：將左下角 8 支黃銅拉桿上的直式英文字（`ATTACK`..`COMBAT`）無縫替換為高解析直式繁體中文（`攻擊`..`戰鬥`），不遮蔽拉桿撥片並隨淡入淡出自動隱藏，滑鼠移入顯示含快捷鍵的浮動提示。
   - **SE**：於左下角 9 個石雕指令圖示底緣加上精巧繁中微標籤，滑鼠移入顯示含快捷鍵的浮動提示。
   - 預設開啟；加上 `-HudLabels:$false`（或設環境變數 `WOU_ZH_HUD_LABELS=0`）即可隨時關閉。
6. **遊戲內整合選單與按鍵說明（`Esc`）**：
   - 遊玩中於一般狀態按下 **`Esc`** 即可開啟高解析整合遊戲選單（支援滑鼠點選與方向鍵／`Enter`／`Esc` 操作；處於瞄準或自動走近狀態時，第一次 `Esc` 會先取消動作）：
     - **繼續遊戲 / 儲存進度 / 讀取進度 / 離開遊戲**（含安全確認視窗，離開時支援「儲存並離開」或「直接離開」，並保留原版存檔機制）。
     - **按鍵與操作說明（4 頁速查）**：依序整理「滑鼠與移動」、「指令與隊伍」、「對話與系統」、「進階與密技（啟用官方密技時顯示該作專屬速查表）」，支援點擊分頁、`←`/`→`、`1`–`4` 與滾輪切換。
     - **即時設定**：遊玩中無需重啟即可即時切換音效／音樂（`Ctrl+Z`／MD `Ctrl+A`）、滑鼠模式（U7 現代／1990 經典）、U7 拖曳／自動走近／雙擊開關與 HUD 中文標籤。

---

## 安全與可回退保證

- **原版零修改**：啟動前自動驗證 GOG `GAME.EXE` / `SAVAGE.EXE` / `MARTIAN.EXE` 的 SHA-256，若為未知或已修改版本即拒絕掛鉤並安全回退英文。
- **存檔完全相容**：繁中版與原版英文版存檔 100% 互通；移除本專案或切回 `-Mode en` 不會對原版遊戲留下任何更動。
- **修改譯文免重編**：所有譯文均打包於純文字 `translations/{se,md}/wou_zhtw.woupack`，更新譯文不需重新編譯 DOSBox-X。

---

## 開發、驗證與打包指令

```powershell
# 1. 檢查全部語料（缺字、簡體、權威詞庫、動態佔位符）
python -m tools.wou lint --game all

# 2. 重新合併翻譯包與輸入別名表
python -m tools.wou build --game all

# 3. 驗證覆蓋率與受版控檔案 clean-room 稽核
python -m tools.wou report --game all
python tools/baseline_audit.py audit-tracked

# 4. 打包乾淨發布檔（dist/Worlds-of-Ultima-zhTW-v1.0.0-beta.1.zip）
python tools/package_release.py --version v1.0.0-beta.1
```

---

## 文件索引

- 總計畫：[WORLDS_OF_ULTIMA_ZHTW_MASTER_PLAN.md](WORLDS_OF_ULTIMA_ZHTW_MASTER_PLAN.md)
- 專案進度狀態：[docs/STATUS.md](docs/STATUS.md)
- 權威翻譯風格與詞彙：[docs/authority/AUTHORITY_STYLE_GUIDE.md](docs/authority/AUTHORITY_STYLE_GUIDE.md)
- 授權與第三方致謝：[NOTICE.md](NOTICE.md)、[docs/THIRD_PARTY_REGISTER.md](docs/THIRD_PARTY_REGISTER.md)
- 發行檢查清單：[docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md)
- 階段報告：[P0](docs/phases/P0_REPORT.md) · [P1](docs/phases/P1_REPORT.md) · [P2](docs/phases/P2_REPORT.md) · [P3](docs/phases/P3_REPORT.md) · [P4](docs/phases/P4_REPORT.md) · [P5](docs/phases/P5_REPORT.md)
- 架構決策：[ADR-001](docs/decisions/ADR-001-runtime-route.md)
