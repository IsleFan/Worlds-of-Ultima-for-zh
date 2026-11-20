# P2 實機截圖索引與視覺檢核清單（`docs/phases/P2_SHOWCASE_INDEX.md`）

> 所有實機遊戲截圖均含原版遊戲視覺資產，依 `docs/ASSET_POLICY.md` 僅保存在 gitignored 私有目錄 `evidence/p2/`，不提交至 Git。

---

## 1. 截圖共用參數與重現指令

- **字型**：`jf-openhuninn-2.1.ttf`（透過本機 `config/local.json` 的 `font_path` 指定）
- **高解析繪製規格**：
  - **2× 標準模式**：輸出 `640×400`（客體邏輯座標 `320×200` × 2），FreeType `14 px` 字級、`16 px` 行高
  - **4× 高解析模式**：輸出 `1280×800`（客體邏輯座標 `320×200` × 4），FreeType `28 px` 字級、`32 px` 行高
- **三大視窗邏輯矩形（320×200 基準）**：
  - Window 1（肖像/裝備/隊伍面板）：SE/MD 右上視窗（僅對已譯標籤繪製緊密 `PanelLabelSpan`，不覆蓋圖示與肖像）
  - Window 2（對話視窗）：SE/MD 左側捲軸區（`20 cols × 18 rows` 邏輯格，換算為 2× `320×288 px` / 4× `640×576 px`）
  - Window 3（右下訊息紀錄視窗）：SE/MD 右下區（`16 cols × 8 rows` 邏輯格）
- **一鍵重現指令**：
  - 雙作全套 `C1–C6` 擷取：`python tools/p2_verify.py --game all --mode all`
  - 雙作回歸驗證（`R01`/`R02`/`R08`/`R09`/`R14`）：`python tools/p2_regression_test.py`

---

## 2. *The Savage Empire*（SE）實機截圖索引

| 編號 | 檔案（私有 `evidence/p2/se/`） | 解析度 / 倍率 | 場景與重點驗證項目 |
|---|---|---|---|
| **SE-C1** | `evidence/p2/se/se_C1_talk_intanya.png` | `640×400` (2×) | Intanya（NPC 33）開場對話與肖像名牌（`薩滿`），驗證繁中字形清晰度與肖像零遮擋 |
| **SE-C1b** | `evidence/p2/se/se_C1b_talk_triolo.png` | `640×400` (2×) | 第二位 NPC Triolo（NPC 9）互動對話（`job` / `tribe`）、紅字關鍵詞（`印坦亞(Intanya)`、`精靈(spirits)`）與右下紀錄（`aatr>交談-特里奧洛`） |
| **SE-C2** | `evidence/p2/se/se_C2_long_page_intanya.png` | `640×400` (2×) | **【重點必看】** Intanya 長段落多頁對話與捲動，含多組紅字關鍵詞（`蟻人(Myrmidex)`、`特里奧洛(Triolo)`、`吉米(Jimmy)`、`拉夫金(Rafkin)`、`精靈(spirits)`、`治療(heals)`）與藍字提示（`你說：job`、`你說：spirits`） |
| **SE-C3** | `evidence/p2/se/se_C3_inventory.png` | `640×400` (2×) | **【重點必看】** `F1` 裝備/背包面板（`裝: 0/17s`、`物: 0/34s`、`指令`），紙娃娃、小刀與 16 格裝備槽位零遮擋 |
| **SE-C4** | `evidence/p2/se/se_C4_look.png` | `640×400` (2×) | `Look` 察看物件/角色（`aatr>察看-`、`你看見特里奧洛。`），驗證 Look 語序重組（移除英文冠詞並補全句號） |
| **SE-C5** | `evidence/p2/se/se_C5_redraw_save.png` | `640×400` (2×) | 關閉對話切回隊伍介面（`特里奧洛`）、移動並執行存檔（`aatr>儲存進度？Y`），驗證零殘影與正常寫檔 |
| **SE-C6a** | `evidence/p2/se/se_C6a_4x_1280x800.png` | `1280×800` (4×) | **【4× 高解析對照】** 同 SE-C1 場景於 4× 原生 FreeType 28 px 渲染效果 |
| **SE-C6b** | `evidence/p2/se/se_C6b_english_fallback.png` | `640×400` (2×) | **【純英文回退對照】** `WOU_ZH_ENABLED=0` 原版英文畫面 |
| **SE-C6c** | `evidence/p2/se/se_C6c_raw_guest_vga.png` | `640×400` (2×) | **【原始客體對照】** `WOU_ZH_RAW_CAPTURE=1` 未合成前客體 VGA 畫面，驗證 `CON_DrawCharCb` 乾淨抑制且未留舊字殘影 |

