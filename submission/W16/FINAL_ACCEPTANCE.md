# W16 最終驗收回報

1. 老師需求：網站、三尺寸 RWD、四個不同探索區域、至少三種互動、AI 紀錄、實際改善及真實測試證據已整理；原始老師 DOCX 未在工作區找到，提供 Stage1–6 可轉填內容，不宣稱原版已填。詳見 W16_requirements_matrix.md。
2. 本次修改：表單以行內訊息定位第一個錯誤欄位；主選單提供歷史直達與返回地圖；3D 載入加入可見提示、手動與 12 秒備援，遲到模組不重複建立場景。
3. 修改檔案：主要網站為 index.html、assets/franchise-core.js、franchise-ui.js、w16-rwd.css、map-bootstrap.js；完整列表見 reports/changed-files.txt。影片及驗收程式另見 tests/w16-*、scripts/、video/video_source/。
4. RWD：375×812、768×1024、1440×900 的正常 3D、2D 備援、搜尋、閱讀保存、自創球隊及實際四回合快速對戰通過。另保留五種邊界尺寸。均為真實 Chrome 視窗／觸控模擬，未稱為實體裝置。
5. 30 隊：逐一從真實清單導航，抵達 ID、標題及非空面板檢查 30／30 通過。
6. 十五項互動：探索、日夜、全島、搜尋、記憶簿、造型、合影、投籃、政策試算、商店、自創球隊、快速對戰、本機重讀、輸入與備援均有證據，見 reports/F01-F15_案例對照.md。F13 是瀏覽器重新整理讀回本機資料，未聲稱即時 NBA API。
7. 三項改善：修改前後真實截圖於 screenshots/improvements/；欄位由畫面外無定位，改為聚焦、捲入及 aria-invalid；歷史由多步搜尋改為主選單直達；公開手機冷載逾時改為可見提示和有期限備援。採用理由與重測見 change_log.txt。
8. 自動化：312 項程式測試通過、0 失敗；39 項本機瀏覽器案例通過、0 失敗；2 項延遲模組備援通過；公開三尺寸 3／3 通過。原有 franchise、opening、stylized、performance 等回歸退出碼全為 0。初次 F13 腳本誤判、舊腳本選單攔截、載入連結靜態檢查失敗及公開冷載失敗均保存，沒有刪除失敗換取通過。
9. 正常載入 console error 0、page error 0、HTTP 404 0；刻意停用 WebGL 的預期故障另行記錄。公開 11 個來源檔案 SHA-256 全部與本機一致。
10. 文件及截圖：submission/W16；原始報告 reports；三尺寸主圖 screenshots/mobile_375.png、tablet_768.png、desktop_1440.png；互動、五區域、備援與改善另有分類。影片 MP4、封面、SRT、腳本、製作程式與品質報告見 video/。
11. 受測及影片使用的網站程式提交：b50add95ead9111262ffee36b059f5a7f1d81dc5；先前 80ff5eb、3200e34 與原始 16ddfcd 可追溯。最終證據文件提交及 Pages 建置資訊見 reports/final-release.json。
12. 原 GitHub Pages 正式網址：https://larinastudy01-lab.github.io/nba-policy-island/ 。原始碼：https://github.com/larinastudy01-lab/nba-policy-island 。沿用原 repo、原網址與 main 根目錄發布。
13. ZIP：專案根目錄 W16_期末專題_陳彥妤_S11127044.zip。納入正式配音 MP4、文件、截圖及製作程式；大型模型由原 repo 保存，完整原始錄影、音訊母帶與純字幕版成品留在原工作區。CRC、大小與 SHA-256 見 submission/W16_package_verification.json。
14. 限制與學生待辦：親自確認反思、個人動機及 AI 採用理由；取得老師原始 DOCX 後轉填；補 HEART 原始來源並確認 NBA 隊徽使用權。真人 PK 未配置／未開放；實體裝置、Safari、不同 GPU／弱網長時間穩定度未驗。手機模擬實測冷載約 27.63 FPS、暖載約 29.97 FPS，未宣稱穩定達 30。配音已實際生成，編碼／長度／音量檢查完成；主觀聽感仍請本人審聽。

影片實際規格、逐段剪輯來源、聲音時間與 QR 解碼結果，以 video/video_manifest.json 及 video/video_quality_report.json 為準。沒有 AI 生成假網站、虛構比分或未開放真人連線展示。
