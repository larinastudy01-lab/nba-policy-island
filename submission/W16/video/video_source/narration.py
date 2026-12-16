from pathlib import Path
import asyncio, json, sys, subprocess, re
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'node_modules/python-video-tools'))
import edge_tts,imageio_ffmpeg
OUT=Path(__file__).resolve().parents[1]
TEXTS=[
'歡迎來到夢回 NBA，一座結合籃球歷史與互動探索的數位島嶼。',
'我將 NBA 球隊設計成彼此相連的島嶼，讓球迷透過地圖探索不同城市。',
'訪客可以自由切換球隊、認識城市特色，並透過球迷記憶簿閱讀籃球故事。',
'除了閱讀歷史，玩家還能自訂角色、挑戰籃球遊戲，並保存自己的探索紀錄。',
'玩家也能建立自己的球隊、探索專屬島嶼，打造屬於自己的籃球傳奇。',
'透過 HTML、CSS、JavaScript 與 AI 共創，我完成跨裝置設計，並以實際測試持續改善操作體驗。',
'夢回 NBA，讓每一球都有故事。']
def duration(p):
 r=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-i',str(p),'-f','null','-'],capture_output=True)
 m=re.search(r'Duration: (\d+):(\d+):(\d+\.\d+)',r.stderr.decode(errors='replace'))
 if not m:raise RuntimeError('Cannot measure actual TTS duration')
 h,mn,s=map(float,m.groups());return h*3600+mn*60+s
async def main():
 target=OUT/'video_source/audio';target.mkdir(parents=True,exist_ok=True)
 (OUT/'narration.txt').write_text('\n\n'.join(TEXTS)+'\n',encoding='utf-8')
 result={'voice':'zh-TW-HsiaoChenNeural','rate':'+0%','generated':False,'segments':[]}
 try:
  for i,text in enumerate(TEXTS):
   p=target/f'voice_{i+1}.mp3'
   if not p.exists() or p.stat().st_size<1000:await asyncio.wait_for(edge_tts.Communicate(text,voice=result['voice'],rate=result['rate']).save(str(p)),timeout=40)
   seconds=duration(p);result['segments'].append({'text':text,'file':p.relative_to(OUT).as_posix(),'seconds':seconds});print(i+1,seconds,flush=True)
  result['generated']=True
 except Exception as e:result['error']=repr(e);print('Natural narration unavailable:',repr(e),flush=True)
 (OUT/'video_source/narration-measurements.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
asyncio.run(main())
