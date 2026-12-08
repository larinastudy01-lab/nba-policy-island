// Run with Node + Playwright + Chromium. Example:
// CHROME_PATH=/path/to/chrome node tests/w16-browser.cjs ./docs/w16/screenshots
// Pass a checkout path as second argument to test a different revision.
const {chromium}=require('playwright');
const http=require('http'),fs=require('fs'),path=require('path'),assert=require('node:assert/strict');
const out=path.resolve(process.argv[2]||'docs/w16/screenshots'),root=path.resolve(process.argv[3]||path.join(__dirname,'..'));
fs.mkdirSync(out,{recursive:true});
const mime={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.png':'image/png','.json':'application/json','.glb':'model/gltf-binary','.jpg':'image/jpeg','.webp':'image/webp','.wav':'audio/wav'};
const server=http.createServer((req,res)=>{let f=path.resolve(root,'.'+decodeURIComponent(new URL(req.url,'http://localhost').pathname));if(!f.startsWith(root+path.sep)&&f!==root){res.writeHead(403);return res.end();}if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');if(!fs.existsSync(f)){res.writeHead(404);return res.end();}res.setHeader('content-type',mime[path.extname(f)]||'application/octet-stream');fs.createReadStream(f).pipe(res)});
const sizes=[[375,812,'mobile'],[768,1024,'tablet'],[1440,900,'desktop']];
(async()=>{await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port;
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const report={date:new Date().toISOString(),browser:browser.version(),mode:'Chromium headless, CSS viewport; simulated touch, not physical devices',layouts:[],errors:[]};
const measure=async p=>p.evaluate(()=>{const d=document.querySelector('#journey-dialog'),g=d.querySelector('.journey-tabs,.era-cards');return{viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,dialogWidth:d.clientWidth,dialogScroll:d.scrollWidth,gridColumns:g?getComputedStyle(g).gridTemplateColumns.split(' ').length:null,buttons:g?[...g.querySelectorAll('button')].map(x=>({text:x.textContent.trim(),height:Math.round(x.getBoundingClientRect().height)})):[],horizontalOverflow:document.documentElement.scrollWidth>innerWidth||d.scrollWidth>d.clientWidth+1};});
const save=async(p,name)=>p.screenshot({path:path.join(out,name),animations:'disabled',timeout:60000});
try{for(const [width,height,label] of sizes){const context=await browser.newContext({viewport:{width,height},deviceScaleFactor:1,hasTouch:width<1024,isMobile:width===375});await context.addInitScript(()=>{localStorage.setItem('nba-policy-island:opening:v1','seen');localStorage.setItem('nba-policy-island:tutorial:v1','done');});const p=await context.newPage();const entry={width,height,checks:{},errors:[]};report.layouts.push(entry);p.on('pageerror',e=>entry.errors.push(e.message));try{
await p.goto(origin+(process.env.MAP_MODE==='three'?'/?':'/?map=2d'),{waitUntil:'domcontentloaded',timeout:60000});await p.waitForSelector('#journey-menu-open',{timeout:60000});await p.waitForFunction(()=>!!window.NBAFranchiseUI?.open);await p.waitForTimeout(300);
entry.renderer=await p.locator('body').getAttribute('data-renderer');
const d=p.locator('#journey-dialog');entry.autoLanding=await d.isVisible();
assert.equal(entry.autoLanding,width<1024);entry.checks.landing=true;
if(width===1440){await save(p,'desktop_map.png');await p.locator('#journey-menu-open').click();}
await p.waitForSelector('.journey-tabs');
entry.menu=await measure(p);assert.equal(entry.menu.gridColumns,width===375?1:width===768?2:4);assert(!entry.menu.horizontalOverflow);assert(entry.menu.buttons.every(b=>b.height>=44));entry.checks.menu=true;
await save(p,label+'_'+width+'.png');
if(width===375)await save(p,'fix01_after.png');
// Function 1: team directory search, zero-results validation and clear.
await p.locator('[data-journey=teams]').click();await p.locator('#team-search').fill('Lakers');assert.equal(await p.locator('#station-list button:visible').count(),1);assert.match(await p.locator('#station-list button:visible').innerText(),/湖人/);assert.equal(await p.locator('#team-search-status').evaluate(e=>getComputedStyle(e).color),'rgb(52, 87, 101)');await save(p,label+'_teams.png');
await p.locator('#team-search').fill('zzzz-no-team');assert.equal(await p.locator('#station-list button:visible').count(),0);await p.locator('#team-search-clear').click();assert.equal(await p.locator('#station-list button:visible').count(),30);entry.checks.teamSearch=true;
await p.locator('#toggle-directory').click();await p.locator('#journey-menu-open').click();
// Function 2: era switch, visible selected state and quick history link.
await p.locator('[data-journey=time]').click();entry.era=await measure(p);assert.equal(entry.era.gridColumns,width===375?1:width===768?2:3);assert(!entry.era.horizontalOverflow);
entry.historyButtonY=await p.locator('.w16-era-tools button').evaluate(e=>Math.round(e.getBoundingClientRect().top));await save(p,label+'_history.png');if(width===768)await save(p,'fix02_after.png');
await p.locator('[data-era=dynasty]').click();assert.equal(await p.locator('[data-era=dynasty]').getAttribute('aria-pressed'),'true');assert.equal(await p.evaluate(()=>NBAJourney.settings().era),'dynasty');assert.equal(await p.locator('[data-era][aria-pressed=true]').count(),1);entry.checks.era=true;
await p.locator('.w16-era-tools [data-journey=memories]').click();assert(await p.locator('#memory-dialog').isVisible());entry.checks.history=true;await p.locator('#memory-dialog').press('Escape');
await p.locator('#journey-menu-open').click();await p.locator('[data-journey=franchise]').click();await p.locator('#franchise-form [name=name]').fill('');await p.locator('#franchise-form button[type=submit]').click();assert.match(await p.locator('#journey-message').getAttribute('class'),/journey-error/);await p.locator('#franchise-form [name=name]').fill('W16 測試隊');await p.locator('#franchise-form button[type=submit]').click();assert.equal(await p.evaluate(()=>NBAFranchiseUI.state().team.name),'W16 測試隊');entry.checks.form=true;
await p.locator('#journey-back').click();await p.locator('[data-journey=championship]').click();await p.locator('#championship-form button[type=submit]').click();
const action=p.locator('#champ-action');await action.waitFor({state:'visible'});await action.scrollIntoViewIfNeeded();await save(p,label+'_game.png');if(width<1024)await action.tap();else await action.click();assert((await p.evaluate(()=>NBAFranchiseUI.state().active?.turns.length||0))>=1);entry.checks.game=true;
await p.setViewportSize({width:height,height:width});assert(await action.isVisible());assert(await p.evaluate(()=>NBAFranchiseUI.state().active?.turns.length>=1));entry.checks.resize=true;
}catch(e){entry.errors.push(e.message);console.error(width,e.message);await save(p,label+'_error.png').catch(()=>{});}finally{console.log(JSON.stringify(entry));await context.close()}}
}finally{await browser.close();server.close();fs.writeFileSync(path.join(out,'browser-report.json'),JSON.stringify(report,null,2));if(report.layouts.some(x=>x.errors.length))process.exitCode=1;}})().catch(e=>{console.error(e);server.close();process.exitCode=1;});
