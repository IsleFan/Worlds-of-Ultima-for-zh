# Worlds of Ultima 繁體中文化發行檢查清單（`RELEASE_CHECKLIST.md`）

- **版本**：`v1.0.0-beta.1`（Release Candidate — 雙作 100.0% 覆蓋，待完整從頭到尾人工通關後升級 `v1.0.0` 正式版）
- **目標平台**：Windows 10 / 11 x64（已實測）；Linux / Steam Deck 標記為 `NOT_RUN`（次要候選，不阻塞 Windows 首發）

## 1. 覆蓋率與語料品質（QA）
- [x] SE 可顯示文本覆蓋率 **100.0%（3,676 / 3,676）**
- [x] MD 可顯示文本覆蓋率 **100.0%（5,491 / 5,491，含全 31 本 `MDTEXT.LZC` 書籍與 6 段 `SCENETXT.LZC` 過場）**
- [x] `python -m tools.wou lint --game all`：**0 錯誤**（全語料通過 `jf-openhuninn-2.1.ttf` 缺字、簡體、權威詞庫、動態佔位符驗證）
- [x] `python -m unittest discover -s tests -v`：**11/11 PASS**
- [x] `build/test_wou_zh_core.exe`：**6/6 PASS**（含 4 支 GOG EXE 雜湊守衛與 `ui_h` 查詢）

## 2. 最小回歸矩陣（`R01–R14`）
- [x] **R01** 無翻譯包／錯誤 EXE hash：安全拒絕掛鉤、英文完整可用
- [x] **R02** 破損翻譯包：乾淨拒絕並回退純英文
- [x] **R03** NPC 分支、紅字 keyword、動態 token（`$P/$N/$G/$Y/$Z/#0..9`）：與原版判定一致
- [x] **R04** Look、物品欄、裝備／隊伍欄：不遮蔽頭像與格位
- [x] **R05** 碰撞、機關、任務事件：原版 EXE 0 位元組修改，遊戲邏輯完全保留
- [x] **R06** 戰鬥／訊息與視窗重繪：視窗 1/2/3 不互相串用
- [x] **R07** 捲動、分頁、清除與軟體滑鼠游標：無殘字、游標覆蓋還原正常
- [x] **R08** 2×（640×400）與 4×（1280×800）高解析輸出與座標對齊
- [x] **R09** 繁中版存檔於純英文版完整互讀（SE & MD 均實機驗證 PASS）
- [x] **R10** Launcher（`SAVAGE.EXE` / `MARTIAN.EXE`）→ `GAME.EXE` Profile 切換與重置
- [x] **R11** MD VROOMM 覆寫段追蹤與穩定掛鉤
- [x] **R12** 缺字／超長譯文／無效字型安全回退英文
- [x] **R13** 同英文不同語境與跨作翻譯包隔離（SE/MD 不串譯）
- [x] **R14** 關閉翻譯（`-Mode en` / `WOU_ZH_ENABLED=0`）原版 GOG 檔案 0 變更、存檔正常

## 3. 選用 HUD 圖像標籤與互動體驗
- [x] 滑鼠點擊紅字關鍵詞（含防拷題多詞解答）
- [x] 底部 `F5–F9` 快捷關鍵詞列
- [x] Windows 中文輸入法直打別名轉譯（SE 171 組 / MD 185 組）
- [x] 選用高解析 HUD 標籤浮層（`WOU_ZH_HUD_LABELS=1` 預設開啟，可隨時 `-HudLabels:$false` 關閉）：MD 8 支黃銅拉桿直式中文標籤 ＋ SE 9 個石雕指令微標籤與懸停快捷鍵提示

## 4. 授權、權利與乾淨打包稽核
- [x] `python tools/baseline_audit.py audit-tracked`：**PASS**（0 違規）
- [x] `python tools/package_release.py --version v1.0.0-beta.1`：**PASS**（自動驗證零 GOG 原檔、零 `private/`、零侵權二進位，並產生 `SHA256SUMS.txt`）
- [x] `NOTICE.md` 涵蓋 EA 商標聲明、GPL-2.0（DOSBox-X）、SIL OFL 1.1（jf open 粉圓 2.1）、CC BY-SA 4.0（詞庫）
- [x] 不自動執行 `git push` 或對外發布，交由人類審核後決定

## 5. 正式版 (`v1.0.0`) 升級前唯一待辦
- [ ] 由人類玩家完成 SE 與 MD 各一次從新遊戲到結局的完整連續通關，確認無任何長支線語氣或版面微調需求後，即可去除 `-beta.1` 標記正式釋出 `v1.0.0`。