---

## 3. *Martian Dreams*（MD）實機截圖索引

| 編號 | 檔案（私有 `evidence/p2/md/`） | 解析度 / 倍率 | 場景與重點驗證項目 |
|---|---|---|---|
| **MD-C1** | `evidence/p2/md/md_C1_talk_spector.png` | `640×400` (2×) | Talk Cycle #1：Spector（NPC 2）完整對話（`name` / `job` / `mars`）、肖像名牌（`史派克特`）與右下紀錄（`avatar>使用-舷窗`、`舷窗無法使用。`、`avatar>交談-史派克特`） |
| **MD-C2** | `evidence/p2/md/md_C2_long_nellie.png` | `640×400` (2×) | **【重點必看】** 跨 `Use`/`Rest` VROOMM overlay 切換後的 Talk Cycle #2：Nellie Bly（NPC 3）多段長文（`job` / `pulitzer`）、紅字關鍵詞（`布萊克威爾島(Blackwell)`）、名牌（`奈莉·布萊`）與未譯段落優雅英文回退 |
| **MD-C3** | `evidence/p2/md/md_C3_inventory.png` | `640×400` (2×) | **【重點必看】** `F1` 裝備/背包面板（`裝: 0/25s`、`物: 1/50s`、`指令`），紙娃娃、懷錶、16 格槽位與軟體手形游標完整無遮擋 |
| **MD-C4** | `evidence/p2/md/md_C4_look_use.png` | `640×400` (2×) | `Look` 與 `Use` 舷窗（`察看-`、`你看見舷窗。`、`avatar>使用-舷窗`、`舷窗無法使用。`） |
| **MD-C5** | `evidence/p2/md/md_C5_redraw_save.png` | `640×400` (2×) | 關閉對話切回隊伍介面（`史派克特`、`奈莉·布萊`）、移動並存檔（`avatar>儲存進度？Y`）與動態方向訊息（`你聽見東南方傳來動靜！`） |
| **MD-C6a** | `evidence/p2/md/md_C6a_4x_1280x800.png` | `1280×800` (4×) | **【4× 高解析對照】** Spector 開場與 `job` 對話於 4× 原生 FreeType 28 px 渲染效果 |
| **MD-C6b** | `evidence/p2/md/md_C6b_english_fallback.png` | `640×400` (2×) | **【純英文回退對照】** `WOU_ZH_ENABLED=0` 同場景原版英文畫面 |
| **MD-C6c** | `evidence/p2/md/md_C6c_raw_guest_vga.png` | `640×400` (2×) | **【原始客體對照】** `WOU_ZH_RAW_CAPTURE=1` 未合成前客體 VGA 畫面，驗證 Window 2 / 名牌區乾淨抑制 |

---

## 4. 回歸測試截圖索引（`evidence/p2/regression/`）

| 編號 | 檔案 | 驗證內容 |
|---|---|---|
| **R02** | `evidence/p2/regression/r02_se_corrupt_pack_fallback.png` | 故意載入格式損毀之 `.woupack` 時，版本/格式守門員拒絕套用並自動回退為原版英文 |
| **R09-SE** | `evidence/p2/regression/r09_se_en_reload.png` | SE 中文模式寫出之存檔於 `WOU_ZH_ENABLED=0` 純英文模式重新載入成功 |
| **R09-MD** | `evidence/p2/regression/r09_md_en_reload.png` | MD 中文模式寫出之存檔於 `WOU_ZH_ENABLED=0` 純英文模式重新載入成功 |

---

## 5. 人類目視審核檢核表

建議依下列順序快速審閱 6 張代表性實機截圖：

1. **SE 長段落對話與紅字關鍵詞**：`evidence/p2/se/se_C2_long_page_intanya.png`
2. **SE 裝備欄與系統紀錄**：`evidence/p2/se/se_C3_inventory.png`
3. **SE 4× 超清晰字體對照**：`evidence/p2/se/se_C6a_4x_1280x800.png`
4. **MD 跨 VROOMM 切換長段落對話**：`evidence/p2/md/md_C2_long_nellie.png`
5. **MD 裝備欄與 Look/Use 操作**：`evidence/p2/md/md_C4_look_use.png`
6. **MD 4× 超清晰字體對照**：`evidence/p2/md/md_C6a_4x_1280x800.png`
