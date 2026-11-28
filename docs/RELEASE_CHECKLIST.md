# Worlds of Ultima 繁體中文化發行檢查清單（`RELEASE_CHECKLIST.md`）

- **版本**：`v1.0.0-beta.1`（公開測試版 — 雙作 100.0% 覆蓋＋開箱即玩 ZIP，待完整從頭到尾人工通關潤稿後升級 `v1.0.0` 正式版）
- **目標平台**：Windows 10 / 11 x64（已實測）；Linux / Steam Deck 標記為 `NOT_RUN`（次要候選，不阻塞 Windows 首發）

## 1. 覆蓋率與語料品質（QA）
- [x] SE 可顯示文本覆蓋率 **100.0%（3,676 / 3,676）**
- [x] MD 可顯示文本覆蓋率 **100.0%（5,491 / 5,491，含全 31 本 `MDTEXT.LZC` 書籍與 6 段 `SCENETXT.LZC` 過場）**
- [x] 譯文包驗證：`translations/{se,md}/wou_zhtw.woupack` 通過字型缺字、簡體、權威詞庫、動態佔位符檢查
- [x] `build/test_wou_zh_core.exe`：**8/8 PASS**（含 4 支 GOG EXE 雜湊守衛、翻譯包隔離、LOOK.LZC 解析、探索地圖與戰爭迷霧）
- [x] `tests/test_wou_launcher.py` 與 `tests/test_text_event.py`：**PASS**（含各作獨立設定往返與新增現代化開關旗標驗證）

## 2. 最小回歸矩陣（`R01–R14`）
- [x] **R01** 無翻譯包／錯誤 EXE hash：安全拒絕掛鉤、英文完整可用
- [x] **R02** 破損翻譯包：乾淨拒絕並回退純英文
- [x] **R03** NPC 分支、紅字 keyword、動態 token（`$P/$N/$G/$Y/$Z/#0..9`）：與原版判定一致
- [x] **R04** Look、物品欄、裝備／隊伍欄：不遮蔽頭像與格位
- [x] **R05** 碰撞、機關、任務事件：原版 EXE 0 位元組修改，遊戲邏輯完全保留
- [x] **R06** 戰鬥／訊息與視窗重繪：視窗 1/2/3 不互相串用
- [x] **R07** 捲動、分頁、清除與軟體滑鼠游標：無殘字、游標覆蓋還原正常
- [x] **R08** 2×（640×400）至 5×（1600×1000）高解析輸出與座標對齊
- [x] **R09** 繁中版存檔於純英文版完整互讀（SE & MD 均實機驗證 PASS）
- [x] **R10** Launcher（`SAVAGE.EXE` / `MARTIAN.EXE`）→ `GAME.EXE` Profile 切換與重置
- [x] **R11** MD VROOMM 覆寫段追蹤與穩定掛鉤
- [x] **R12** 缺字／超長譯文／無效字型安全回退英文
- [x] **R13** 同英文不同語境與跨作翻譯包隔離（SE/MD 不串譯）
- [x] **R14** 關閉翻譯（`-Mode en` / `WOU_ZH_ENABLED=0`）原版 GOG 檔案 0 變更、存檔正常

## 3. 現代化互動與鍵鼠／手把體驗（均可在啟動器獨立開關）
- [x] U7 現代滑鼠（右鍵移動、雙擊交談／使用／裝備、左鍵拖曳、自動走近）＋ 左鍵／`E` 鍵浮動互動選單與原地轉向
- [x] 滑鼠點擊紅字關鍵詞、智慧線索話題列、512 行對話歷史捲動、Windows 中文輸入法直打轉譯（SE 184 組 / MD 188 組）
- [x] 高解析 HUD 中文標籤浮層（MD 黃銅拉桿直式中文 ＋ SE 石雕微標籤）
- [x] 探索地圖（`Tab`，地表＋B1–B5＋戰爭迷霧）與冒險日誌（`J`，對話紀錄＋線索＋概況）
- [x] 雙窗格背包／裝備／夥伴交換（`I`，含巢狀容器展開）、容器清單與全隊狀態／戰鬥 AI（`P`）
- [x] 武器／防具／保暖／彈藥即時數值檢視（懸停提示框＋背包／容器視窗＋隊伍頁總覽）
- [x] 一鍵真實消耗治療（`H` 鍵／手把 `RT`／隊伍頁按鈕，消耗 SE 布條或 MD 含氧氣瓶）
- [x] 戰鬥浮動血條與傷害／治療跳字、遠程瞄準自動鎖定準星
- [x] 原生 Windows XInput 手把支援（右搖桿虛擬游標、動態提示列、原生休息／槍枝模式提示與零鍵盤創角）

## 4. 授權、權利與乾淨打包稽核
- [x] `python tools/baseline_audit.py audit-tracked`：**PASS**（0 違規）
- [x] `python tools/package_release.py --version v1.0.0-beta.1 --out-of-the-box`：**PASS**（含 `dosbox-x.exe`＋`COPYING`＋完整 `runtime/dosboxx/*` GPLv2 補丁原始碼＋`jf-openhuninn-2.1.ttf`＋SIL OFL 1.1 授權檔；自動驗證零 GOG 原檔、零 `private/`，並產生 `SHA256SUMS.txt`）
- [x] 乾淨資料夾解壓縮實測（Clean-Room Smoke Test）：無依賴開發目錄，免裝 Python 亦可透過 `play_se_zhtw.bat` / `play_md_zhtw.bat` 啟動
- [x] `NOTICE.md` 涵蓋 EA 商標聲明、GPL-2.0（DOSBox-X）、SIL OFL 1.1（jf open 粉圓 2.1）、CC BY-SA 4.0（詞庫）

## 5. 正式版 (`v1.0.0`) 升級前待辦
- [ ] 由人類玩家完成 SE 與 MD 各一次從新遊戲到結局的完整連續通關，彙整並潤飾各支線對話語氣後，去除 `-beta.1` 正式釋出 `v1.0.0`。
