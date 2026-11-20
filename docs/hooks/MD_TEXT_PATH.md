# Martian Dreams (`MARTIAN/GAME.EXE`) Runtime Text Path & VROOMM Overlay Analysis

> **狀態**：P1 實機驗證 **PASS**（主遊戲 `MARTIAN/GAME.EXE`；`MARTIAN.EXE` launcher 列入 P4 補齊）
> **目標檔案**：`MARTIAN/GAME.EXE`（341,712 bytes）
> **SHA-1**：`6b6b91fd6291d6d4d7b91615e5b6333c3e2b68a8`（與 `u6md-decompiled@a2d2683` 100% 一致）
> **SHA-256**：`c96758de1fb64ed223ca818762c82039d9420adca1a9d6a06a95ee9c515df8f3`
> **私本證據檔**（gitignored）：`private/md_probe_result.json`、`private/md_p1_gameplay_report.json`、`private/md_text_events.jsonl`、`evidence/p0/md_p0_*.png`、`evidence/p1/md_p1_*.png`

---

## 1. 映像布局、版本辨識與常駐／Overlay 分界

`MARTIAN/GAME.EXE` 使用 Borland Turbo C++ 1.01 + VROOMM（Virtual Real-Time Object-Oriented Memory Manager）overlay 機制，包含 **17 個 overlay 模組**（`FBOV` 區段，常駐 stub 段位於相對 `load_seg + 2F52` 至 `2FA1`）。

**關鍵發現**：
1. 整個文字輸出核心（`console.c`、`status.c`、`object.c`、`objcmd.c`、`gfx.c`、`MSGS.ASM`）皆為**常駐模組**，永不被 VROOMM 卸載。
2. 所有 overlay 模組的 `_DATA`（包含 `IsInConversation`、`TalkNpcs`、`Talk_PC`、`LinesBeforeMore`、`VarStr`）皆位於**常駐 DGROUP**（`DS = load_seg + 2FAB`），與 overlay 程式碼所在的浮動 RAM 段分離。
3. 兩次獨立實機量測（`md_probe_result.json` 與 `md_p1_gameplay_report.json`）均取得一致的載入基底與簽名：

| 邏輯段／模組 | 相對 `load_seg` | 實機段位址（`load_seg=0824`） | 性質 | 角色與版本指紋 |
|---|---:|---:|---|---|
| PSP | `-0010` | `0814` (`2068`) | DOS | 進程控制塊 |
| `objcmd.c` | `+047A` | `0C9E` | 常駐 | 察看／指令敘述組裝（`You see `、`a `、物件名） |
| `object.c` | `+1B09` | `232D` | 常駐 | `GetTileString` (`+46E4`)、`GetObjectString` (`+4759`) |
| `status.c` | `+2077` | `289B` | 常駐 | 隊伍／狀態／裝備／肖像欄（`TextWindows[1]`） |
| `console.c` | `+2238` | `2A5C` | 常駐 | 全遊戲文字輸出、折行、分頁、繪字、捲動與輸入 |
| `_OVRTEXT_` | `+2B21` | `3345` | 常駐 | Borland VROOMM Overlay Manager（`INT 3Fh` 處理器） |
| `FAR_DATA` (`MSGS.ASM`) | `+2BB4` | `33D8` | 常駐 | 版本指紋：`33D8:0000 == "critical!\n"` |
| `stub_rest` (`rest.c`) | `+2F7C` | `37A0` | 常駐 Stub | Overlay `FBOV` 偏移 `0x0489C0`（size `0x0B3D`, 4 entries） |
| `stub_talk` (`talk.c`) | `+2F83` | `37A7` | 常駐 Stub | Overlay `FBOV` 偏移 `0x049830`（size `0x1700`, 9 entries） |
| `stub_talkdr` (`talkdr.c`) | `+2F88` | `37AC` | 常駐 Stub | Overlay `FBOV` 偏移 `0x04B0A0`（size `0x1F6B`, 8 entries） |
| `stub_use1..3` | `+2F8D`/`+2F98`/`+2FA1` | `37B1`/`37BC`/`37C5` | 常駐 Stub | 物件互動與書籍閱讀（`UseRead` → `MDTEXT.LZC`） |
| `DGROUP` (`DS`) | `+2FAB` | `37CF` | 常駐 | 全域狀態、`TextWindows[4]`、`CurClip`、`VarStr`、`TalkNpcs` |

