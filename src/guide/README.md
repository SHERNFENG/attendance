# 使用說明動畫的製作檔

線上位置：https://shernfeng.github.io/attendance/guide/

系統畫面有改的時候，照這個順序重做：

1. `story.py`：每一步的字幕（中文、越南文）。
2. `demo.js`：示範用的後端，裡面的員工和廠商都是假的。需要後端程式 Code.gs 和測試用的 gas.js。
3. `capture.py`：打開真正的系統畫面，拍下每一步，產生 `steps.json` 和 `site/img`。
4. `build.py 版本`：組成 `site/index.html`。版本每次都要換，手機才會抓新的圖。
5. `cover.py`：LINE 分享連結時顯示的封面圖。
6. `ui.py`：檢查按鈕、字幕有沒有超出畫面。
7. 把 `site/` 複製到 repo 的 `guide/`，推上 main。
8. `render.py zh`、`render.py vi`：轉成 MP4；`check_video.py`：檢查影片。

程式裡的路徑是製作時的電腦路徑，換電腦要先改。
