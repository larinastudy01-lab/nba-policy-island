# 直接進入 3D NBA 世界

正式網址：https://larinastudy01-lab.github.io/nba-policy-island/ 。本次沿用原 Three.js 世界、模型、功能與本機儲存鍵。修改前提交為 `3e56a4b51375e7d8bcca11e8e88d16bb267c74c4`，保留分支 `backup/pre-direct-3d-3e56a4b`。

## 修改檔案

| 檔案 | 修改 |
|---|---|
| index.html | 移除舊首頁、快速入口及向量模板；預設全視窗 3D 版面；加入品牌載入及重載錯誤元件；停止載入向量地圖程式 |
| assets/map-bootstrap.js | 自動且僅初始化一次；等待實際第一幀；載入／錯誤／完成狀態；45 秒錯誤期限；忽略遲到模組 |
| assets/three-map/main.js | 首幀成功回報、全島初始鏡頭、保留角色位置／日夜紀錄；旋轉操作；資源清理與 WebGL 中斷錯誤介面 |
| assets/journey-ui.js | 初始進入自由探索；設定中保留手動開場動畫與教學 |
| assets/franchise-ui.js | 保留主選單功能，移除手機自動彈出選單；探索項目改稱球隊島嶼 |
| assets/input-manager.js | 平移回呼附帶原 Pointer Event，供 Shift 拖曳旋轉；原手勢沿用 |
| script.js | 接通首幀回呼，移除舊快速入口與標題 DOM 參照；啟動程式下載失敗時提供重載 |
| style.css、assets/w16-rwd.css | 移除舊首頁及舊載入提示樣式 |
| assets/world-entry.css | 第一個 HTML 畫面即為全視窗遊戲；載入／錯誤樣式；手機左右分開的鏡頭／視角工具列及左上 Logo |
| tests/direct-3d-browser.cjs | 新的真實 Chrome 啟動、RWD、互動及故障驗收 |
| tests/check-static.py、island.test.cjs、stylized-integration.test.cjs、ui.test.cjs | 驗證新的入口契約與帶版本參數的資源路徑；事件替身明確透過啟動介面測試原共用功能 |
| tests/franchise-browser.cjs、franchise-opening.cjs、stylized-browser.cjs | 原功能斷言保留，2D 入口案例改驗 3D 與錯誤重載，開場改由設定手動啟動 |
| README.md、docs/direct-3d/ | 本版說明、實測報告、截圖與原始失敗紀錄 |

## 移除的首頁元件

刪除大型「登島。讓每一球有故事。」介紹、ISLAND EXPLORER 標題、沿橋介紹、舊版網站頁首導覽、看 NBA／找人 PK 快速入口、向量載入提示與按鈕、2D 模式切換及 WebGL 失敗時轉向 2D 的流程。首頁的向量模板已由最少的隱藏共用功能掛點取代。舊收藏所需的素材與共用資料繼續保存。

球隊搜尋、清單、購物車、記憶簿、造型、日夜、模擬賽況及全部遊戲沿用原 HUD／設定和功能面板。主選單在玩家主動開啟時顯示。

## 啟動流程

1. HTML 第一個畫面即套用全視窗 3D 版面與「夢回 NBA」載入畫面。
2. 自動載入本地 Three.js 模組，建立一組世界、Canvas、Renderer、Scene 與 Camera。
3. 建立原共用操作，回復既有角色位置、主題與儲存；鏡頭從全島總覽開始。
4. `renderer.render(scene,camera)` 真正成功後，首幀回呼才關閉載入畫面。狀態文字反映實際階段，無虛構百分比。
5. 縮放、拖曳平移、旋轉按鈕或 Shift 拖曳、隊徽／清單選隊都直接可用。ResizeObserver 更新 Renderer 與 Camera。
6. 網路、腳本、WebGL 或繪製失敗時顯示錯誤及重新載入；45 秒仍未完成則顯示可重試的錯誤。慢載期間保持載入狀態，沒有自動切回 2D。逾時後抵達的模組不再建立世界。

更新的入口 JS／CSS 及主要 3D 模組使用 `entry=direct-3d-v1` 版本參數，避免與前版快取混用；保留相對路徑及 GitHub Pages 子路徑。

## 實際測試

- `node --test tests/*.test.cjs`：312 通過、0 失敗。
- `py -3 tests/check-static.py`：HTML ID、資源與錨點、CSS、模型及照片資料等靜態檢查通過。
- `tests/direct-3d-browser.cjs`：12 通過、0 失敗，正常流程 Console error 0、HTTP 404 0；最終完整報告見 [final/report.json](direct-3d/final/report.json)。三尺寸為 375×812、768×1024、1440×900，均使用新的隔離 Chrome context，首次不預設略過開場；驗證自動進入、重新整理、全島、旋轉、縮放、搜尋、方向旋轉後尺寸更新、保存既有位置與資料、單一 Canvas／HUD。
- 同組案例實際延遲模組 14 秒、等待真正 45 秒期限、網路中斷後按重載、缺少啟動／主程式、禁用 WebGL、真正 WebGL context lost、遲到模組與舊 `?map=2d` 網址。預期故障 Console 與正常流程分開記錄。
- 原 `franchise-browser.cjs`：7 組通過、6 個尺寸；自創球隊、資金／歷史讀回、快速對戰、角色行走、跑車、年代與日夜通過。
- 原 `stylized-browser.cjs`：19 組通過；30 隊逐一選取、15 款球場遊戲、真實投籃結算、門票、購物車、換裝、3D 合影 PNG、舊照片、歷史閱讀保存、手機觸控與模型場景通過。
- 原 `franchise-opening.cjs`：4 組通過；首次直接進入、手動十秒重播、音效需主動開啟、回訪與減少動態效果。
- 正式 GitHub Pages 已部署程式提交 `8996686b280e032004c39b461be41999b783ddc7`；原網址上的三尺寸加共用互動共 4 通過、0 失敗，正常 Console error 0、HTTP 404 0。見 [公開報告](direct-3d/public/report.json)、[公開截圖](direct-3d/public/entry_375.png)與 [10 個來源檔案 SHA-256 核對](direct-3d/public-source.json)。

首次手機測試為 9 通過／1 失敗，原因是視角切換按鈕攔住「全島」，實際修正版面後完整重測；原報告與截圖見 `direct-3d/attempt1/`。另一次純 Node 替身缺少 document.body，83 案因此中斷；調整替身透過啟動介面呼叫，保留所有功能斷言，完整回歸重新通過，失敗日誌一併保存。

## 限制

本次使用真實桌面 Chrome 與視窗／觸控模擬，實體 iPhone、Android、iPad 與 Safari 未實測。網路或裝置無法完成 3D 時依規格顯示錯誤並保留本機進度。既有真人 PK 仍依原配置狀態開放。

W16 繳交與影片保留原製作時間、來源提交及驗收紀錄；本報告與 direct-3d/ 是其後的入口重構紀錄。
