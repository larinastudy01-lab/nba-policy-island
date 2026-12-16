"""Build Traditional Chinese hand-in files from actual W16 evidence (no invented results)."""
from pathlib import Path
import json, re, subprocess, hashlib, struct, shutil
from datetime import datetime, timezone, timedelta

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'submission/W16'
TZ = timezone(timedelta(hours=8))
def read(path):
    data = path.read_bytes()
    return data.decode('utf-16' if data.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig').replace('\r','')
def load(path, default=None):
    return json.loads(read(path)) if path.exists() else default
def write(name, text):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip()+'\n', encoding='utf-8')
def dump(name, data):
    write(name, json.dumps(data, ensure_ascii=False, indent=2))
def git(*args):
    return subprocess.check_output(['git', '-c', f'safe.directory={ROOT}', *args], cwd=ROOT).decode('utf-8').strip()

for p in (OUT/'reports').rglob('*.log'):
    p.write_text('\n'.join(line.rstrip() for line in read(p).splitlines()).rstrip()+'\n', encoding='utf-8', newline='\n')
final = load(OUT/'reports/final/browser-report.json', {})
public = load(OUT/'reports/public/browser-report.json', {})
baseline = load(OUT/'reports/baseline/browser-report.json', {})
initial_acceptance = load(OUT/'reports/attempts/pre-loading-fix/final/browser-report.json', final)
initial_public = load(OUT/'reports/attempts/pre-loading-fix/public/browser-report.json', {})
loading = load(OUT/'reports/loading-report.json', {})
retest = load(OUT/'reports/retest/browser-report.json', {})
fallback_retest = load(OUT/'reports/fallback-retest/browser-report.json', {})
cases = final.get('cases', [])
for supplement in [retest, fallback_retest]:
    if supplement and supplement.get('startedAt','')>final.get('startedAt',''):
        ids = {c['id'] for c in supplement.get('cases', [])}
        cases = [c for c in cases if c['id'] not in ids] + supplement.get('cases', [])
summary = {'passed': sum(c['status']=='passed' for c in cases), 'failed': sum(c['status']=='failed' for c in cases), 'notTested': 0}
now = datetime.now(TZ).isoformat(timespec='seconds')
commit = git('rev-parse', 'HEAD')
source_commit = load(OUT/'reports/source-release.json', {}).get('commit', commit)
url = 'https://larinastudy01-lab.github.io/nba-policy-island/'
unit_text = read(OUT/'reports/regression/unit.log') if (OUT/'reports/regression/unit.log').exists() else ''
unit = {k: int(m.group(1)) if (m := re.search(r'(?:ℹ |# )'+k+r' (\d+)', unit_text)) else None for k in ['tests', 'pass', 'fail', 'skipped']}
legacy = {}
suite_exits = {**load(OUT/'reports/regression/unit-suite-exits.json',{}), **load(OUT/'reports/regression/browser-suite-exits.json',{}), **load(OUT/'reports/regression/suite-exits.json',{})}
dump('reports/regression/suite-exits.json',suite_exits)
for label, folder, filename in [('franchise','franchise','browser-report.json'),('opening','opening','opening-report.json'),('stylized','stylized','browser-report.json'),('performance','performance','performance-report.json')]:
    obj = load(OUT/f'reports/regression/{folder}/{filename}', {})
    legacy[label] = {'record': f'reports/regression/{folder}/{filename}', 'checks': len(obj.get('checks', [])), 'layouts': len(obj.get('layouts', [])), 'available': bool(obj), 'exitCode':suite_exits.get(label), 'status':'passed' if suite_exits.get(label)==0 else 'failed' if suite_exits.get(label) is not None else 'notVerified'}
dump('reports/browser-report.json', {**final, 'cases': cases, 'summary': summary, 'sourceCommit': source_commit, 'note':'本機 Chrome 模擬；若有重測，保留首次報告於 final/，retest/ 為修正後同案結果。'})
dump('reports/console-report.json', {**{k:sum([r.get(k,[]) for r in [final,retest,fallback_retest]],[]) for k in ['console','pageErrors','httpErrors','requestFailures']},'expectedFaultConsole':sum([r.get('expectedFaultConsole',[]) for r in [final,retest,fallback_retest]],[]),'note':'故意停用WebGL所產生的訊息獨立分類；不當作正常載入錯誤，也沒有抹除原文。'})
perf = load(OUT/'reports/regression/performance/performance-report.json', {})
perf_rows = perf.get('performance', [])
perf_summary = '\n'.join(f"{r.get('scenario')}：{r.get('fps',0):.2f} FPS，draw calls {r.get('drawCalls')}" for r in perf_rows if 'soak' not in r.get('scenario',''))
dump('reports/performance-report.json', {'generatedAt':now,'physicalDevices':False,'source':legacy['performance']['record'],'measurements':perf,'localAcceptanceSnapshots':final.get('performance',[]),'limitations':'桌面 Chrome 與同一硬體的手機模擬。FPS 不等同實體手機／網際網路冷載效能。'})
dump('reports/regression-report.json', {'generatedAt':now,'sourceCommit':source_commit,'unit':unit,'acceptance':summary,'suites':legacy,'public':public.get('summary',{}),'loading':loading.get('summary',{}),'initialPublic':initial_public.get('summary',{}),'historical':'2026-11-29 的 311 項只屬歷史；baseline/unit.log 為本次修改前重新執行的 311 項。','notTestedScopeCount':4,'notTested':['實體手機與平板','macOS Safari','真人跨裝置 PK（未配置）','不同 GPU／弱網長時間穩定度']})

