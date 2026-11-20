# Worlds of Ultima 繁體中文化專案 (`Worlds-of-Ultima-for-zh`)

目標作品：
- **Worlds of Ultima: The Savage Empire**（創世紀外傳：蠻荒帝國，SE）
- **Worlds of Ultima: Martian Dreams**（創世紀外傳：火星歷險，MD）

本專案致力於保留 GOG 原版 DOS 遊戲引擎、任務邏輯與存檔相容性，透過獨立高解析度繁體中文字層（≥ 640×400，原生 ≥ 16×16 glyph）提供兩作的繁體中文化體驗。

## 文件索引

- 總計畫：[WORLDS_OF_ULTIMA_ZHTW_MASTER_PLAN.md](WORLDS_OF_ULTIMA_ZHTW_MASTER_PLAN.md)
- AI Agent 規則：[AGENTS.md](AGENTS.md)
- 專案進度狀態：[docs/STATUS.md](docs/STATUS.md)
- 資產與授權邊界：[docs/ASSET_POLICY.md](docs/ASSET_POLICY.md)、[docs/THIRD_PARTY_REGISTER.md](docs/THIRD_PARTY_REGISTER.md)
- 階段報告：[docs/phases/P0_REPORT.md](docs/phases/P0_REPORT.md)、[docs/phases/P1_REPORT.md](docs/phases/P1_REPORT.md)
- 實機文字路徑研究：[docs/hooks/SE_TEXT_PATH.md](docs/hooks/SE_TEXT_PATH.md)、[docs/hooks/MD_TEXT_PATH.md](docs/hooks/MD_TEXT_PATH.md)
- 架構選型決策：[docs/decisions/ADR-001-runtime-route.md](docs/decisions/ADR-001-runtime-route.md)

## 本機設定

複製 `config/local.example.json` 為 `config/local.json`（已 gitignore）並填入本機 GOG 遊戲與 DOSBox-X 路徑，切勿將任何原版遊戲檔案或私本資料提交至 Git。
