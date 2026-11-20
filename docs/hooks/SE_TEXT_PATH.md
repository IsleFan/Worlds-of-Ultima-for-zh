# The Savage Empire (`SAVAGE/GAME.EXE`) Runtime Text Path Analysis

> **狀態**：P1 實機驗證 **PASS**（主遊戲 `SAVAGE/GAME.EXE`；`SAVAGE.EXE` launcher 列入 P4 補齊）
> **目標檔案**：`SAVAGE/GAME.EXE`（270,016 bytes，Version 1.6）
> **SHA-1**：`8d6c103d12fbe93d4fc4f4f74ccecbe571bca1a9`（與 `u6se-decompiled@d53afb0` 100% 一致）
> **SHA-256**：`19d1b76efdd14b70122d99b74243e37456602a34f8123644a37c2f0ef0ff2122`
> **私本證據檔**（gitignored）：`private/se_probe_result.json`、`private/se_p1_gameplay_report.json`、`private/se_text_events.jsonl`、`evidence/p0/se_p0_*.png`、`evidence/p1/se_p1_*.png`

---

## 1. 映像布局與版本辨識（無 VROOMM Overlays）

與 *Martian Dreams* 不同，`SAVAGE/GAME.EXE` 不使用 Borland VROOMM overlays，全部 53 個模組（3,240 relocations）皆常駐於傳統記憶體。兩次獨立實機量測（`se_probe_result.json` 與 `se_p1_gameplay_report.json`）取得完全一致之載入段與 17 處函式簽名：

| 邏輯段／模組 | 相對 `load_seg` | 實機段位址（`load_seg=0824`） | 性質 | 角色與版本指紋 |
|---|---:|---:|---|---|
| PSP | `-0010` | `0814` (`2068`) | DOS | 進程控制塊 |
| `console.c` | `+05D0` | `0DF4` | 常駐 | 全遊戲文字輸出、轉義展開、折行、分頁、繪字、捲動與輸入 |
| `object.c` | `+0A5D` | `1281` | 常駐 | `GetTileString` (`+39F8`)、`GetObjectString` (`+3A76`) |
| `status.c` | `+0E13` | `1637` | 常駐 | `STAT_ShowParty` (`+000A`)、`STAT_ShowPortrait` (`+0254`)、`STAT_ShowInventory` (`+0EC8`) |
| `talkdr.c` | `+0F8D` | `17B1` | 常駐 | `parse_statement` (`+1EEC`)、`TALK_MatchKeywords` (`+1FA8`)、`TalkDriver` (`+20C8`) |
| `FAR_DATA` (`msgs.c`) | `+2F65` | `3789` | 常駐 | 版本指紋：`3789:0000 == "critical!\n"`、`3789:03D6 == "Version 1.6\n"` |
| `DGROUP` (`DS`) | `+2FA6` | `37CA` | 常駐 | `CurClip` (`DS:03EC`)、`IsInConversation` (`DS:0A39`)、`TalkBuf` (`DS:6EF8`)、`TextWindows[4]` (`DS:B644`)、`VarInt` (`DS:B5FA`)、`VarStr` (`DS:B66E`)、`LinesBeforeMore` (`DS:B6B6`)、`TalkNpcs` (`DS:E682`)、`TalkInput` (`DS:E686`)、`Talk_PC` (`DS:E6EC`) |

**執行期版本 Guard（未知版本自動停用）**：
1. 啟動前核對磁碟 `SAVAGE/GAME.EXE` SHA-256（`19d1b76e...`）。
2. 執行期計算 `load_seg = DS - 0x2FA6`，驗證 `(load_seg + 0x2F65):0000 == "critical!\n"`、`:03D6 == "Version 1.6\n"`，以及所有目標 hook 前 10 bytes 簽名完全相符；任一不符即關閉中文 hook 並完全回退原版英文。

---

## 2. 已驗證 Hook 候選與 ABI 證據表

