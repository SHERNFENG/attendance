# 使用說明動畫的製作檔

線上位置：https://shernfeng.github.io/attendance/guide/

系統畫面有改的時候，照這個順序重做：

1. `story.py`：每一步的字幕（中文、越南文）；`voice.py`：每一步的旁白稿。
2. `demo.js`：示範用的後端，裡面的員工和廠商都是假的。需要後端程式 Code.gs 和測試用的 gas.js。
3. `capture.py`：打開真正的系統畫面，拍下每一步，產生 `steps.json` 和 `site/img`。
4. `voice_make.py zh`、`voice_make.py vi`：把旁白稿合成一句一個聲音檔，長度寫進 `voice.json`。`zhvoice.py` 裡有台灣讀音的對照表。
5. `build.py 版本`：組成 `site/index.html`。版本每次都要換，手機才會抓新的圖和聲音。
6. `voice_mix.py`：照動畫的時間把旁白排成一整段，產生 `site/voice/*.mp3`。
7. `cover.py`：LINE 分享連結時顯示的封面圖。
8. `ui.py`、`ui_voice.py`：檢查按鈕、字幕和聲音同步（先開 `node serve.js`）。
9. 把 `site/` 複製到 repo 的 `guide/`，推上 main。
10. `render.py zh`、`render.py vi`：轉成有旁白的 MP4；`check_video.py`：檢查影片。

語音是電腦合成的：中文用 Kokoro-82M v1.1-zh（Apache-2.0），越南文用 Piper vi_VN-vais1000（資料集 VAIS-1000，CC BY 4.0）。

程式裡的路徑是製作時的電腦路徑，換電腦要先改。