**執行期版本 Guard（未知版本自動停用）**：
1. 啟動前核對磁碟 `MARTIAN/GAME.EXE` SHA-256（必須完全符合白名單 `c96758de...`）。
2. 執行期驗證 `load_seg = DS - 0x2FAB` 後，檢查 `(load_seg + 0x2BB4):0000` 為 `"critical!\n"` 且關鍵常駐函式（`CON_printf`、`CON_putch0`、`GetObjectString`）與 `stub_talkdr:0000`（`CD 3F`）前 10 bytes 簽名完全相符；任何不符即回退純原版英文。

---

## 2. Borland VROOMM Overlay 生命週期與實機證據

### 2.1 常駐 Stub Header 結構（實機驗證）

每個 VROOMM overlay 對應一個常駐 stub 段，開頭 32 bytes 為 header，緊接著每筆 5 bytes 的進入點跳板（`CD 3F <off_lo> <off_hi> 00`）。實機讀取 `stub_talk`（`37A7`）與 `stub_talkdr`（`37AC`）於四個階段的變化如下：

| Header Word | Offset | 初始值 (`talkdr` @ `37AC`) | Talk 1 中 (`Spector`) | Use/Rest 後 | Talk 2 中 (`Nellie Bly`) | 實機證明語意 |
|---|---:|---|---|---|---|---|
| `word[0]` | `+0x00` | `3FCD` | `3FCD` | `3FCD` | `3FCD` | `INT 3Fh` stub 簽名 |
| `word[2..3]` | `+0x04` | `B0A0 0004` | `B0A0 0004` | `B0A0 0004` | `B0A0 0004` | `GAME.EXE` 檔內位移 `0x04B0A0` |
| `word[4]` | `+0x08` | `1F6B` | `1F6B` | `1F6B` | `1F6B` | Overlay code 長度（8,043 bytes） |
| `word[6]` | `+0x0C` | `0008` | `0008` | `0008` | `0008` | Stub 進入點數量（8 筆） |
| **`word[8]`** | **`+0x10`** | **`0000`** | **`4942`** | **`4942`** | **`4942`** | **目前載入之 RAM 段位址（`0000` = 未載入／已卸載）** |
| `word[9]` | `+0x12` | `37B1` | `37B1` | `37B1` | `37B1` | 下一個 stub 段（`stub_use1`） |
| `word[13]` | `+0x1A` | `0000` | `0000` | `0000` | `0104` | VROOMM 狀態／LRU 旗標 |
| `word[14]` | `+0x1C` | `0000` | `0000` | `3776` | `3776` | 已載入 overlay 鏈結指標 |

**交叉驗證**：
- DOS I/O 追蹤（`md_p1_gameplay_report.json`，共 120 筆 DOS I/O、12 筆 `GAME.EXE` overlay 讀取）：
  - Event 1–4：`_OVRTEXT_`（`3345:027F`/`028A`）開啟 `C:\MARTIAN\GAME.EXE`，讀取 MZ header 與 `FBOV` overlay 表頭（`offset=271024`, 16 bytes）。
  - Event 6–8：`_OVRTEXT_`（`3345:0189`/`03F4`）自 `offset=271040` 讀取 `17,440` bytes 進 RAM 段 `18385`（**`0x47D1`**），與 `stub_talk` 的 `word[8] = 47D1` 及 `CON_printf` 實機返回位址 `caller_cs_ip = 47D1:0391` 完全吻合！
- 同理，`talkdr.c` 載入後 `stub_talkdr+0x10 = 4942`，後續 `CON_printf` 實機返回位址全數位於 `4942:1ACA`、`4942:1AFC`、`4942:1B70`、`4942:1B95`、`4942:18B9`、`4942:1EC1`、`4942:1F51`。

### 2.2 關鍵陷阱：TLINK 同 Overlay 內部呼叫最佳化

實機證實：
- `TalkDriver_STUB`（`37AC:0034` → `talkdr+1932`）於兩次對話中總計命中 **4 次**（外部模組 `talk.c` 跨 overlay 呼叫 `TalkDriver` 必經 stub）。
- **`parse_statement_STUB`（`37AC:0025` → `talkdr+1756`）命中 0 次**！原因：Borland TLINK 會將同一 overlay（`talkdr.c`）內的 `far` 呼叫最佳化為 `nop / push cs / call near`，不經過 `stub_talkdr:0025`。

