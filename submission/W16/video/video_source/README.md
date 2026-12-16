# 重新製作影片

從原專案根目錄執行。保留網站完整 assets/models、tests 及以下製作程式，不能只拿主繳交 ZIP 當網站完整離線原始碼。

1. 安裝相容 Playwright、Chrome，並執行 `playwright install ffmpeg`。本次 Playwright 1.64.1；`NODE_PATH` 指向既有套件，`PLAYWRIGHT_BROWSERS_PATH` 預設為專案 node_modules/playwright-browsers。
2. Python 環境需 Pillow、NumPy、OpenCV、imageio-ffmpeg、edge-tts。本次語音／編碼工具額外放在 node_modules/python-video-tools，程式會讀取此位置。
3. `py -3 submission/W16/video/video_source/narration.py`：先產生完整旁白，測量每段實際長度。
4. `node submission/W16/video/video_source/record.cjs`：啟動暫時本機 HTTP，真實操作並錄製 12 個 WebM，寫入 recording-manifest.json。以隔離瀏覽器資料操作，不動正式使用者資料。
5. `py -3 submission/W16/video/video_source/compose.py`：按事件時間剪輯，產生兩版 MP4、SRT、封面、QR 及 manifest。
6. `py -3 submission/W16/video/video_source/verify.py`：完整解碼、規格／QR／字幕／音量與影格檢查，保存 QA 報告和接觸表。
7. `py -3 scripts/build-w16-submission.py` 及 `py -3 scripts/package-w16.py`：更新文件與正式繳交包。

原始錄影在 ../raw_recordings；分段旁白與聲音母帶在 audio；中間畫面母帶及編碼紀錄在 rendered。這些媒體與兩版成品都保留原工作區；Git 不收大型媒體，繳交 ZIP 納入正式配音 MP4，其餘可依需要另外拷貝。

旁白實測時間寫在 narration-measurements.json；若改稿請同步檢查 compose.py 的 VOICE_STARTS，確保 60 秒內無重疊。完整操作與真實分數均在 recording-manifest.json，可重新選鏡，不可改寫成績冒充實測。

若只重錄一段，可設定環境變數 `VIDEO_CLIP=overview` 後執行 record.cjs，程式保留其餘片段的 manifest。請先備份將被取代的 WebM。本次原 overview_initial_closeup.webm 已保留，目視檢查後補錄全島總覽，最終成品重新編碼與完整驗證。
