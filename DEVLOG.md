## 2026-11-29

### 修改內容（Changes）
- Fork `pmanyeh/Worlds-of-Ultima-for-zh` → `IsleFan/Worlds-of-Ultima-for-zh`，clone 至 `~/Games/Worlds-of-Ultima-for-zh`
- `scripts/play_wou_zhtw.sh`：GOG 資料夾自動偵測新增 `~/GOG Games`、`~/Games`、專案資料夾的上一層；候選目錄必須真的含 `SAVAGE/`／`MARTIAN/` 才採用
- `開始遊玩_創世紀外傳繁中版.command`：
  - Tk 偵測額外檢查 Homebrew 版本化 Python（`/opt/homebrew/opt/python@3.1x`），配合 `brew install python-tk@3.x`
  - 終端機選單找不到遊戲（exit 2）時，提示輸入／拖曳資料夾路徑，寫入 `config/local.json` 後重新啟動

### 問題與解法（Problems & Solutions）
- 症狀：Mac 雙擊 `.command` 無法進入遊戲
- 根因：Homebrew Python 3.15 沒有 `_tkinter` → 退回終端機選單；終端機選單無法設定遊戲資料夾，自動偵測只找 `~/GOG Games/Martian Dreams` 等固定名稱，找不到 `~/Games/MARTIAN` → 直接 `[ERROR]` 結束
- 系統 `/usr/bin/python3`（3.9／Tk 8.5）雖可 import tkinter，但 GUI 畫面大半空白，因此不納入候選
- 實測（v1.0.0-beta.1 macOS 包 + 修正腳本）：SE 自動偵測、MD 拖曳路徑、第二次沿用 `local.json` 皆成功啟動 DOSBox-X；`python3 -m unittest discover -s tests` 15 項通過

### 修改內容（追加：偵測 /Applications 的 GOG .app）
- `scripts/play_wou_zhtw.sh`：優先偵測 `/Applications/*.app`、`~/Applications/*.app` 內的 `Contents/Resources/game/<SAVAGE|MARTIAN>/GAME.EXE`（GOG macOS 版安裝結構）
- `開始遊玩_創世紀外傳繁中版.command`：找不到時改用 Finder 資料夾選擇視窗（`osascript choose folder`），取消即結束；無 osascript 才退回手動輸入路徑；輸入 .app 路徑會自動轉成內部 game 目錄；`--game-dir` 選取結果放在 `"$@"` 之後以確保生效
- 只改 macOS 檔案；Windows `.bat`／`.ps1` 未動

### 問題與解法（追加）
- 兩個 .app 內 EXE 的 SHA-256 與 GOG 白名單一致
- 實測：假 HOME（排除 ~/Games）下 SE／MD 皆從 .app 取得目錄並啟動；osascript 替身模擬「選擇」→ 寫入 local.json 並啟動、「取消」→ 顯示已取消並結束；unittest 15 項通過

### 待辦事項（TODO）
- 尚未 commit／push
- 真實的 Finder 選擇視窗只以替身測試，未手動點選驗證
- GUI 啟動器（`tools/wou_launcher.py` 的 `probe_game_dir`）未套用相同自動偵測，仍需在「遊戲設定」手動選資料夾
- 未在遊戲內實際遊玩驗證中文字層（只確認啟動、字型載入與 `ACTIVATED LAUNCHER`）