**VROOMM-Safe Hook 設計結論**：
1. **禁止**在固定 RAM 段硬編 `parse_statement` 斷點，也不可依賴 `parse_statement_STUB`。
2. 正確策略採**雙層常駐 + 動態位址解析**：
   - **常駐攔截層**：直接掛鉤常駐 `console.c`（`CON_printf`、`CON_putch`、`CON_putch0`、`CON_DrawCharCb`、`CON_ScrollUpCb`）與常駐 `object.c`（`GetObjectString`、`GetTileString`），並直接從**常駐 DGROUP** 讀取 `IsInConversation`（`DS:2805`）、`TalkNpcs[0]`（`DS:ECA4`）、`Talk_PC`（`DS:ECDC`）、`VarStr`（`DS:EBFA`）——無論 overlay 怎麼搬移或卸載皆 100% 穩定。
   - **Overlay 語意入口追蹤**：於常駐 `TalkDriver_STUB`（`stub_talkdr:0034`）進入或 `_OVRTEXT_` 完成 overlay 載入時，讀取 `loaded_seg = mem_readw(stub_talkdr, 0x10)`，動態比對執行位址 `CS == loaded_seg && IP == 0x1756`（`parse_statement`），並以 `(stub_seg, loaded_seg, word13)` 作為 overlay identity/generation；當 `loaded_seg == 0` 或變更時自動重綁，絕不把舊 RAM 段位址誤用於其他 overlay。
   - *備註*：本次短程兩輪對話中，VROOMM 預設緩衝區足以同時容納 `talk` 與 `talkdr`，因此 `talkdr` 尚未在兩輪間被逐出；P2 回歸項目 `R11` 將另以密集切換 `cutscene`/`useact1..3`/`rest` 或縮限 overlay 緩衝區強制驗證卸載後重新載入至不同 RAM 段。

---

## 3. 已驗證 Hook 候選與 ABI 證據表

以下皆經 `md_probe_result.json`（13 個常駐簽名 + 6 個 stub 簽名）與 `md_p1_gameplay_report.json`（125 筆即時事件）雙重實機驗證（執行期皆為 read-only 觀測，未修改 guest 暫存器或旗標；P2 原生 hook 原則上完整保存所有通用暫存器、段暫存器與 FLAGS）：

