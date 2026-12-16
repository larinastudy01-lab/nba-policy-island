/* One 3D world. Loading ends only after its first rendered frame. */
(function(root){
  'use strict';
  const $=id=>document.getElementById(id),TIMEOUT_MS=45000;
  let boot,renderer,timer,rejectReady,settled=false,phase='loading';
  function status(message){$('map-loading-status').textContent=message;}
  function fail(error){
    if(phase==='error')return;
    settled=true;clearTimeout(timer);phase='error';root.NBA_MAP_BOOT_ERROR=String(error.message||error);
    const reject=rejectReady;rejectReady=null;reject?.(error);
    renderer?.dispose();document.body.dataset.bootState='error';$('island-map').setAttribute('aria-busy','false');
    $('map-loading').hidden=false;$('map-loading').setAttribute('role','alert');
    $('map-loading-title').textContent=error.code==='WEBGL_UNSUPPORTED'?'裝置無法啟動 3D':'3D 世界暫時無法載入';
    status(error.code==='WEBGL_UNSUPPORTED'?'請使用支援 WebGL 的瀏覽器，並確認硬體加速已開啟。':'請確認網路連線後重新載入。你的本機探索紀錄會保留。');
    $('map-retry').hidden=false;$('map-retry').focus({preventScroll:true});
  }
  function start(initialize){
    if(boot)return boot;
    $('map-retry').addEventListener('click',()=>location.reload());$('island-map').setAttribute('aria-busy','true');status('正在載入 3D 場景程式…');
    boot=(async()=>{try{
      const deadline=new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error('3D startup exceeded 45 seconds')),TIMEOUT_MS);});
      const world=(async()=>{
        const module=await import('./three-map/main.js?entry=direct-3d-v1');if(settled)return;
        status('正在建立 NBA 群島並繪製場景…');renderer=module.prepare();root.NBA_MAP_RENDERER='three';
        await new Promise((resolve,reject)=>{rejectReady=reject;try{initialize({renderer,onReady:resolve});}catch(error){reject(error);}});
      })();
      await Promise.race([world,deadline]);if(settled)return;
      settled=true;rejectReady=null;clearTimeout(timer);phase='ready';document.body.dataset.bootState='ready';$('island-map').setAttribute('aria-busy','false');$('map-loading').hidden=true;
    }catch(error){fail(error);}})();return boot;
  }
  root.NBAMapBoot={start,fail,state:()=>({phase,timeoutMs:TIMEOUT_MS,error:root.NBA_MAP_BOOT_ERROR||null})};
  document.addEventListener('DOMContentLoaded',()=>{
    if(typeof root.initializeIsland==='function')start(root.initializeIsland);
    else fail(new Error('The application script did not load'));
  },{once:true});
})(globalThis);
