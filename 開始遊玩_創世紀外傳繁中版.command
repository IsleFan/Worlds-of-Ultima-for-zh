#!/usr/bin/env bash
# Worlds of Ultima Traditional Chinese Front-Page Launcher (macOS Root Entrypoint)
# 雙擊即可啟動圖形化啟動器；若 macOS 未安裝 Python/Tk 則自動改以終端機互動選單啟動

set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

# Find a Python 3 interpreter that has working tkinter support
PY_BIN=""
for cand in \
    /opt/homebrew/bin/python3 \
    /usr/local/bin/python3 \
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 \
    "$(command -v python3 2>/dev/null || true)"
do
    if [[ -n "$cand" && -x "$cand" ]]; then
        if "$cand" -c "import tkinter" >/dev/null 2>&1; then
            PY_BIN="$cand"
            break
        fi
    fi
done

if [[ -n "$PY_BIN" ]]; then
    exec "$PY_BIN" "$DIR/tools/wou_launcher.py" "$@"
fi

echo "=================================================================="
echo "  創世紀外傳 繁體中文版 — macOS 快速啟動選單"
echo "=================================================================="
echo ""
echo "  [提示] 目前 macOS 環境尚未安裝含 Tkinter 的 Python 3，改以終端機選單啟動。"
echo "         （若想使用圖形化啟動頁，可執行：brew install python-tk）"
echo ""
echo "  請選擇要遊玩的作品："
echo "    1) 創世紀外傳：洪荒帝國 (The Savage Empire, SE)"
echo "    2) 創世紀外傳 2：火星之旅 (Martian Dreams, MD)"
echo "    q) 離開"
echo ""
read -r -p "  請輸入選項 [1/2/q]： " choice
case "$choice" in
    1)
        exec bash "$DIR/scripts/play_wou_zhtw.sh" --game se "$@"
        ;;
    2)
        exec bash "$DIR/scripts/play_wou_zhtw.sh" --game md "$@"
        ;;
    *)
        exit 0
        ;;
esac