| 函式／符號 | 實機位址 (`load_seg=0824`) | 呼叫約定 | 前 10 bytes 簽名 | 關鍵參數／記憶體上下文 | 實機命中次數（P1） | 角色分類 |
|---|---|---|---|---|---:|---|
| `TalkDriver_STUB` | `37AC:0034` (`+2F88:0034`) | pascal far (stub) | `CD 3F 32 19 00 ...` | `[SS:SP+4]=npcObj`, `[SS:SP+6]=speaker`; `stub+0x10` → `4942` | 4 | **可 Hook（對話邊界與 overlay 段解析）** |
| `parse_statement` | `(stub_talkdr+0x10):1756` | pascal far (ovl) | `55 8B EC ...` | `DS:ECA4=TalkNpcs[0]`, `DS:ECDC=Talk_PC`, `DS:2805=IsInConversation` | 經動態解析 | **可 Hook（腳本語意段落來源）** |
| `CON_printf` | `2A5C:33F8` (`+2238:33F8`) | **cdecl far** | `55 8B EC 83 EC 18 56 57 83 3E` | `[SS:SP+4..7]=far char* fmt`, `[SS:SP+8..]=args`, `DS:1BDB=CurClip` | 68 | **可 Hook（系統／UI／察看／狀態格式化輸出）** |
| `CON_putch` | `2A5C:3197` (`+2238:3197`) | pascal far | `55 8B EC 83 EC 0A 56 57 83 3E` | 轉義碼 `#`/`$`/`@`/`\`/`/`/`*`；`*` 觸發 `CON_WaitKeyOrClick` | 經由呼叫鏈 | **可 Hook（對話轉義與顯式分頁偵測）** |
| `CON_putch0` | `2A5C:2CAC` (`+2238:2CAC`) | pascal far | `55 8B EC 83 EC 08 56 83 3E 96` | `DS:EC42=LinesBeforeMore`；滿頁暫停於 `CON_WaitKeyOrClick` | 經由呼叫鏈 | **需獨立處理（分頁同步點）** |
| `CON_DrawCharCb` | `2A5C:02FF` (`+2238:02FF`) | pascal far | `55 8B EC 4C 4C 56 57 8B 7E 08` | 繪製 8×8 glyph 至 VGA | 已驗簽名 | **可 Hook（原英文抑制／fallback 閘道）** |
| `CON_ScrollUpCb` | `2A5C:0371` (`+2238:0371`) | pascal far | `55 8B EC 4C 4C 56 57 8B 7E 0C` | `[SS:SP+10..4]=(x,y,w,h)` 捲動 8px | 45 | **可 Hook（高解析層同步捲動訊號）** |
| `CON_setClip` / `CON_gotoxy` | `2A5C:2C0A` / `2A5C:2C41` | pascal far | `55 8B EC 56 B8 FF FF ...` | 切換 `CurClip` (`DS:1BDB`) 與文字游標 | 已驗簽名 | **可 Hook（視窗切換與清屏訊號）** |
| `CON_gets` | `2A5C:2AF1` (`+2238:2AF1`) | pascal far | `55 8B EC 4C 4C 56 57 C6 06 8C` | 玩家輸入英文關鍵字（獨立輸入緩衝，不與 `LineBufChars` 混淆） | 已驗簽名 | **需獨立處理（保留原英文鍵盤輸入）** |
| `GetObjectString` | `232D:4759` (`+1B09:4759`) | pascal far | `55 8B EC 4C 4C 56 57 8B 76 06` | `[SS:SP+4]=objNum`；回傳 `LOOK.LZC` 物件名稱 | 8 | **可 Hook（物件名稱語意 ID）** |
| `STAT_ShowParty` / `STAT_ShowPortrait` | `289B:009D` / `289B:03F1` | pascal far | `55 8B EC ...` | 繪製 `TextWindows[1]`（隊伍、裝備、肖像） | 已驗簽名 | **可 Hook（面板生命週期與 invalidation）** |

---

## 4. 實機文字樣本證據（對話、動態 Token、物件與察看、UI）

所有樣本皆取自 `private/md_p1_gameplay_report.json`、`private/md_text_events.jsonl` 與對應截圖（`evidence/p0/md_p0_01..07.png`、`evidence/p1/md_p1_04..06.png`）：

1. **NPC 對話（兩輪獨立對話與跨 overlay 切換）**：
   - **Talk Cycle #1（`Spector`, NPC 2）**：`TalkDriver_STUB` (`37AC:0034`, `npcObj=2`) → `IsInConversation=1, TalkNpcs[0]=2, Talk_PC=0x0036, LinesBeforeMore=16`。`CON_printf` 於 `window 2` 印出 `You see `（caller `4942:1ACA`）、`\nYou say:`（`4942:1B70`）、回答 `name` / `job` 長句跨行對話（見 `evidence/p1/md_p1_04_talk1.png`、`md_p1_05_talk1_job.png`）與 `\n\nPress any key...`（`4942:1EC1`）。
   - **Talk Cycle #2（`Nellie Bly`, NPC 3）**：在執行 `Use`（`porthole` → `"porthole can't be used.\n"`, caller `2DBB:0601`）與 `Rest` 操作後啟動，再次命中 `TalkDriver_STUB`（`npcObj=3`），成功於 `window 2` 顯示 Nellie Bly 對話（見 `evidence/p1/md_p1_06_talk2.png`）。
   - 註：本次實機已取得超過 3 句實際 NPC 對話（Spector 開場、`name`、`job`、`bye` 與 Nellie Bly 開場），且皆由 `TALK.LZC`（99 scripts、4,133 段、360,908 字元、最長段 428 字元）驅動。
2. **動態 Token 實例（實機記憶體驗證）**：
   - `VarStr_P` (`$P`, `DS:EBFA + 25*2`) = `"avatar"`（於 `md_talk_1_state` 實機讀出；`TALK.LZC` 共出現 209 次）。
   - `VarStr_N` (`$N`, `DS:EBFA + 23*2`) = `"Spector"`（實機讀出；NPC 動態名稱）。
   - `VarStr_G` (`$G`, `DS:EBFA + 16*2`) = `"Sir"`（性別稱謂 token，MD 專屬；`TALK.LZC` 共出現 168 次）。
   - 其餘 MD 轉義統計：`@keyword` (1,183)、`#0` (64)、`\` (56)、`#1` (28)、`$Y` (14)、`$T` (1)、`/` (1)。
3. **物件名稱與察看（Look）實例**：
   - 執行 `l` → `down` → `enter` 察看周圍物件，實機連續捕捉：`CON_printf` `"%s-"` (`"Look"`, `window 3`) → `GetObjectString(objNum=965)` → `CON_printf` `"You see "` (`0C9E:0789`) → `"a "` (`0C9E:044F`) → `"porthole"` (`0C9E:0991`) → `".\n"` (`0C9E:099D`)（見 `evidence/p0/md_p0_03_look.png`）。
   - 互動測試：`Use` `porthole` → `CON_printf` `"%s can't be used.\n"` (`arg0_str="porthole"`, `window 3`)。