所有 17 個候選符號皆已於實機 `SAVAGE/GAME.EXE` 讀出機器碼並反組譯驗證（P1 皆為 read-only 觀測，不改寫暫存器與旗標；P2 原生 hook 原則上完整保存所有通用暫存器、段暫存器與 FLAGS）：

| 函式／符號 | 實機位址 (`load_seg=0824`) | 呼叫約定 | 前 10 bytes 簽名 | 關鍵參數／記憶體上下文 | 角色分類 |
|---|---|---|---|---|---|
| `TalkDriver` | `17B1:20C8` (`+0F8D:20C8`) | pascal far | `55 8B EC 83 EC 0E 56 57 8B 46` | 載入 `TALK.LZC` 至 `TalkBuf`（實機 `5588:0000`），設 `IsInConversation=1`、切 `TextWindows[2]` | **可 Hook（對話生命週期邊界）** |
| `parse_statement` | `17B1:1EEC` (`+0F8D:1EEC`) | pascal far | `55 8B EC 4C 4C EB 72 80 7E FF` | `DS:E682=TalkNpcs[0]`、`DS:E6EC=Talk_PC`、`DS:6EF8=TalkBuf`、`DS:B66E=VarStr` | **可 Hook（對話腳本語意來源）** |
| `TALK_MatchKeywords` | `17B1:1FA8` (`+0F8D:1FA8`) | pascal far | `55 8B EC 4C 4C 56 57 C7 46 FE` | 比對 `TalkKeyword` 與 `TalkInput`（`DS:E686`） | **觀測／不動（保留原版關鍵字判定）** |
| `CON_printf` | `0DF4:2DB9` (`+05D0:2DB9`) | **cdecl far** | `55 8B EC 83 EC 18 56 57 83 3E` | `[SS:SP+4..7]=far char* fmt`、`[SS:SP+8..]=args`、`DS:03EC=CurClip` | **可 Hook（系統／UI／察看／狀態輸出）** |
| `CON_putch` | `0DF4:2B58` (`+05D0:2B58`) | pascal far | `55 8B EC 83 EC 0A 56 57 83 3E` | 處理 `#`/`$`/`/`/`\`/`^`/`@`/`%`/`*`/`` ` ``；`*` 呼叫 `CON_getch()` | **可 Hook（對話文字展開與顯式分頁點）** |
| `CON_puts` | `0DF4:2D97` (`+05D0:2D97`) | pascal far | `55 8B EC EB 10 C4 5E 06 FF 46` | 逐字呼叫 `CON_putch` | **可 Hook（字串入口）** |
| `CON_putch0` | `0DF4:264F` (`+05D0:264F`) | pascal far | `55 8B EC 83 EC 08 56 57 83 3E` | `DS:B6B6=LinesBeforeMore`；滿頁時呼叫 `CON_getch()` | **需獨立處理（分頁同步點）** |
| `CON_DrawCharCb` | `0DF4:028B` (`+05D0:028B`) | pascal far | `55 8B EC 4C 4C 56 57 8B 7E 08` | 透過 `GrDriver` 繪製 8×8 glyph | **可 Hook（原英文抑制／fallback 閘道）** |
| `CON_ScrollUpCb` | `0DF4:02FD` (`+05D0:02FD`) | pascal far | `55 8B EC 4C 4C 56 57 8B 7E 0C` | `[SS:SP+10..4]=(x,y,w,h)` 捲動 8px | **可 Hook（高解析層同步捲動）** |
| `CON_setClip` / `CON_gotoxy` | `0DF4:25AD` / `0DF4:25E4` | pascal far | `55 8B EC 56 B8 FF FF ...` | 切換 `CurClip`（`TextWindows[0..3]`）與文字游標 | **可 Hook（視窗切換與清屏）** |
| `CON_gets` | `0DF4:2494` (`+05D0:2494`) | pascal far | `55 8B EC 4C 4C 56 57 C6 06 AD` | 玩家輸入英文關鍵字（獨立輸入緩衝） | **需獨立處理（保留原英文鍵盤輸入）** |
| `GetObjectString` / `GetTileString` | `1281:3A76` / `1281:39F8` | pascal far | `55 8B EC 4C 4C 56 57 8B 76 06` | `[SS:SP+4]=objNum`；自 `LOOK.LZC` 取得名稱 | **可 Hook（物件／地塊語意 ID）** |
| `STAT_ShowParty` / `STAT_ShowPortrait` / `STAT_ShowInventory` | `1637:000A` / `0254` / `0EC8` | pascal far | `55 8B EC ...` | 繪製 `TextWindows[1]`（隊伍、肖像、裝備欄） | **可 Hook（面板生命週期與 invalidation）** |