images=[]
for p in sorted([* (OUT/'screenshots').rglob('*.png'), * (OUT/'reports').rglob('*.png')]):
    data=p.read_bytes()
    assert data[:8]==b'\x89PNG\r\n\x1a\n',p
    w,h=struct.unpack('>II',data[16:24])
    images.append({'path':p.relative_to(OUT).as_posix(),'width':w,'height':h,'sha256':hashlib.sha256(data).hexdigest(),'modifiedAt':datetime.fromtimestamp(p.stat().st_mtime,TZ).isoformat(timespec='seconds'),'origin':'實際 Chrome／Playwright 截圖或實際照片 PNG 匯出；非 Image AI、非合成介面'})
dump('reports/screenshots-manifest.json',images)
for name,w,h in [('mobile_375.png',375,812),('tablet_768.png',768,1024),('desktop_1440.png',1440,900)]:
    match=next((i for i in images if i['path']=='screenshots/'+name),None)
    assert match and (match['width'],match['height'])==(w,h), name

features=[
('F01','島嶼探索與球隊切換','F01-30-TEAMS','30 支球隊清單入口逐一導航，核對抵達 ID、標題與非空面板'),
('F02','白天與夜晚切換','F02-F03','切換日／夜並檢查實際場景狀態'),
('F03','返回全島','F02-F03','返回總覽，角色位置不遺失'),
('F04','球隊搜尋與無結果提示','F04-375','Lakers 單筆、無結果、清除還原 30 筆；三尺寸'),
('F05','球迷記憶簿與閱讀進度','F05-375','前往湖人紀念點、閱讀、標記、重新整理；三尺寸'),
('F06','球迷造型自訂與儲存','F06-F07','暱稱、背號與造型保存'),
('F07','球星合影與收藏','F06-F07','實際 PNG 畫面、收藏；原有照片快照相容另見 stylized 回歸'),
('F08','30 秒投籃遊戲','F08-F14','真實等待三十秒結算、重開、離場停止更新'),
('F09','門票分配政策試算','F09','三方案 2700／2400／1800 與確認紀錄'),
('F10','購物車調整與模擬結帳','F10','數量 99 餘額不足、改 1 完成島幣結帳'),
('F11','建立自創球隊','F11-F12-375','空白／重複背號拒絕、隊色、隊徽、球員、專屬島與儲存；三尺寸'),
('F12','快速對戰與結算','F11-F12-375','四回合實際鍵盤或觸控操作、結算、獎勵與讀回；三尺寸'),
('F13','球隊資料重新讀取','F13','以瀏覽器重新整理讀取本機球隊與球員；沒有獨立遠端更新按鈕或即時 NBA API'),
('F14','鍵盤與觸控操作','F08-F14','空白鍵投籃；手機／平板 tap 對戰；角色 WASD／Pointer 另見 franchise 回歸'),
('F15','Three.js／向量備援切換','F15','正常 3D、強制 2D 與真正 WebGL 建立失敗備援')]
lookup={c['id']:c for c in cases}
status=lambda case: {'passed':'通過','failed':'失敗'}.get(lookup.get(case,{}).get('status'),'未測試')
feature_table='\n'.join(f'| {id} | {name} | {case} | {status(case)} | {note} |' for id,name,case,note in features)
write('reports/F01-F15_案例對照.md', '# 十五項代表互動驗收\n\n| 編號 | 功能 | 原始案例 ID | 狀態 | 範圍 |\n|---|---|---|---|---|\n'+feature_table+'\n\n每個案例的時間、前置條件、步驟、預期／實際結果、尺寸及失敗證據見 browser-report.json。原始紀錄保留英文程式欄位；本表為繁體中文對照。F13 只驗收本機讀回，不宣稱外部球隊資料更新。')

