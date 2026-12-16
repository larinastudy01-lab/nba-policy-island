"""Validate the actual exports using complete FFmpeg decode plus independent OpenCV."""
from pathlib import Path
import sys,json,subprocess,re,hashlib,wave
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'node_modules/python-video-tools'))
import cv2,numpy as np,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
OUT=Path(__file__).resolve().parents[1];SRC=OUT/'video_source';QA=SRC/'rendered';QA.mkdir(exist_ok=True)
FF=imageio_ffmpeg.get_ffmpeg_exe();manifest=json.loads((OUT/'video_manifest.json').read_text(encoding='utf-8'))
report={'method':'Complete FFmpeg decode and independent OpenCV inspection; ffprobe equivalent','files':[],'subjectiveAudioListening':False,'physicalDeviceTest':False}
for row in manifest['files']:
 p=OUT/row['file']
 decode=subprocess.run([FF,'-v','error','-xerror','-i',str(p),'-f','null','-'],capture_output=True)
 assert decode.returncode==0,decode.stderr.decode('utf-8',errors='replace')
 info=subprocess.run([FF,'-hide_banner','-i',str(p)],capture_output=True).stderr.decode('utf-8',errors='replace')
 assert 'Video: h264' in info and 'Audio: aac' in info
 (QA/(p.stem+'_streams.txt')).write_text(info,encoding='utf-8')
 cap=cv2.VideoCapture(str(p));fps=cap.get(cv2.CAP_PROP_FPS);frames=int(cap.get(cv2.CAP_PROP_FRAME_COUNT));w=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH));h=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
 assert (w,h)==(1920,1080) and fps==30 and 55<=frames/fps<=60
 count=0;black=[];same_runs=[];run=0;previous=None
 while True:
  ok,bgr=cap.read()
  if not ok:break
  gray=cv2.cvtColor(cv2.resize(bgr,(192,108)),cv2.COLOR_BGR2GRAY)
  if np.mean(gray)<3:black.append(count/fps)
  if previous is not None and np.array_equal(gray,previous):run+=1
  else:
   if run>=30:same_runs.append({'start':(count-run-1)/fps,'seconds':(run+1)/fps})
   run=0
  previous=gray;count+=1
 cap.release();assert count==frames and not black
 volume=subprocess.run([FF,'-hide_banner','-i',str(p),'-af','volumedetect','-vn','-f','null','-'],capture_output=True).stderr.decode('utf-8',errors='replace')
 peak=float(re.search(r'max_volume: (-?[\d.]+) dB',volume).group(1));assert peak<0
 audio=subprocess.run([FF,'-v','error','-i',str(p),'-map','0:a:0','-ac','1','-ar','48000','-f','s16le','pipe:1'],capture_output=True,check=True)
 audio_duration=len(audio.stdout)/96000;assert abs(audio_duration-frames/fps)<.1
 report['files'].append({'file':row['file'],'decodePassed':True,'decodedFrames':count,'duration':frames/fps,'width':w,'height':h,'fps':fps,'videoCodec':'h264','audioCodec':'aac','blackFrames':black,'exactStaticRuns':same_runs,'audioPeakDBFS':peak,'decodedAudioDuration':audio_duration,'audioVideoDurationDifference':abs(audio_duration-frames/fps),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 print('decoded',row['file'],count,flush=True)

formal=OUT/manifest['files'][0]['file'];cap=cv2.VideoCapture(str(formal))
times=[1,6,10,13,16,18.7,21.3,25,28.3,32.5,36.8,39.5,42.2,46,51.8,53.8,57]
sheet=Image.new('RGB',(1536,390*6),(8,24,39));draw=ImageDraw.Draw(sheet);ft=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',21)
for i,t in enumerate(times):
 cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,bgr=cap.read();assert ok
 im=Image.fromarray(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB));im.resize((512,288)).save(QA/f'frame_{t:05.1f}.png')
 x=(i%3)*512;y=(i//3)*390;sheet.paste(im.resize((512,288)),(x,y));draw.text((x+12,y+302),f'{t:.1f} 秒',font=ft,fill='white')
 if t==57:
  qr=cv2.QRCodeDetector().detectAndDecode(bgr)[0];assert qr==manifest['qrTarget'];report['finalFrameQR']=qr
  im.save(QA/'ending_full.png')
cap.release();sheet.save(QA/'contact_sheet.png')
cover=cv2.imdecode(np.frombuffer((OUT/'W16_夢回NBA_影片封面.png').read_bytes(),dtype=np.uint8),cv2.IMREAD_COLOR);assert cover is not None
assert cv2.QRCodeDetector().detectAndDecode(cover)[0]==manifest['qrTarget'];report['coverQR']=manifest['qrTarget']
font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',34)
draw=ImageDraw.Draw(Image.new('RGB',(1920,1080)))
for cue in manifest['cues']:
 assert 0<=cue['start']<cue['end']<=60
 # Recreate the same line wrapping and confirm the allocated two-line safe band.
 lines=['']
 for c in cue['text']:
  if draw.textlength(lines[-1]+c,font=font)>1640:lines.append(c)
  else:lines[-1]+=c
 assert len(lines)<=2 and max(draw.textlength(s,font=font) for s in lines)<=1640
report['subtitles']={'cues':len(manifest['cues']),'maxLines':2,'websiteBottom':976,'subtitleSafeTop':985,'boundsPassed':True,'timingSource':'Measured individual MP3 duration and muxed starts; same cues render SRT and burned captions'}
def pcm(name):
 with wave.open(str(SRC/'audio'/name),'rb') as f:return np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)/32768
mixed=pcm('voice_music.wav');music=pcm('music_only.wav')*.26/.65;voice=mixed-music
active=np.concatenate([np.arange(int(c['start']*48000)*2,int(c['end']*48000)*2) for c in manifest['cues']])
ratio=20*np.log10(np.sqrt(np.mean(voice[active]**2))/np.sqrt(np.mean(music[active]**2)))
assert ratio>12;report['narrationOverMusicRMSDB']=float(ratio)
record=json.loads((SRC/'recording-manifest.json').read_text(encoding='utf-8'))
assert record['errors']==[]
assert all(name in record['clips'] for name in ['warriors','lakers','bulls','knicks','avatar','shooting','memory','franchise'])
assert record['clips']['shooting']['hits']>0 and record['clips']['shooting']['finalHits']>0
assert len(record['clips']['franchise']['result']['turns'])==4
report['rawRecordings']=[]
for name,row in record['clips'].items():
 p=OUT/row['file'];cap=cv2.VideoCapture(str(p));assert cap.isOpened()
 report['rawRecordings'].append({'name':name,'file':row['file'],'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'duration':cap.get(cv2.CAP_PROP_FRAME_COUNT)/cap.get(cv2.CAP_PROP_FPS),'viewport':row['viewport']});cap.release()
for size in [375,768,1440]:assert record['clips']['rwd_'+str(size)]['viewport']['width']==size
report['contentEvidence']={'fourIslands':['warriors','lakers','bulls','knicks'],'realInteractions':['avatar save','shooting score','memory mark','franchise save','offline four-turn match'],'rwdWidths':[375,768,1440],'recordedPageErrors':0,'authenticShootingHits':record['clips']['shooting']['hits'],'testNumbersSource':'../reports/regression/unit.log and ../reports/final/browser-report.json'}
report['limitations']=['主觀聽感未能在此環境審聽；語音已生成，訊號與長度已檢查。','三裝置為真實 Chrome 視窗／觸控模擬，並非實體裝置。','修改前後比較刻意使用真實靜態截圖；其餘功能為動態實際錄影。']
manifest['qa']=report;manifest['sourceCommit']='b50add95ead9111262ffee36b059f5a7f1d81dc5'
manifest['rawManifest']='video_source/recording-manifest.json';manifest['licenses']='VIDEO_LICENSES.md'
(OUT/'video_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(OUT/'video_quality_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False),flush=True)