---

## 3. 實機文字樣本證據（對話、動態 Token、物件與察看、UI）

所有樣本皆取自 `private/se_p1_gameplay_report.json`、`private/se_text_events.jsonl`（共 **195 筆即時事件**：`128 CON_ScrollUpCb`、`55 CON_printf`、`10 parse_statement`、`1 GetObjectString`、`1 other`；另有 **80 筆 DOS I/O** 與 `CON_DrawCharCb` 執行追蹤 `PASS` @ `0DF4:0290`）與對應截圖（`evidence/p0/se_p0_04..08.png`、`evidence/p1/se_p1_01..03b.png`）：

1. **NPC 對話（Intanya, NPC 33 — 4 條獨立 `parse_statement` 實機捕捉，含關鍵字、分支與長段分頁）**：
   - 啟動狀態：`IsInConversation=1, npc=33, TalkBuf=5588:0000, LinesBeforeMore=16`。
   - 實機捕捉 `parse_statement`（`17B1:1EEC`）四組語意段落（皆附 `Talk_PC`、長度與變數狀態）：
     - `seq 97` (`Talk_PC=0x04FF`, `len=40`, 回應 `name`)：`"Long has the name Intanya been borne.&\n"`
     - `seq 109` (`Talk_PC=0x0537`, `len=107`, 回應 `job`, 含 `@spirits`/`@heals`)：`"Intanya is shaman to the Kurak tribe. Intanya consults the @spirits; he also @heals the ill and injured."`（見 `evidence/p1/se_p1_03b_intanya_job.png`）
     - `seq 125` (`Talk_PC=0x1349`, `len=34`, 回應 `eodon`, 含 `$P` 與 `$Z`)：`"$P must learn of $Z by himself.\n"`
     - `seq 137` (`Talk_PC=0x131A`, `len=43`, 回應 `bye`, 含 `$P`)：`"May the spirits protect you, $P Ava-Tar.\n"`
   - 另於開場通過原版手冊問答（`Talk_PC=0x1D2E` 測驗分支）並進入 Eodon 村落（見 `evidence/p1/se_p1_01..03.png`）。
2. **動態 Token 實例（實機記憶體驗證）**：
   - `VarStr_P`（`$P`, `DS:B66E + 25*2`）：實機讀出角色名 `"aatr"` 並動態展開於 Intanya 對話（`TALK.LZC` 共出現 420 次）。
   - `VarStr_N`（`$N`, `DS:B66E + 23*2`）：實機讀出 `"Intanya"`（`TALK.LZC` 共出現 61 次）。
   - `$Z`（玩家剛輸入之關鍵字回聲）：實機於 `seq 125` (`Talk_PC=0x1349`) 驗證（`TALK.LZC` 共出現 21 次）。
   - `@keyword` 高亮標記：實機確認 `@Triolo`、`@Jimmy`、`@Rafkin`、`@spirits`、`@heals` 皆以紅色繪出（`TALK.LZC` 共出現 762 次）。
   - 其餘 SE 轉義統計：`$Y` (33)、`\` (23)、`#0` (17)、`#1` (8)、`*` (5)、`$9` (5)、`#2` (4)、`/` (3)、`$A` (2)、`#3` (2)。
