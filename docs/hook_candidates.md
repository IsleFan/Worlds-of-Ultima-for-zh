# Hook Candidates Inventory (`docs/hook_candidates.md`)

> P0 靜態反編譯研究與符號候選清單（對應固定參考 commit：`u6se-decompiled@d53afb0`、`u6md-decompiled@a2d2683`）。所有偏移皆為 MZ load image 內之相對 `FRAME:OFFSET`（實際執行期位址為 `(load_seg + FRAME):OFFSET`，`DGROUP = load_seg + DGROUP_DELTA`）。實機驗證結果詳見 [SE_TEXT_PATH.md](hooks/SE_TEXT_PATH.md) 與 [MD_TEXT_PATH.md](hooks/MD_TEXT_PATH.md)。

## 1. Savage Empire (`SAVAGE/GAME.EXE`, SHA-1 `8d6c103d...`, DGROUP `+2FA6`)

無 VROOMM overlay，所有模組皆常駐（53 模組）。

| 層級 | 函式／資料符號 | 映像偏移 (`FRAME:OFFSET` / `DS:OFFSET`) | 呼叫約定 | 角色與觀察重點 |
|---|---|---|---|---|
| 對話入口 | `TALK_talkTo` | `0F79:00E0` | pascal | 對話命令前置檢查與 NPC 名稱印出 |
| 對話主控 | `TalkDriver` | `0F8D:20C8` | pascal | 載入 `TALK.LZC` 至 `TalkBuf`、切換 `TextWindows[2]`、主輸入迴圈 |
| 腳本執行 | `parse_statement` | `0F8D:1EEC` | pascal | 逐 byte 執行腳本文字（`< 0x80` 送 `CON_putch`）與 opcode |
| 關鍵字比對 | `TALK_MatchKeywords` | `0F8D:1FA8` | pascal | 比對 `TalkKeyword` 與玩家輸入 `TalkInput` |
| 格式化輸出 | `CON_printf` | `05D0:2DB9` | **cdecl** | 系統訊息、UI 標籤、察看、戰鬥、狀態欄（`format` 為 `far *`） |
| 轉義字元層 | `CON_putch` / `CON_puts` | `05D0:2B58` / `05D0:2D97` | pascal | 解析 `#`、`$`、`/`、`\`、`^`、`@`、`%`、`*`、`` ` `` |
| 折行與分頁 | `CON_putch0` | `05D0:264F` | pascal | `LineBufChars` 緩衝、自動折行、滿頁 `LinesBeforeMore == 0` 暫停 |
| 低階繪字／捲動 | `CON_DrawCharCb` / `CON_ScrollUpCb` | `05D0:028B` / `05D0:02FD` | pascal | 透過 `GrDriver` 繪製 8×8 glyph 與捲動 8px |
| 文字輸入 | `CON_gets` / `CON_EchoChar` | `05D0:2494` / `05D0:0F0E` | pascal | 對話關鍵字輸入與回顯（獨立於 `LineBufChars`） |
| 視窗切換 | `CON_setClip` / `CON_gotoxy` | `05D0:25AD` / `05D0:25E4` | pascal | 切換 `CurClip`（`TextWindows[0..3]`）與文字游標座標 |
| 物件／地塊名 | `GetObjectString` / `GetTileString` | `0A5D:3A76` / `0A5D:39F8` | pascal | 自 `LOOK.LZC` 解壓取得物件／地塊名稱 |
| 狀態與裝備欄 | `STAT_ShowParty` / `STAT_ShowPortrait` / `STAT_ShowInventory` | `0E13:000A` / `0E13:0254` / `0E13:0EC8` | pascal | `TextWindows[1]`（狀態／隊伍／肖像／裝備欄）繪製 |
| 遠端訊息段 | `FAR_DATA` (`msgs.c`) | `2F65:0000`–`2F65:03E2` | data | 常駐英文訊息（`0000="critical!\n"`、`03D6="Version 1.6\n"`） |
| 關鍵全域資料 | `CurClip` / `TextWindows[4]` / `LinesBeforeMore` / `IsInConversation` / `TalkBuf` / `TalkNpcs` / `Talk_PC` / `VarStr` | `DS:03EC` / `DS:B644` / `DS:B6B6` / `DS:0A39` / `DS:6EF8` / `DS:E682` / `DS:E6EC` / `DS:B66E` | DGROUP | 語意上下文與視窗幾何狀態 |

## 2. Martian Dreams (`MARTIAN/GAME.EXE`, SHA-1 `6b6b91fd...`, DGROUP `+2FAB`)