4. **狀態／裝備欄（Inventory / Party）實例**：
   - 按 `F1` 後 `status.c` (`289B`) 於 `window 1` 連續呼叫 `CON_printf`：`"%s\n"` (`"avatar"`)、`"E:"`、`"I:"`、`"%d%/%ds"`（負重）、`"%s"` (`"CMND"`)（見 `evidence/p0/md_p0_02_inventory.png`）。

---

## 5. 文字視窗幾何、重繪／清除／捲動／游標生命週期

`TextWindows[4]` 位於常駐 `DS:EBD0`（每個 `struct tClipInfo` 9 bytes），在 320×200 邏輯畫面中的精確幾何如下：

| 視窗 | 位址 | Cell `(x, y, w, h)` | 320×200 邏輯像素框 | 2× (`640×400`) | 4× (`1280×800`) | 背景色 (`bg`) | 實機用途與生命週期 |
|---|---|---|---|---|---|---:|---|
| `TextWindows[0]` | `DS:EBD0` | `(0, 0, 40, 25)` | `(0, 0, 320, 200)` | `(0, 0, 640, 400)` | `(0, 0, 1280, 800)` | `220` | 全螢幕（極少用於主遊戲） |
| `TextWindows[1]` | `DS:EBD9` | `(23, 1, 16, 13)` | `(184, 8, 128, 104)` | `(368, 16, 256, 208)` | `(736, 32, 512, 416)` | `220` | 狀態／隊伍／肖像／裝備欄；切換面板時整塊 `GR_FILL_RECT` 重清重畫 |
| `TextWindows[2]` | `DS:EBE2` | `(2, 3, 18, 16)` | `(16, 24, 144, 128)` | `(32, 48, 288, 256)` | `(64, 96, 576, 512)` | `220`（夢境 `7`） | 對話／書籍（`MDTEXT.LZC`）／休息覆蓋窗；結束對話即重繪底層地圖並撤除覆蓋層 |
| `TextWindows[3]` | `DS:EBEB` | `(23, 16, 16, 8)` | `(184, 128, 128, 64)` | `(368, 256, 256, 128)` | `(736, 512, 512, 256)` | `220` | 右下角訊息捲動紀錄；每次捲動觸發 `CON_ScrollUpCb(23,16,16,8)` |

**關鍵生命週期與風險控制**：
- **背景重建**：`TextWindows[1..3]` 皆為純色底（由 `CurClip->bg` 索引目前 VGA 調色盤），進入夢境時調色盤與 `bg` 索引會切換，因此高解析層底色必須**即時讀取 `CurClip->bg` 對應之 VGA DAC RGB**，不可寫死固定色碼。
- **滑鼠游標與遮擋**：原版滑鼠指標由 `GrDriver` 軟體繪製於 320×200 VGA framebuffer，並於繪字前後隱藏／恢復。若高解析文字層在 `RENDER_EndUpdate()` 合成，滑鼠指標若直接疊在 VGA 幀上可能被高解析文字遮住；P2 必須讀取 `GAME.EXE` 滑鼠游標位置（或讓高解析文字層在游標處保留／重繪高解析游標），並列為 P2 驗收項 `C5` 實測。
- **Keyword 輸入緩衝分離**：`CON_gets`（`2238:2AF1`）獨立收集玩家按鍵並透過 `CON_EchoChar` 回顯於 `You say:` 後，與 `parse_statement` 的腳本輸出緩衝分離，可保持原版英文關鍵字判定不變，同時在旁呈現繁中關鍵字提示（`@keyword` 高亮保留原文或中英對照，確保玩家不卡關）。
- **分頁（`LinesBeforeMore`）**：`CON_putch0` 依英文折行遞減 `LinesBeforeMore`（`DS:EC42`），滿頁時呼叫 `CON_WaitKeyOrClick()`。P2 採高解析繁中獨立排版時，需由 host 層協調 `LinesBeforeMore` 與顯式 `*` / `OP_WAIT` 暫停，避免中英文行數差異導致過早分頁或超框截斷。
- **未標定項目（列入 P4）**：`MARTIAN.EXE` 開場與創角文字（`SCENETXT.LZC`、`TXTJUST`/`TXTCHAR`）、圖形內嵌字（`MDMENU.LZC`、`TITLE.LZC` 等）與 `MDTEXT.LZC` 書籍排版細節，均不納入 P2 主遊戲三情境宣稱範圍。