3. **物件名稱與察看（Look）實例**：
   - 於 Eodon Kurak 村落小屋內執行 `l` → `up` → `enter`，實機連續捕捉：`CON_printf` `"%s-"` (`"Look"`, `window 3`) → `"You see "` → `"a "` → **`GetObjectString(objNum=1060)`** (`1281:3A76`) → `CON_printf` `"skin"`（`fmt_ptr=37CA:E60C`，證明 `GetObjectString` 回傳靜態 DGROUP 緩衝區）→ `".\n"`（見 `evidence/p0/se_p0_06_look.png`）。
4. **狀態／隊伍／裝備欄（Inventory / Party）與系統動態訊息實例**：
   - 主畫面 `TextWindows[1]`：`CON_printf` `'%3d\n'`、`'%s\n'`（`aatr` 58、`Triolo` 68，見 `evidence/p0/se_p0_04_main_map.png`）。
   - 按 `F1` 切換至裝備欄：`E:`、`I:`、`%d%/%ds`（`0/17s`、`0/34s`）、`%s`（`CMND`）（見 `evidence/p0/se_p0_05_inventory.png`）。
   - 存檔與動態環境訊息：`Ctrl+S` 捕捉 `FAR_DATA`（`3789:014F`）`"Save game? "` → `Y`；以及動態方向訊息 `3789:0162` `"You hear something to the %s!\n"`（`arg0_str="Southwest"`，見 `evidence/p0/se_p0_08_save.png`）。

---

## 4. 文字視窗幾何、重繪／清除／捲動／游標生命週期

`TextWindows[4]` 位於 `DS:B644`（每個 `struct tClipInfo` 9 bytes），在 320×200 邏輯畫面中與 MD 完全同構：

| 視窗 | 位址 | Cell `(x, y, w, h)` | 320×200 邏輯像素框 | 2× (`640×400`) | 4× (`1280×800`) | 背景色 (`bg`) | 實機用途與生命週期 |
|---|---|---|---|---|---|---:|---|
| `TextWindows[0]` | `DS:B644` | `(0, 0, 40, 25)` | `(0, 0, 320, 200)` | `(0, 0, 640, 400)` | `(0, 0, 1280, 800)` | `72` | 全螢幕 |
| `TextWindows[1]` | `DS:B64D` | `(23, 1, 16, 13)` | `(184, 8, 128, 104)` | `(368, 16, 256, 208)` | `(736, 32, 512, 416)` | `72` | 狀態／隊伍／肖像／裝備欄；切換面板時整塊清除重繪 |
| `TextWindows[2]` | `DS:B656` | `(2, 3, 18, 16)` | `(16, 24, 144, 128)` | `(32, 48, 288, 256)` | `(64, 96, 576, 512)` | `72` | 對話覆蓋窗；結束對話即重繪地圖並撤除高解析文字層 |
| `TextWindows[3]` | `DS:B65F` | `(23, 16, 16, 8)` | `(184, 128, 128, 64)` | `(368, 256, 256, 128)` | `(736, 512, 512, 256)` | `72` | 右下角訊息捲動紀錄；每次捲動觸發 `CON_ScrollUpCb(23,16,16,8)` |

**關鍵生命週期與已知異常**：
- **共享腳本與異常 Opcode**：`TALK.LZC` 共 68 個腳本（2,558 段、2,490 獨立段、236,392 字元、最長段 274 字元）。經靜態核對，scripts 62–72（11 個部族）各由 8 位部族 NPC 共享（`0x40..0x97`），scripts 73–76 由臨時生物共享；script 54（NPC 56 / `0x38` Kunawo）含原版異常 `bad_let` 編碼，P3 抽取器必須以原樣保留並明確記錄，不可靜默跳過。
- **背景與滑鼠游標**：`TextWindows[1..3]` 皆為單色底（`bg=72`，以即時讀取 VGA DAC 調色盤為準），滑鼠指標由 `GrDriver` 軟體繪製，P2 須確保高解析文字層不遮蓋滑鼠游標且於面板／對話切換時立即 invalidate。
- **未標定項目（列入 P4）**：`SAVAGE.EXE` 開場與創角文字（`TXTJUST`/`TXTPRINT`）與圖形內嵌標題文字列入 P4，不阻塞 P2 主遊戲三情境 PoC。
