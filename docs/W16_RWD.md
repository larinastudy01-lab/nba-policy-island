# W16 — 夢回 NBA 響應式設計（vW16）

本次延續 0522a98，不移除原有世界、30 支球隊、歷史資料、遊戲、模型或 31 隊自創球隊。原有 GitHub Pages 主分支不受影響。

## 學習目標

- 生活問題：球迷在不同裝置查找球隊、歷史及遊戲入口時，需兼顧閱讀與操作。
- 使用者：NBA 球迷、初次接觸的使用者、喜歡互動學習的玩家。
- 功能：球隊搜尋（含無結果提示與清除）、歷史年代與記憶、建立球隊（輸入驗證）、快速對戰。

## 設計

- 手機與平板：原有開場、教學結束後提供主選單；小於 1024px，只在首次進入時出現。
- 電腦：仍直接進入地圖；可開啟相同主選單。
- 主選單欄數 1 / 2 / 4，歷史卡片 1 / 2 / 3；CSS 斷點 768px / 1200px。
- 直接球隊搜尋；歷史閱讀入口前移；年代選擇狀態可辨識。
- 沿用 viewport、Three.js 及向量備援、所有原始操作與資料。

## 開啟

以本機 HTTP 伺服器啟動（例如 python -m http.server 8000），開啟 http://localhost:8000/；不建議直接以 file: 開啟 3D 模組。?map=2d 可明確測試向量備援。

## 重現測試

安裝 Playwright 並準備 Chromium：
```bash
npm install --no-save playwright
npx playwright install chromium
node tests/w16-browser.cjs docs/w16/vector
MAP_MODE=three node tests/w16-browser.cjs docs/w16/three
node --test tests/*.test.cjs
```
Windows 可在 PowerShell 設定 `$env:MAP_MODE='three'`；可用 CHROME_PATH 指定瀏覽器路徑。測試環境為瀏覽器模擬，不等同實體手機和平板。教師要求學生親自 DevTools 操作時，應自行複驗並補上個人操作紀錄。