含 **17 個 Borland VROOMM overlays**（`2F52`–`2FA1`）。**關鍵發現**：`console.c`、`status.c`、`objcmd.c`、`object.c`、`gfx.c` 與 `MSGS.ASM` 皆為**常駐模組**；`talk.c`（`2F83`）、`talkdr.c`（`2F88`）、`useact1..3.c`（`2F8D`/`2F98`/`2FA1`）、`cutscene.c`（`2F75`）、`rest.c`（`2F7C`）為 overlaid 模組，但外部進入點皆經由**常駐 VROOMM stub 段**（`INT 3Fh` 跳板）。

| 層級 | 函式／資料符號 | 映像偏移 | 常駐／Overlay | 備註 |
|---|---|---|---|---|
| 對話入口 | `TALK_talkTo` | stub `2F83` | **Overlay** (`FBOV+07570`) | 9 stub entries；常駐 stub 位於 `load_seg + 2F83` |
| 對話主控 | `TalkDriver` | stub `2F88:0034` → ovl `+1932` | **Overlay** (`FBOV+08DE0`) | 8 stub entries；`stub+0x10`（word 8）為目前載入之 RAM 段（P1 實機驗證） |
| 腳本執行 | `parse_statement` | stub `2F88:0025` → ovl `+1756` | **Overlay** (`FBOV+08DE0`) | 呼叫常駐 `CON_putch` / `CON_printf` |
| 格式化輸出 | `CON_printf` | `2238:33F8` | **常駐** | cdecl，涵蓋所有常駐與 overlay 模組輸出 |
| 轉義字元層 | `CON_putch` / `CON_puts` | `2238:3197` / `2238:33D6` | **常駐** | 與 SE 完全同源；`*` 呼叫 `CON_WaitKeyOrClick` |
| 折行與分頁 | `CON_putch0` | `2238:2CAC` | **常駐** | `LinesBeforeMore`（`DS:EC42`）滿頁呼叫 `CON_WaitKeyOrClick` |
| 低階繪字／捲動 | `CON_DrawCharCb` / `CON_ScrollUpCb` | `2238:02FF` / `2238:0371` | **常駐** | 同 SE，經由 `GrDriver` 繪製 8×8 glyph 與捲動 |
| 文字輸入 | `CON_gets` / `CON_EchoChar` | `2238:2AF1` / `2238:13D0` | **常駐** | 對話關鍵字輸入 |
| 視窗切換 | `CON_setClip` / `CON_gotoxy` | `2238:2C0A` / `2238:2C41` | **常駐** | 切換 `TextWindows[0..3]`（`DS:EBD0`） |
| 物件／地塊名 | `GetObjectString` / `GetTileString` | `1B09:4759` / `1B09:46E4` | **常駐** | 讀取 `LOOK.LZC` |
| 狀態與裝備欄 | `STAT_ShowParty` / `STAT_ShowPortrait` / `STAT_ShowInventory` | `2077:009D` / `2077:03F1` / `2077:0EC8`（待確認） | **常駐** | `TextWindows[1]` |
| 書籍／文獻 | `UseRead` (`MDTEXT.LZC`) | stub `2F8D` (`useact1.c`) | **Overlay** (`FBOV+0AE00`) | 透過 `TextWindows[2]` 與 `CON_putch`/`CON_printf` 輸出 |
| 遠端訊息段 | `FAR_DATA` (`MSGS.ASM`) | `2BB4:0000` 起 | **常駐** | `2BB4:0000="critical!\n"`（可作執行期版本指紋） |
| 關鍵全域資料 | `CurClip` / `TextWindows[4]` / `LinesBeforeMore` / `IsInConversation` / `TalkNpcs` / `Talk_PC` / `VarStr` | `DS:1BDB` / `DS:EBD0` / `DS:EC42` / `DS:2805` / `DS:ECA4` / `DS:ECDC` / `DS:EBFA` | DGROUP（常駐） | 所有 overlay 模組的 `_DATA` 皆在常駐 DGROUP！ |

## 3. Launcher 候選（預留至 P4 補齊，不阻塞 P2 主遊戲 PoC）

- **SE `SAVAGE.EXE`**（DGROUP `+0DAA`）：OSI `TXTJUST`（`0756`）、`TXTPRINT`（`078E`）、`main.c` `TXT_sprintf` / `InputName`（`034C:1EDC`）。
- **MD `MARTIAN.EXE`**（DGROUP `+172A`）：OSI `TXTJUST`（`0E7E:A`）、`TXTCHAR`（`0EA9:A`）、`TXTSCRL`（`0EB3:8`）、`SCENETXT.LZC`（entries 0–5）。
