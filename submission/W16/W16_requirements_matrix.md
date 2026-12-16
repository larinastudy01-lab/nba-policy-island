# W16 需求追蹤矩陣

原始老師學習單未提供；本表逐項對照本次使用者提供的最低要求，不宣稱取得老師未提供的版型。

| 要求 | 實作功能 | 檔案位置 | 測試案例 | 證據 | 狀態／限制 |
|---|---|---|---|---|---|
| 有名稱、故事與視覺風格的首頁 | 夢回NBA／籃球歷史旅程／非像素微縮城市 | index.html；assets/franchise-ui.js；assets/three-map/ | RWD-three-375x812 | screenshots/mobile_375.png | 已實作並測試 |
| 至少四個不同原創探索區域 | 勇士、湖人、公牛、尼克的球館、城市與已發布記憶；另加自創島 | assets/city-landmarks.js；memory-core.js；franchise-world.js | F01-30-TEAMS；HISTORY-4-ISLANDS | screenshots/exploration/ | 依實際案例狀態 |
| 至少三種可實作的有意義互動 | 搜尋、閱讀與保存、自創隊與四回合對戰；另有政策／投籃／購物 | script.js；memory-ui.js；franchise-ui.js | F04-*；F05-*；F11-F12-* | screenshots/interactions/ | 依實際案例狀態 |
| 375／768／1440px可閱讀與操作 | 三種指定尺寸，各跑3D與2D及三種完整流程 | assets/w16-rwd.css；franchise.css | RWD-*；F04-*；F05-*；F11-F12-* | 三張主截圖；reports/browser-report.json | 瀏覽器模擬通過狀態見報告；非真機 |
| 返回、切換與導覽 | 原七項主選單／搜尋清單／返回地圖／全島 | assets/franchise-ui.js；map-controller.js | F01-30-TEAMS；F02-F03 | screenshots/interactions/ | 依實際案例狀態 |
| 個人化與進度 | 球迷造型、記憶簿已讀、自創球隊與戰績；原鍵保留 | fan-core.js；memory-core.js；franchise-core.js | F05-*；F06-F07；F13 | reports/regression-report.json | 已測本機保存；沒有雲端同步 |
| AI提示詞與自主決策紀錄 | 本次真實指令、可取得的歷史摘要、兩種方案與決策來源 | ai_prompts.txt；decision_record.txt | 文件稽核 | reports/user-request.txt | 已整理；學生個人決策與動機待本人確認 |
| 至少兩次真實改善與重測 | 錯誤欄位定位／主選單歷史直達 | franchise-core.js；franchise-ui.js；w16-rwd.css | baseline/final improvement01／02 | screenshots/improvements/ | 前後圖與相同條件實測；理由草稿待本人確認 |
| 素材來源及授權 | MIT／CC0／CC BY逐件來源、程序模型、隊徽權利揭露 | ASSET_LICENSES.md；素材授權說明.txt | 靜態檢查及manifest | assets/models/manifest.json | 已整理；隊徽額外使用權與HEART網址待補 |
| W16學習單Stage1–6 | 工作區無原始docx，提供可轉填的完整Markdown內容 | W16_Stage1-6_作答內容.md | 工作區docx檢查 | README_繳交說明.txt | 已提供替代內容；未宣稱原五頁版型已填寫 |

| 編號 | 功能 | 案例 | 狀態 | 範圍 |
|---|---|---|---|---|
| F01 | 島嶼探索與球隊切換 | F01-30-TEAMS | 通過 | 30 支球隊清單入口逐一導航，核對抵達 ID、標題與非空面板 |
| F02 | 白天與夜晚切換 | F02-F03 | 通過 | 切換日／夜並檢查實際場景狀態 |
| F03 | 返回全島 | F02-F03 | 通過 | 返回總覽，角色位置不遺失 |
| F04 | 球隊搜尋與無結果提示 | F04-375 | 通過 | Lakers 單筆、無結果、清除還原 30 筆；三尺寸 |
| F05 | 球迷記憶簿與閱讀進度 | F05-375 | 通過 | 前往湖人紀念點、閱讀、標記、重新整理；三尺寸 |
| F06 | 球迷造型自訂與儲存 | F06-F07 | 通過 | 暱稱、背號與造型保存 |
| F07 | 球星合影與收藏 | F06-F07 | 通過 | 實際 PNG 畫面、收藏；原有照片快照相容另見 stylized 回歸 |
| F08 | 30 秒投籃遊戲 | F08-F14 | 通過 | 真實等待三十秒結算、重開、離場停止更新 |
| F09 | 門票分配政策試算 | F09 | 通過 | 三方案 2700／2400／1800 與確認紀錄 |
| F10 | 購物車調整與模擬結帳 | F10 | 通過 | 數量 99 餘額不足、改 1 完成島幣結帳 |
| F11 | 建立自創球隊 | F11-F12-375 | 通過 | 空白／重複背號拒絕、隊色、隊徽、球員、專屬島與儲存；三尺寸 |
| F12 | 快速對戰與結算 | F11-F12-375 | 通過 | 四回合實際鍵盤或觸控操作、結算、獎勵與讀回；三尺寸 |
| F13 | 球隊資料重新讀取 | F13 | 通過 | 以瀏覽器重新整理讀取本機球隊與球員；沒有獨立遠端更新按鈕或即時 NBA API |
| F14 | 鍵盤與觸控操作 | F08-F14 | 通過 | 空白鍵投籃；手機／平板 tap 對戰；角色 WASD／Pointer 另見 franchise 回歸 |
| F15 | Three.js／向量備援切換 | F15 | 通過 | 正常 3D、強制 2D 與真正 WebGL 建立失敗備援 |

本次實測結果以 reports/browser-report.json 與 test_report.txt 為準；未完成項目不計入符合。