rwd_checks=[
('首頁載入','3D與2D能進入','RWD-three-*／RWD-vector-*','各尺寸實際renderer與數量檢查'),
('島嶼可辨識','可找到球隊及不同區域','F01-30-TEAMS／HISTORY-4-ISLANDS','30入口自動核對；四代表區及自創島截圖，非30城美術逐一精修'),
('無網頁水平捲動','主要介面不超出頁寬','RWD-*','pageWidth<=viewport；dialogScroll<=dialogWidth+1'),
('導覽不重疊','主選單與返回可操作','RWD-*','三尺寸截圖目視主選單，實際開關與切頁'),
('文字未裁切','主要文字可讀及可捲動','RWD-*／三張主截圖','主選單與錯誤欄位目視；未逐字驗收全站所有長文'),
('按鈕可點擊','搜尋、閱讀與對戰可完成','F04-*／F05-*／F11-F12-*','三尺寸完整實際操作'),
('手機平板觸控','tap可提交對戰動作','F11-F12-375／768','Chrome hasTouch模擬，非實體裝置'),
('資訊面板清楚','歷史、隊伍資訊可閱讀','F05-*／F01-30-TEAMS','歷史及球館截圖；長面板垂直捲動'),
('返回與關閉','回到地圖並保留位置','F02-F03／RWD-*','關閉dialog與全島位置比對'),
('主選單開關','可開啟和關閉','RWD-*','實際點擊並檢查dialog可見狀態'),
('遊戲操作區','可捲至動作按鈕並完成','F11-F12-*／原franchise六尺寸','三指定尺寸完成四回合；未宣稱每款舊遊戲三尺寸完整終局'),
('表單不遮擋','可找到欄位、提交或修正','F11-F12-*／improvement01','行內錯誤及焦點位置；未驗證實體手機軟鍵盤遮擋'),
('旋轉保留狀態','年代與回合不重設','RWD-*／w16-three及vector','切換viewport後比對年代；原W16腳本比對進行中回合'),
('WebGL失敗備援','故障後仍可操作向量地圖','F15-WEBGL-FAIL及375／1440','三指定尺寸真正停用WebGL；故障console另列'),
('重要觸控按鈕','主選單重要操作至少44px','RWD-*的geometry.buttons','測量主選單標頭、卡片、介紹按鈕；不宣稱所有地圖裝飾標記均44px'),
('正常與2D模式','相同尺寸兩模式可用','RWD-three-*／RWD-vector-*','八尺寸各跑兩模式，共16組布局案例')]
write('reports/RWD_檢查對照.md','# RWD 十六項檢查範圍\n\n375×812、768×1024、1440×900 使用同一組檢查；逐尺寸時間、Chrome版本、預期／實際與狀態見 browser-report.json。下表將機器量測、實際操作與目視範圍分開，沒有把未測的真機、軟鍵盤或全站逐字檢查列成通過。\n\n| 項目 | 預期 | 案例／證據 | 實際範圍與限制 |\n|---|---|---|---|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in rwd_checks))

write('README_繳交說明.txt',f'''夢回 NBA｜NBA Through the Ages — W16 期末繳交包
學生：陳彥妤　學號：S11127044
課程：生活中的網頁程式設計
作品網址：{url}
原始碼：https://github.com/larinastudy01-lab/nba-policy-island
受測程式提交：{source_commit}
文件建立時間：{now}（Asia/Taipei）

先開作品網址，再閱讀 test_report.txt 與 W16_requirements_matrix.md。
主要證據：screenshots/mobile_375.png、tablet_768.png、desktop_1440.png。
改善證據：screenshots/improvements/issue01_before.png／after.png、issue02_before.png／after.png。
五個區域及互動畫面：screenshots/exploration/、interactions/、fallback/。
機器原始報告、環境、時間、步驟及 SHA-256：reports/。
本機與公開網站測試分開；公開網站結果見 reports/public/。
Phase12：video/ 有59.5秒正式配音影片、純字幕版、封面、SRT、旁白稿、分鏡、製作程式與品質報告。
正式配音MP4已納入最終ZIP；原始錄影、音訊母帶及純字幕版MP4保留本機，沒有重複裝入ZIP。
影片真實四島、三類以上互動與三種視窗尺寸均有展示；語音訊號與長度已檢查，主觀聽感請本人審聽。

這是可透過網址展示的作品與繳交文件包，沒有內含整個大型模型庫。
工作區沒有找到老師的 W16-期末作業.docx，因此提供 W16_Stage1-6_作答內容.md；未假造五頁原始版型。
reflection.txt 為 AI 協助的待本人確認草稿；個人動機、採用原因與設計歷程須由學生核實。
真人 PK 未配置，不屬已完成項目。遊戲與比分皆為模擬；本機儲存沒有跨裝置同步。
實體 iPhone／Android／iPad、macOS Safari 未測，瀏覽器視窗及觸控模擬不稱為真機。
要重跑：設定 NODE_PATH 或安裝相容 Playwright，依 reports/REPRODUCE.txt 執行。
''')

write('reports/REPRODUCE.txt','''本次重現方式（Windows PowerShell）
node --test tests/*.test.cjs
py -3 tests/check-static.py
$env:NODE_PATH='既有 Playwright 所在 node_modules 目錄'
$env:CHROME_PATH='C:/Program Files/Google/Chrome/Application/chrome.exe'
node tests/w16-browser.cjs docs/w16/vector
$env:MAP_MODE='three'
node tests/w16-browser.cjs docs/w16/three
Remove-Item Env:MAP_MODE
node tests/w16-final-browser.cjs
$env:ARTIFACT_DIR='submission/W16/reports/regression/franchise'
node tests/franchise-browser.cjs
$env:ARTIFACT_DIR='submission/W16/reports/regression/opening'
node tests/franchise-opening.cjs
$env:ARTIFACT_DIR='submission/W16/reports/regression/stylized'
node tests/stylized-browser.cjs
$env:ARTIFACT_DIR='submission/W16/reports/regression/performance'
node tests/stylized-performance.cjs
py -3 scripts/build-w16-submission.py

以上測試使用獨立 Chrome context；只建立測試用 localStorage，不操作使用者原本的 Chrome 資料。
如需重測公開版，見 tests/w16-public-browser.cjs；需確認目前已發布的是相同程式 SHA-256。
''')

improvement_text=f'''改善 01：表單錯誤可定位
修改前實測：375×812；空白中文隊名送出後，焦點 name={baseline.get('improvement01',{}).get('focused')!r}；欄位 top={baseline.get('improvement01',{}).get('nameTop')}px；aria-invalid={baseline.get('improvement01',{}).get('fieldInvalid')}。錯誤欄位位於視窗之外，底部摘要也不易看見。
AI 建議 A：改用瀏覽器原生 required 氣泡驗證，保留獨立的重複背號檢查。
AI 建議 B：沿用現有驗證規則，回傳欄位資訊，加入行內錯誤、aria-invalid／aria-describedby，聚焦並捲至首個錯誤欄位。
本次代理實作 B；原因是空白、縮寫與重複背號能使用同一套回饋，不改資料保存與驗證門檻。這是 AI 的工程選擇，學生採納原因待本人確認。
修改位置：assets/franchise-core.js validateTeam；assets/franchise-ui.js showFieldErrors／clearFieldError；assets/w16-rwd.css。
相同條件重測：{json.dumps(final.get('improvement01',{}),ensure_ascii=False)}。
真實前後圖：screenshots/improvements/issue01_before.png、issue01_after.png。

改善 02：讓歷史成為第一步，清楚返回地圖
修改前：主選單介紹區的歷史直達按鈕數={baseline.get('improvement02')}；必須先進 NBA 時光隧道再開記憶簿（兩步）。
AI 建議 A：另外製作新導覽精靈，逐步介紹歷史與收藏。
AI 建議 B：沿用原主選單與 memories 事件，介紹區加入「閱讀球迷記憶」，並將關閉標示改成「返回地圖」。
本次代理實作 B；原因是入口兩步減為一步，沒有重複維護導覽系統或變更原七項選單。學生對此方案的個人採用理由待本人確認。
修改位置：assets/franchise-ui.js render/menu/header；assets/w16-rwd.css .w16-start-actions。
相同條件重測：主選單介紹區直達按鈕數={final.get('improvement02')}，實際開啟記憶簿。
真實前後圖：screenshots/improvements/issue02_before.png、issue02_after.png。

Git 程式提交：{source_commit}。修改差異見 reports/source-change.diff。修改前與修改後均為當次 Chrome 原圖，未重建舊畫面。

改善03：公開手機冷載的等待與備援
首次公開375px測試未等到3D準備完成，原始錯誤為等待初始化逾時，畫面缺少可用的載入提示；平板與電腦當次通過。只記錄當次觀察，不推論所有網路都會發生。
AI方案A：增加載入提示與手動向量入口；AI方案B：再加12秒準備期限，逾時自動向量備援，遲到模組不建立第二個renderer。
本次AI工程實作B；學生採納原因待本人確認。index.html提供靜態提示，map-bootstrap.js處理手動／期限與單一renderer，w16-rwd.css沿用原色彩。
修改前：screenshots/improvements/issue03_before.png為原公開失敗畫面複本。修改後：issue03_after.png為實際延遲網路時的載入提示。原公開2通過／1失敗紀錄保留於reports/attempts/pre-loading-fix/public/。
重測：{json.dumps(loading.get('summary',{}),ensure_ascii=False)}；真正12秒等待、手動切換、遲到模組、單一畫布與儲存值保留，見reports/loading-report.json。
'''
write('change_log.txt','本次修改與重測紀錄\n\n'+improvement_text+'\n資料保護：原 30 隊、15 球場、20 街景、Three.js 模型／風格與 localStorage 鍵沒有刪除或改名；兩份未追蹤使用者提示詞不納入提交。回歸腳本只增加可設定的報告輸出路徑與模組路徑。')

write('decision_record.txt','''設計決策與來源（AI 整理，待學生確認）

方案比較：
像素方案：格狀 SVG／PNG、小色盤、舊合影相容素材；較適合懷舊符號，但放大後有刻意的像素邊緣。
非像素微縮方案：現有 Three.js 圓角幾何、平滑材質、城市地標、日夜光照；能表現城市差異與近景角色，需處理 WebGL、效能與向量備援。
最終延續非像素方案；這是現有程式及本次使用者明確要求，可查 assets/three-map/main.js、models.js 與 ASSET_LICENSES.md，並非本次憑空改寫美術。

可追溯的使用者設計決策 1：保留「30 隊島嶼＋15 公共球場＋20 街景＋記憶簿＋自創球隊」的主題範圍，不建立另一套網站。
證據：本次原始要求「開發原則」第 3 項及開頭；assets/island-core.js、assets/sights-core.js、docs/FRANCHISE_JOURNEY_V2.md 有既有實作。
可追溯的使用者設計決策 2：保留 Three.js 非像素美術、模型、材質與動畫，同時保護玩家 localStorage。
證據：本次原始要求「開發原則」第 4、6 項；現有正式渲染器、向量備援與既有儲存鍵。
這兩項是有文字證據的使用者指示；是否代表學生早期親自做出的原始決策與當時考量，仍需學生本人確認。沒有假造先前逐字 AI 對話或個人心路歷程。

手機操作：沿用主選單、單欄卡片、可捲動面板、搜尋、觸控按鈕與三層視角；旋轉保留年代與對戰資料。44px 觸控範圍是重要操作檢查，並不宣稱每個裝飾標記都有此尺寸。
AI 提案與最終實作差異：沒有建立另一個導覽精靈；沒有換美術或改資料鍵；採取小範圍的欄位定位與歷史入口改善。完整 A/B 方案、選擇原因與前後證據見 change_log.txt。
學生待補：選 NBA 的個人動機、當初兩種風格的比較過程、實際採用 AI 建議的個人理由、HEART 政策島參考的原始網址。
''')

request=ROOT/'submission/W16/reports/user-request.txt'
history='''AI 共創紀錄的可取得範圍
本次有真實使用者驗收要求；歷史逐字對話未提供。下列歷史段落僅為既有檔案摘要，不冒充對話原文。
主題選擇：既有 README.md／CLASSROOM.md 顯示 NBA 球隊島與歷史探索；個人選題原因待確認。
風格比較：舊 pixel 模組與現有 Three.js stylized 模組共存；本次要求明確保留非像素。
島嶼與道路：archipelago-core.js、geography/layout.js、explorer-core.js 定義 30 島與共用路網。
歷史：memory-core.js 的五個已發布事件附官方來源；42 個預留槽沒有當作完成內容。
Three.js：36 個本地 GLB 與程序幾何；見 ASSET_LICENSES.md、FRANCHISE_JOURNEY_V2.md。
本次實際代理工作指令（作業摘要，不是學生逐字發言）：先跑原測試、記錄基準；以真實 Chrome 重現空白表單；比較原生驗證與欄位定位方案；在既有主選單加歷史直達；重跑三尺寸完整流程、30 隊、15 互動、WebGL 故障備援；保存原始報告與前後圖。
本次 AI 的兩組解法與工程採用理由見 change_log.txt；學生採納與反思需本人確認。
Phase 12 使用者指令摘要（不是逐字原文）：以最新版真實網站錄影，製作不超過60秒、1080p、繁體字幕與台灣中文女聲的作品導覽，保存原始素材及製作程式，將正式影片納入W16繳交ZIP。依原始規格實測旁白長度，不生成假網站功能、不偽造比分與測試通過。

以下為可供日後使用的「建議提示詞」，未聲稱曾於歷史對話使用：
「請比較像素與非像素微縮城市對 NBA 歷史探索的可讀性與效能。」
「請只用官方史料核對事件、日期與比分，未查核事件保留為草稿。」
「請以共用 ID 保留三十隊入口、路網和舊 localStorage，不清除玩家資料。」
「請實際跑 Chromium 三種尺寸、正常及備援模式，保留失敗與重測紀錄。」

本次使用者原始驗收要求（真實原文）
'''
write('ai_prompts.txt',history+(read(request) if request.exists() else '原始要求未複製到 reports/user-request.txt；本段不捏造原文。'))

write('reflection.txt','''學習反思草稿——須由陳彥妤本人確認與修改
以下第一人稱是填寫建議，不表示 AI 能確認學生的個人經驗。

我以 NBA 作為主題，將球隊、城市與歷史故事整合成可探索的島嶼。選題的個人契機與喜歡的球隊，請由我本人補上，避免把一般球迷設定當成真實經歷。
我比較過程可從專案的兩種實作說明：舊像素素材以格狀與限色傳達懷舊，現有非像素 Three.js 以光照、圓角與微縮城市表達場景。這次驗收延續既有非像素風格，選擇的個人理由需我核實。
我用每支球隊一座島的方式組織內容，讓勇士海灣、湖人紀念點、公牛關鍵球、尼克報紙展板各有不同內容。assets/archipelago-core.js 管理分區，explorer-core.js 和 map-controller.js 保留路網與返回位置。
HTML 提供語意結構、表單與 dialog；CSS 的 grid、media query 與 minmax 調整三種螢幕；JavaScript 處理搜尋、狀態、表單與 localStorage。這次空白隊名雖被拒絕，錯誤欄位卻在畫面外，顯示「有驗證」還不代表使用者知道如何修正。
Three.js 負責 WebGL 場景與模型呈現，並不取代政策計算、球隊資料或資料儲存。WebGL 初始化失敗時，向量備援讓歷史與既有功能仍能操作。
我應以真實 Chrome 畫面與操作核對 RWD，不能只看 CSS；375、768、1440px 的搜尋、閱讀存檔、自創球隊與四回合對戰，均有獨立案例及截圖。本次312項程式測試與既有2026/11/29的311項報告分開。
我驗證 AI 功能的方法，是先記錄修改前問題、看清不同方案，再用相同條件重測。例如 issue01_before/after 的欄位定位，以及 issue02_before/after 的歷史直達入口。個人實際觀察、操作與採用原因須由我本人補充。
未來我希望用實體手機檢查效能與觸控、測試 Safari 和弱網，並在具備後端設定與兩位真實參與者後驗證真人 PK。未測到的項目不能寫成已完成。
''')

assets=load(ROOT/'assets/models/manifest.json',[])
asset_lines=['素材授權與參考說明（依專案現存紀錄整理）','',
'Three.js r187／0.187.0：three.js authors，MIT；https://github.com/mrdoob/three.js/tree/r187 。本地 prototype/three-islands/vendor/three-r187/ 保留 LICENSE；沒有重新授權。',
'模型逐件來源如下。CC0、CC BY 3.0、CC BY 4.0 分別沿用各作者原授權；修改為統一色盤、移除攝影 PBR、靜態網格合併與量化，保留必要骨架／動畫。完整原始與優化雜湊見 assets/models/manifest.json、sources.json。']
for a in assets:
    asset_lines+=['',f"名稱：{a['name']}（{a['id']}）",f"作者：{a['author']}；授權：{a['license']}",f"來源：{a['source']}",f"使用檔案：{a['path']}；依 assets/three-map/model-catalog.js 與 downloaded-assets.js 按需布置。"]
asset_lines+=['','原創程序模型：assets/three-map/models.js、cities.js、world.js；城市、圓角人物、基地、道路與地標藝術化配置由本專案程式生成。虛構球隊三種幾何隊徽位於 franchise-core.js；不等同真實隊徽。',
'NBA 30 隊隊徽與商標：使用者提供原圖及等比衍生圖，位於 assets/team/、prototype/three-islands/assets/team/。商標與圖像權利屬各權利人；不屬 CC0，本次未確認額外使用授權。不宣稱可商用或官方背書。原圖未替換，可另外提供原創幾何隊徽方案。',
'地理資料：Natural Earth contributors／Tom Patterson、Nathaniel Vaughn Kelso；Public Domain；https://www.naturalearthdata.com/about/terms-of-use/ 。投影與遊戲位移見 assets/geography/sources.json。',
'音效：assets/audio/journey-bounce.wav、assets/shot-hit.wav、assets/round-end.wav 為專案合成音效，非轉播或商業歌曲。',
'歷史內容：memory-core.js 的專案策展短文，附 NBA／球隊官方連結；展板、紀念點與遊戲畫面不是歷史影像。本次核對勇士2015冠軍、Jordan1998關鍵球、Willis Reed1970回歸及Kobe紀念頁；其他未公開事件未擴張發布。',
'HEART 政策島：本次要求列為參考項目，但現有 ASSET_LICENSES.md 沒有 HEART 的具體網址、作者、素材或授權紀錄。尚無法確認實際借鑑程度；請學生補上原始來源及參考方式。不把 HEART 圖片／程式視為已取得授權，也不宣稱曾下載。',
'本次未新增外部圖片、模型、付費 API 或 AI 生成截圖。']
write('素材授權說明.txt','\n'.join(asset_lines))

write('作品導覽稿.txt','''30 秒精簡版（草稿，請實際朗讀計時）
歡迎來到夢回 NBA。我把三十支球隊設計成相連的城市島嶼，透過球迷記憶簿閱讀籃球歷史，也能換裝、合影與體驗投籃。你可以建立自己的第三十一隊，進行離線快速對戰。網站支援手機、平板與電腦；三維場景無法啟動時，也能透過向量地圖繼續探索。
操作：主選單 → 搜尋勇士 → 返回地圖 → 閱讀球迷記憶 → 我的球隊 → 快速對戰。

60 秒正式版（草稿，請學生以本人語速調整）
這是我的期末作品「夢回 NBA」，一座結合籃球歷史、城市文化與互動學習的數位島嶼。三十支球隊各有島嶼，另有十五座公共球場和二十處街景。訪客可搜尋球隊、查看球館，再閱讀勇士冠軍夜、湖人紀念牆、公牛關鍵跳投與尼克的隊史展板。除了閱讀，還能儲存球迷造型、收藏合影、體驗三十秒投籃，或比較門票分配政策。自創球隊可設定隊徽、隊色與球員，再到專屬島進行離線快速對戰。本次以真實 Chrome 測試三種指定尺寸，修正表單錯誤找不到欄位的問題，並把歷史閱讀移到主選單第一層。所有截圖與測試紀錄都保留；真人連線尚未配置，模擬比分也不冒充 NBA 即時資料。
操作：0–10秒全島／日夜 → 10–25秒四個區域與記憶 → 25–40秒造型、投籃、政策 → 40–50秒自創隊與對戰 → 50–60秒三尺寸與兩項改善。

8 分鐘期末簡報延伸版（各段按實際操作調整）
0:00–0:45 選題與世界觀：說明 NBA、城市文化與自由探索的關聯，個人選題動機由學生補上。
0:45–1:30 方案比較：對照既有像素素材與現有非像素 Three.js；說明延續微縮城市、保留向量備援與舊資料。
1:30–2:45 四個區域：搜尋勇士、湖人、公牛、尼克；開啟資訊面板與已發布的隊史，示範關閉與返回全島。
2:45–3:40 球迷記憶：主選單直達、來源、標記已閱讀、重新整理讀回；紀念內容沒有強制計分。
3:40–4:40 三種互動：儲存造型、收藏合影、門票三方案試算；簡述三十秒投籃的實際結算證據。
4:40–5:40 我的球隊：改隊名、配色、隊徽與球員；拒絕空白及重複背號；儲存、專屬島、快速對戰。
5:40–6:40 RWD：對照375／768／1440真實截圖，說明單／雙／四欄、觸控與旋轉保存。
6:40–7:25 AI 除錯：展示 issue01／02 前後圖、AI兩方案、選擇理由與重測；學生區分自己的決策和 AI 建議。
7:25–8:00 授權、限制與反思：模型署名、隊徽使用權待確認、真人PK未配置、真機待驗，以及下一步。

本檔是課堂口頭導覽講稿。Phase 12 的影片、實測旁白長度、字幕及製作程式另見 video/；以 video/video_manifest.json 實際存在的輸出為準。
''')

requirements=[
('有名稱、故事與視覺風格的首頁','夢回NBA／籃球歷史旅程／非像素微縮城市','index.html；assets/franchise-ui.js；assets/three-map/','RWD-three-375x812','screenshots/mobile_375.png','已實作並測試'),
('至少四個不同原創探索區域','勇士、湖人、公牛、尼克的球館、城市與已發布記憶；另加自創島','assets/city-landmarks.js；memory-core.js；franchise-world.js','F01-30-TEAMS；HISTORY-4-ISLANDS','screenshots/exploration/','依實際案例狀態'),
('至少三種可實作的有意義互動','搜尋、閱讀與保存、自創隊與四回合對戰；另有政策／投籃／購物','script.js；memory-ui.js；franchise-ui.js','F04-*；F05-*；F11-F12-*','screenshots/interactions/','依實際案例狀態'),
('375／768／1440px可閱讀與操作','三種指定尺寸，各跑3D與2D及三種完整流程','assets/w16-rwd.css；franchise.css','RWD-*；F04-*；F05-*；F11-F12-*','三張主截圖；reports/browser-report.json','瀏覽器模擬通過狀態見報告；非真機'),
('返回、切換與導覽','原七項主選單／搜尋清單／返回地圖／全島','assets/franchise-ui.js；map-controller.js','F01-30-TEAMS；F02-F03','screenshots/interactions/','依實際案例狀態'),
('個人化與進度','球迷造型、記憶簿已讀、自創球隊與戰績；原鍵保留','fan-core.js；memory-core.js；franchise-core.js','F05-*；F06-F07；F13','reports/regression-report.json','已測本機保存；沒有雲端同步'),
('AI提示詞與自主決策紀錄','本次真實指令、可取得的歷史摘要、兩種方案與決策來源','ai_prompts.txt；decision_record.txt','文件稽核','reports/user-request.txt','已整理；學生個人決策與動機待本人確認'),
('至少兩次真實改善與重測','錯誤欄位定位／主選單歷史直達','franchise-core.js；franchise-ui.js；w16-rwd.css','baseline/final improvement01／02','screenshots/improvements/','前後圖與相同條件實測；理由草稿待本人確認'),
('素材來源及授權','MIT／CC0／CC BY逐件來源、程序模型、隊徽權利揭露','ASSET_LICENSES.md；素材授權說明.txt','靜態檢查及manifest','assets/models/manifest.json','已整理；隊徽額外使用權與HEART網址待補'),
('W16學習單Stage1–6','工作區無原始docx，提供可轉填的完整Markdown內容','W16_Stage1-6_作答內容.md','工作區docx檢查','README_繳交說明.txt','已提供替代內容；未宣稱原五頁版型已填寫')]
write('W16_requirements_matrix.md','# W16 需求追蹤矩陣\n\n原始老師學習單未提供；本表逐項對照本次使用者提供的最低要求，不宣稱取得老師未提供的版型。\n\n| 要求 | 實作功能 | 檔案位置 | 測試案例 | 證據 | 狀態／限制 |\n|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in requirements)+'\n\n| 編號 | 功能 | 案例 | 狀態 | 範圍 |\n|---|---|---|---|---|\n'+feature_table+'\n\n本次實測結果以 reports/browser-report.json 與 test_report.txt 為準；未完成項目不計入符合。')

rwd_rows=[]
for w,h in [(375,812),(768,1024),(1440,900)]:
    rwd_rows.append(f'{w}×{h}：3D {status(f"RWD-three-{w}x{h}")}；2D {status(f"RWD-vector-{w}x{h}")}；搜尋 {status(f"F04-{w}")}；閱讀 {status(f"F05-{w}")}；自創隊與對戰 {status(f"F11-F12-{w}")}')
team_case=lookup.get('F01-30-TEAMS',{})
team_count=len(team_case.get('actual',[])) if isinstance(team_case.get('actual'),list) else 0
write('test_report.txt',f'''W16 正式驗收報告
產生時間：{now}
程式提交：{source_commit}
本機受測工作區原始HEAD：{final.get('commit','未取得')}；工作區內容以 browser-report.json 的 sourceSHA256 為準。
環境：{json.dumps(final.get('environment',{}),ensure_ascii=False)}
本機位址：{final.get('base','未取得')}，保留 /nba-policy-island/ 子路徑。

指定尺寸驗收：
{chr(10).join(rwd_rows)}
額外尺寸：320×568、390×844、844×390、1024×768、1920×1080；各自3D／2D的結果見 RWD 案例。
五區域：勇士、湖人、公牛、尼克及自創球隊；歷史只開啟已發布記憶，沒有虛構42個未公開內容。
30隊入口：實際記錄 {team_count}／30 筆；{status('F01-30-TEAMS')}。
15代表互動：reports/F01-F15_案例對照.md；原始案例含時間、尺寸、前置條件、步驟、預期與實際。

本次程式測試：總數 {unit['tests']}，通過 {unit['pass']}，失敗 {unit['fail']}，略過 {unit['skipped']}。
本機Chrome正式案例：通過 {summary['passed']}、失敗 {summary['failed']}。首次完整驗收為{initial_acceptance.get('summary',{}).get('passed')}通過／{initial_acceptance.get('summary',{}).get('failed')}失敗；該失敗是F13腳本誤找不存在的獨立資料重讀按鈕，核對原碼後改驗本機資料重新整理讀回。沒有新增即時API或降低既有測試標準。原始失敗保留於reports/attempts/pre-loading-fix/。
舊stylized／performance手機腳本首次各有1筆操作逾時：未關閉既有W16自動主選單就點地圖設定。失敗log、報告及同版本重現畫面保留於reports/attempts/legacy-before-landing-fix/。修改測試前置動作為實際按「返回地圖」，所有原斷言保留，再重跑全套。最新退出碼見suite-exits.json，失敗沒有被刪除或忽略。
未測試範圍共4類：實體手機平板、Safari、真人PK、不同GPU／弱網長時間效能；不把未測試算作通過。
套件回歸：{json.dumps(legacy,ensure_ascii=False)}
Console error：{len([x for x in final.get('console',[]) if x['type']=='error'])}；未捕捉例外：{len(final.get('pageErrors',[]))}；HTTP404：{len([x for x in final.get('httpErrors',[]) if x['status']==404])}。
故意停用WebGL的案例為預期故障注入，另列F15-WEBGL-FAIL，不將預期的WebGL建立失敗混稱正常載入錯誤。

正常／邊界／錯誤：有效隊名與球員；空白隊名、重複背號；搜尋無結果；購物超額；四回合重複動作防護與一次發獎；重新整理存讀；投籃重開與離場；旋轉保存。具體範圍以原始案例及既有單元測試為準。
三項改善與同條件重測詳見 change_log.txt。前後截圖均為真實Chrome。第三項來自公開手機冷載逾時，新增載入／手動／12秒備援測試：{json.dumps(loading.get('summary',{}),ensure_ascii=False)}。之後重跑完整程式與瀏覽器驗收。
歷史2026/11/29的311項測試只保留為舊紀錄。本次baseline/unit.log是重新執行的修改前311項；regression/unit.log是修改後312項，不能相加當作不同功能數量。

公開網站：{url}
公開測試：{json.dumps(public.get('summary',{'status':'尚未產生公開測試，不能宣稱通過'}),ensure_ascii=False)}；詳見 reports/public/，與本機報告分開。
版本一致性：公開版受測檔案SHA-256與本機程式比對見公開報告；若尚無報告即為待驗。

已知限制：
1. Chrome尺寸與觸控模擬不是實體手機或平板；實體裝置、macOS Safari未測。
2. 同一桌面硬體量得的FPS不是實體手機承諾；長時間、弱網與不同GPU待測。
3. Supabase未配置，真人跨裝置PK未測且未開放；沒有假玩家。
4. F13只驗收本機球隊與球員資料重讀；沒有NBA即時API或獨立遠端資料更新功能。
5. 原15款小遊戲的回歸不表示15款歷史改造或90組完整真機終局都完成。
6. 學習反思、個人動機及AI採用理由須學生確認；HEART來源與NBA隊徽使用權待補。
7. 工作區無原始W16 docx，提供Stage1–6 Markdown，沒有假造老師版型。

截圖檔案對照：reports/screenshots-manifest.json，含尺寸、時間及SHA-256。

本次效能原始採樣（不是實體裝置）：
{perf_summary}
手機模擬冷啟動若低於30 FPS，維持未達30目標的註記，不以暖機數字取代冷啟動結果。效能腳本的6項檢查是靜止停止重繪、照明、資源穩定與無執行錯誤，不代表保證任何裝置達到30／60FPS。
''')

write('W16_Stage1-6_作答內容.md',f'''# W16 期末學習單作答內容

陳彥妤｜S11127044｜生活中的網頁程式設計

作品：夢回 NBA｜NBA Through the Ages

網址：{url}

工作區沒有老師的原始 DOCX。本稿依本次需求整理六個階段，供轉填，**不宣稱六階段題名或分頁與老師原件完全相同**。第一人稱反思、個人動機及採用原因待本人確認。

## Stage 1：主題、問題與使用者

主題是以 NBA 球隊與城市為單位的島嶼探索。使用者是球迷、初次認識 NBA 的訪客，以及課堂展示的老師。要解決的問題是球隊資訊、城市文化、歷史故事及互動分散，並且不同尺寸的閱讀與操作方式不同。網站以可搜尋的三十隊、十五公共球場、二十街景、五個已發布歷史記憶及個人化進度組織內容。個人為何選題需學生以實際經驗補充。

## Stage 2：兩種視覺方案與自主設計

| 比較 | 像素方案 | 現有非像素微縮方案 |
|---|---|---|
| 表現 | 限色、格狀SVG／PNG、懷舊符號 | Three.js、圓角模型、平滑材質、城市差異與光照 |
| 操作／限制 | 既有相容素材與舊合影 | 需按需載入、畫質調整及WebGL備援 |
| 本次選擇 | 保留舊資料相容 | 延續正式風格，不大幅重做 |

有原始文字支持的使用者要求是保留三十隊島嶼等完整範圍，以及保留現有非像素美術與玩家儲存。證據與是否屬本人早期自主決策的確認項目見 decision_record.txt。AI工程建議不能改寫成學生過去的親身決定。

## Stage 3：結構、程式與可操作功能

HTML 用 index.html 的語意區塊、表單、按鈕及dialog建立操作介面。CSS 用 assets/w16-rwd.css 的grid與768／1200px斷點，令主選單單／雙／四欄排列；長面板可垂直捲動。JavaScript 以script.js整合入口，memory-ui.js處理閱讀，franchise-core.js處理球隊驗證與對戰，franchise-ui.js處理呈現。Three.js負責3D，map-controller.js共用導航契約，向量地圖作備援。

本次關鍵程式說明：validateTeam除了valid與errors，新增issues欄位定位資料；showFieldErrors建立文字提示，以aria-invalid及aria-describedby連到欄位，再聚焦與捲至第一個錯誤。沒有改名或清空原localStorage鍵。資料運算與呈現分離，因此同一球隊與閱讀進度可在3D／2D沿用。

## Stage 4：AI共創與方案選擇

本次提示詞真實原文與歷史紀錄可得範圍見ai_prompts.txt。舊對話沒有原文時只提供摘要或明確標為建議提示詞。AI比較了原生氣泡驗證與行內定位、另設新導覽與沿用主選單。實作選擇是欄位定位及原選單歷史直達；學生本人採用原因請核實後補寫。

## Stage 5：測試、兩項改善與重測

{chr(10).join('- '+x for x in rwd_rows)}

本次程式測試 {unit['pass']}／{unit['tests']}；Chrome案例通過{summary['passed']}、失敗{summary['failed']}。三十隊入口記錄{team_count}筆。五區域、十五代表互動及邊界測試詳見test_report.txt與reports/。

改善01：空白隊名被拒絕後，欄位原在畫面外，改成行內提示及焦點定位。改善02：主選單第一層可直接讀歷史，並明確返回地圖。每項均有AI兩方案、修改前後圖與同條件重測，見change_log.txt及screenshots/improvements/。

## Stage 6：反思、授權與繳交

反思草稿見reflection.txt，由學生本人核實個人經驗。透過本次案例可說明：拒絕錯誤輸入還需要可找到的回饋；CSS分析不能替代真實瀏覽器；通過單元測試不能推論真機操作或即時連線。素材來源與36個GLB署名見素材授權說明.txt。NBA隊徽不屬CC0；HEART原始網址待本人補充。

作品已存在原網址，公開驗收與版本一致性見reports/public/。繳交包包含三尺寸截圖、五區域、互動與前後改善證據。實體裝置、Safari、弱網及真人PK未驗證；沒有宣稱未完成項目通過。原始老師DOCX取得後，仍需本人轉填並對照正式題目與繳交規則。
''')
dump('reports/package-summary.json',{'generatedAt':now,'sourceCommit':source_commit,'unit':unit,'acceptance':summary,'teams':team_count,'images':len(images),'public':public.get('summary',{}),'pending':['學生反思與決策確認','原始老師版型轉填（若老師另要求）','HEART來源','NBA隊徽使用權','真機與Safari','真人PK未配置']})
print(json.dumps({'unit':unit,'acceptance':summary,'teams':team_count,'screenshots':len(images),'public':public.get('summary',{})},ensure_ascii=False))
