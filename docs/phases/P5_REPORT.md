# P5 階段完成報告：收尾、選用高解析 HUD 標籤浮層、回歸驗證與發布打包（`P5_REPORT.md`）

- **階段**：`P5`（Final Polish, Optional HUD Label Overlays, Full Regression & Release Packaging）
- **狀態**：`PASS`（發行候選版 **`v1.0.0-beta.1`**；待人類完成雙作從開場至結局的連續通關後即可升級為 `v1.0.0` 正式版）
- **目標平台**：Windows 10 / 11 x64（實測通過）；Linux / Steam Deck 標記為 `NOT_RUN`（次要候選，不阻塞 Windows 首發）

---

## 1. P5 新增功能與交付物

### 1.1 選用高解析 HUD 圖像標籤浮層（`WOU_ZH_HUD_LABELS`）
針對先前列為 `BLOCKED` 的圖像內嵌介面文字，於 `runtime/dosboxx/wou_zh_dosbox.cpp` 新增獨立高解析 HUD 標籤浮層（預設開啟 `WOU_ZH_HUD_LABELS=1`，可隨時透過 `-HudLabels:$false` 或 `WOU_ZH_HUD_LABELS=0` 關閉回退原圖）：
- **Martian Dreams（MD）**：左下角 8 支黃銅拉桿直式英文（`ATTACK`、`TALK`、`LOOK`、`GET`、`DROP`、`MOVE`、`USE`、`COMBAT`）無縫替換為高解析直式繁體中文（`攻擊`、`交談`、`察看`、`拾取`、`丟棄`、`移動`、`使用`、`戰鬥`）。透過即時取樣拉桿底板像素顏色防淡入淡出殘留，完全不遮蔽右側活動黃銅拉桿撥片；滑鼠移入時於上方顯示含快捷鍵的浮動提示（例如 `攻擊 (A)`）。
- **The Savage Empire（SE）**：左下角 9 個石雕指令圖示底緣加上精巧暗石色微標籤（`移動`、`拾取`、`丟棄`、`使用`、`交談`、`察看`、`攻擊`、`休息`、`戰鬥`），保留完整石雕圖樣；滑鼠移入時於上方顯示含快捷鍵的浮動提示。
- **實機視覺驗證**：已於 640×400 2× 實機擷圖確認兩作標籤像素對齊、字跡銳利且無任何遮擋或破圖（見本機私本證據 `evidence/p2/md/md_C1_talk_spector.png` 與 `evidence/p2/se/se_C1_talk_intanya.png`）。

### 1.2 一鍵啟動器與安全回退腳本
- [scripts/play_wou_zhtw.ps1](file:///d:/git/Worlds-of-Ultima-for-zh/scripts/play_wou_zhtw.ps1)：統一雙作 PowerShell 啟動器，內建 4 支 GOG 原版執行檔 SHA-256 白名單驗證、隔離工作副本自動初始化（絕不修改原版 GOG 目錄）、時間戳存檔自動備份（`-BackupSaves`）、2×/4× 縮放切換（`-Scale`）、原版英文回退（`-Mode en`）、啟動器模式（`-Launcher`）與 HUD 標籤開關（`-HudLabels:$false`）。
- [scripts/play_se_zhtw.bat](file:///d:/git/Worlds-of-Ultima-for-zh/scripts/play_se_zhtw.bat) / [scripts/play_md_zhtw.bat](file:///d:/git/Worlds-of-Ultima-for-zh/scripts/play_md_zhtw.bat)：Windows 雙擊即玩封裝腳本。

### 1.3 乾淨發行打包工具與合規文件
- [tools/package_release.py](file:///d:/git/Worlds-of-Ultima-for-zh/tools/package_release.py)：自動組裝 `dist/Worlds-of-Ultima-zhTW-v1.0.0-beta.1.zip`（20 個檔案，558,426 bytes，SHA-256 `6abbac2ae67a29f67da0188984be0a30ad436ad5a0c033e1217145e3dae9da2f`），內建自動化違規掃描（嚴禁包含原版 `.EXE`/`.LZC`/`.OVL`、`private/`、`local/` 或侵權物），並輸出完整 `SHA256SUMS.txt` 校驗檔與 GPLv2 對應原始碼補丁（`runtime/dosboxx/*`）。
- 更新 [README.md](file:///d:/git/Worlds-of-Ultima-for-zh/README.md)（完整安裝、操作、輸入法與排錯手冊）、[NOTICE.md](file:///d:/git/Worlds-of-Ultima-for-zh/NOTICE.md)（完整商標、GPL-2.0、SIL OFL 1.1、CC BY-SA 4.0 授權聲明）與 [docs/RELEASE_CHECKLIST.md](file:///d:/git/Worlds-of-Ultima-for-zh/docs/RELEASE_CHECKLIST.md)。

---

## 2. 最終自動化與實機驗證結果（P5）

| 驗證項目 | 指令 | 結果 | 備註 |
| --- | --- | --- | --- |
| DOSBox-X 補丁重建 | `apply_patch.py` + MSBuild (`v145`, Release x64) | **PASS** (Exit 0) | 含新版 `DrawHudLabelsOverlay32` |
| 全語料 QA 檢查 | `python -m tools.wou lint --game all` | **PASS** (Exit 0) | **28,083** 條目 + 188 權威詞彙，**0 錯誤** |
| Python 單元測試 | `python -m unittest discover -s tests -v` | **PASS** (Exit 0) | **11 / 11 PASS** |
| C++ 核心單元測試 | `.\build\test_wou_zh_core.exe` | **PASS** (Exit 0) | **6 / 6 PASS**（SE=3,629 / MD=5,823） |
| 雙作實機驗證 | `tools/p2_verify.py --game all --mode zh2x` | **PASS** (Exit 0) | SE & MD 均通過，新版 HUD 標籤實機目視確認 |
| 雙作回歸測試 | `tools/p2_regression_test.py` | **PASS** (Exit 0) | `R01/R02/R08/R09/R11/R14` 全數通過 |
| 乾淨發行打包 | `tools/package_release.py --version v1.0.0-beta.1` | **PASS** (Exit 0) | 20 檔案、零違規、`SHA256SUMS.txt` 已產生 |
| 受版控檔案稽核 | `python tools/baseline_audit.py audit-tracked` | **PASS** (Exit 0) | 零侵權原檔或私本外洩 |

---

## 3. 已知限制與正式版升級條件

1. **Beta 標記（`v1.0.0-beta.1`）**：依主計畫第 6 節 P5 規範，因尚未完成人類玩家從新遊戲至結局的完整連續實機通關，本發行候選誠實標記為 `v1.0.0-beta.1`；待人類通關確認無遺漏或語氣微調需求後，即可升級為 `v1.0.0`。
2. **其他標題／結局整頁圖檔內嵌字**：SE/MD 標題主圖與創角按鈕底圖等全螢幕點陣美術字維持原版美術風格，遊戲中所有對話、物件、UI、書籍、過場字幕、Launcher 與左下角操控面板均已完成高解析繁體中文化。
3. **跨平台狀態**：Windows 10/11 x64 已完整驗證；Linux / Steam Deck 標記為 `NOT_RUN`。
