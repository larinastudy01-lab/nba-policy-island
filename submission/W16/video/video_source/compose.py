"""Compose genuine Playwright footage; titles/QR/music are original code assets."""
from pathlib import Path
import sys,json,subprocess,math,wave,hashlib
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'node_modules/python-video-tools'))
import cv2,numpy as np,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont,ImageFilter
OUT=Path(__file__).resolve().parents[1];SRC=OUT/'video_source';RENDER=SRC/'rendered';RENDER.mkdir(exist_ok=True)
W,H,FPS,DURATION=1920,1080,30,59.5
NAVY=(8,24,39);GOLD=(233,190,99);WHITE=(247,245,235);MUTED=(164,190,201)
URL='https://larinastudy01-lab.github.io/nba-policy-island/'
FF=imageio_ffmpeg.get_ffmpeg_exe()
record=json.loads((SRC/'recording-manifest.json').read_text(encoding='utf-8'))
voice=json.loads((SRC/'narration-measurements.json').read_text(encoding='utf-8'))
FONT='C:/Windows/Fonts/msjh.ttc';BOLD='C:/Windows/Fonts/msjhbd.ttc';LATIN='C:/Windows/Fonts/seguisb.ttf'
fonts={}
def font(n,bold=False):
 k=(n,bold)
 if k not in fonts:fonts[k]=ImageFont.truetype(BOLD if bold else FONT,n)
 return fonts[k]
def txt(draw,xy,s,n=32,fill=WHITE,bold=False):draw.text(xy,s,font=font(n,bold),fill=fill)
def fit(im,w,h):return im.resize((w,h),Image.Resampling.LANCZOS)
def rounded_image(dst,im,box,r=17):
 x,y,w,h=map(int,box);im=fit(im,w,h).convert('RGBA');mask=Image.new('L',(w,h));ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),r,fill=255);dst.paste(im,(x,y),mask)

class Clip:
 def __init__(self,name):
  self.cap=cv2.VideoCapture(str(OUT/record['clips'][name]['file']));assert self.cap.isOpened(),name
  self.fps=self.cap.get(cv2.CAP_PROP_FPS);self.total=int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT));self.index=-1;self.frame=None
 def get(self,t):
  index=max(0,min(self.total-1,int(t*self.fps)))
  if index<self.index or index-self.index>70:self.cap.set(cv2.CAP_PROP_POS_FRAMES,index);self.index=index-1
  while self.index<index:
   ok,frame=self.cap.read()
   if not ok:break
   self.frame=frame;self.index+=1
  assert self.frame is not None
  return Image.fromarray(cv2.cvtColor(self.frame,cv2.COLOR_BGR2RGB))
clips={name:Clip(name) for name in record['clips']}
def event(name,key):return record['clips'][name]['events'][key]
def footage(dst,name,seconds,title,small='NBA THROUGH THE AGES'):
 rounded_image(dst,clips[name].get(seconds),(160,76,1600,900),18)
 d=ImageDraw.Draw(dst);d.rounded_rectangle((159,75,1761,977),18,outline=(75,104,119),width=2)
 txt(d,(160,15),title,36,bold=True);txt(d,(1320,27),small,18,fill=GOLD)
def ball(d,cx,cy,r,t):
 d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=GOLD,width=4)
 d.arc((cx-r*.55,cy-r,cx+r*.55,cy+r),-90,90,fill=GOLD,width=3);d.arc((cx-r*.55,cy-r,cx+r*.55,cy+r),90,270,fill=GOLD,width=3)
 d.line((cx-r,cy,cx+r,cy),fill=GOLD,width=3);d.line((cx,cy-r,cx,cy+r),fill=GOLD,width=3)
def brand(dst,t,closing=False):
 d=ImageDraw.Draw(dst)
 if not closing:
  for i in range(4):d.line((1020+i*75,0,1650+i*75,1080),fill=(16+i*2,42+i*2,58+i*2),width=2)
  ball(d,1510+math.sin(t*.8)*25,400+math.sin(t*1.2)*24,92,t)
  txt(d,(170,120),'W16 期末專題  /  生活中的網頁程式設計',27,fill=MUTED)
  d.line((170,235,170+int(540*min(1,t/1.5)),235),fill=GOLD,width=4)
  txt(d,(160,290),'夢回 NBA',112,bold=True);txt(d,(172,452),'NBA THROUGH THE AGES',34,fill=GOLD)
  txt(d,(172,530),'穿越籃球歷史，打造屬於你的傳奇',34)
  txt(d,(172,684),'陳彥妤  /  S11127044',29,fill=MUTED)

qrmat=cv2.QRCodeEncoder_create().encode(URL)
qrmat=cv2.copyMakeBorder(qrmat,4,4,4,4,cv2.BORDER_CONSTANT,value=255)
QR=Image.fromarray(qrmat).convert('RGB').resize((225,225),Image.Resampling.NEAREST)
QR.save(SRC/'website_qr.png')
assert cv2.QRCodeDetector().detectAndDecode(np.array(QR))[0]==URL
VOICE_STARTS=[.25,6.85,14.10,23.20,35.20,44.20,55.25]
cues=[]
for start,row in zip(VOICE_STARTS,voice.get('segments',[])):
 cues.append({'start':start,'end':min(DURATION-.25,start+row['seconds']),'text':row['text']})
def wrap(text,pixels=1640,size=34):
 d=ImageDraw.Draw(Image.new('RGB',(1,1)));lines=['']
 for c in text:
  if d.textlength(lines[-1]+c,font=font(size))>pixels:lines.append(c)
  else:lines[-1]+=c
 assert len(lines)<=2,(text,lines)
 return lines
def stamp(s):
 ms=round(s*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
(OUT/'subtitles_zh-TW.srt').write_text('\n\n'.join(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n"+'\n'.join(wrap(c['text'])) for i,c in enumerate(cues,1))+'\n',encoding='utf-8')
def captions(dst,t):
 cue=next((c for c in cues if c['start']<=t<c['end']),None)
 if not cue:return
 lines=wrap(cue['text']);d=ImageDraw.Draw(dst);top=990 if len(lines)==1 else 985
 d.rounded_rectangle((100,top-5,1820,1074),14,fill=(6,16,27))
 for i,line in enumerate(lines):
  size=34;length=d.textlength(line,font=font(size));txt(d,((W-length)/2,top+i*39),line,size)

before_after={i:[Image.open(OUT.parent/'screenshots/improvements'/f'issue0{i}_{kind}.png').convert('RGB') for kind in ['before','after']] for i in [1,2]}
def device(dst,name,box,label,t):
 x,y,w,h=box;d=ImageDraw.Draw(dst);d.rounded_rectangle((x-15,y-15,x+w+15,y+h+15),24,fill=(31,49,61),outline=(167,181,189),width=2)
 rounded_image(dst,clips[name].get(event(name,'menu')+t),(x,y,w,h),10)
 txt(d,(x,y+h+34),label,27,fill=GOLD,bold=True)

def scene_frame(t):
 dst=Image.new('RGB',(W,H),NAVY)
 if t<4:brand(dst,t)
 elif t<12:footage(dst,'overview',event('overview','overview')+t-4,'30 支球隊・15 座球場・20 處街景','DAY / NIGHT')
 elif t<23:
  n=min(3,int((t-12)/2.75));name=['warriors','lakers','bulls','knicks'][n];label=['金州勇士｜海灣與金門大橋','洛杉磯湖人｜城市文化與記憶','芝加哥公牛｜湖岸城市','紐約尼克｜東岸城市風景'][n]
  offset=t-(12+n*2.75);start=event(name,'panel') if n==0 else event(name,'city')
  if n==0 and offset>=2.05:start=event(name,'home')-.2-2.05
  footage(dst,name,start+offset,label,'EXPLORE / 04 REGIONS')
 elif t<27:footage(dst,'avatar',event('avatar','edit')+t-23,'我的球迷｜自訂造型並實際儲存','CUSTOMIZE / SAVE')
 elif t<31:footage(dst,'shooting',max(0,event('shooting','scored')-.9)+t-27,'30 秒投籃｜真實操作與分數變化','PLAY / REAL SCORE')
 elif t<35:footage(dst,'memory',event('memory','read')+t-31,'球迷記憶簿｜閱讀、標記、保存','READ / REMEMBER')
 elif t<38:footage(dst,'franchise',event('franchise','edit')+t-35,'虛構第 31 隊｜隊名、隊徽與配色','MY FRANCHISE')
 elif t<41:footage(dst,'franchise',event('franchise','island')+t-38,'我的專屬島嶼｜自己的籃球基地','MY ISLAND')
 elif t<44:footage(dst,'franchise',event('franchise','action')+t-41,'快速對戰｜離線遊戲模擬','OFFLINE SIMULATION')
 elif t<51:
  d=ImageDraw.Draw(dst);txt(d,(130,45),'同一個網站，三種操作尺寸',44,bold=True);txt(d,(133,105),'真實瀏覽器錄影 · Chrome 尺寸／觸控模擬',25,fill=MUTED)
  device(dst,'rwd_375',(100,200,282,611),'手機 375px',t-44)
  device(dst,'rwd_768',(500,195,430,573),'平板 768px',t-44)
  device(dst,'rwd_1440',(1040,260,800,500),'電腦 1440px',t-44)
 elif t<55:
  issue=1 if t<53 else 2;d=ImageDraw.Draw(dst)
  txt(d,(160,25),'錯誤欄位定位' if issue==1 else '歷史閱讀，主選單一步直達',42,bold=True)
  txt(d,(420,115),'修改前',30,fill=MUTED);txt(d,(1150,115),'修改後',30,fill=GOLD)
  rounded_image(dst,before_after[issue][0],(420,165,315,682),15);rounded_image(dst,before_after[issue][1],(1145,165,315,682),15)
  txt(d,(750,440),'→',76,fill=GOLD)
  txt(d,(300,885),'312 項程式測試・39 項瀏覽器驗收通過',37,bold=True)
  txt(d,(430,942),'HTML / CSS / JavaScript / Three.js + AI 共創紀錄',25,fill=MUTED)
 else:
  rounded_image(dst,clips['warriors'].get(event('warriors','city')+3.5+t-55),(0,0,W,H),0)
  shade=Image.new('RGBA',(W,H));a=np.zeros((H,W,4),dtype=np.uint8);a[:,:,:3]=NAVY;a[:,:,3]=(220*(1-np.arange(W)/W)**1.2).astype(np.uint8)[None,:];shade=Image.fromarray(a,'RGBA');dst=Image.alpha_composite(dst.convert('RGBA'),shade).convert('RGB');d=ImageDraw.Draw(dst)
  txt(d,(135,215),'夢回 NBA',100,bold=True);txt(d,(140,355),'讓每一球，都有故事。',42,fill=GOLD)
  txt(d,(143,450),'陳彥妤  /  S11127044',30);txt(d,(143,515),'NBA Through the Ages',30,fill=MUTED)
  txt(d,(143,815),'立即開始你的籃球旅程',32,bold=True);txt(d,(143,870),URL,25)
  dst.paste(QR,(1630,730));txt(ImageDraw.Draw(dst),(1630,963),'掃描開始探索',25,fill=WHITE)
 return dst

def frame(t):
 # Brief dissolves join real recordings; they never fabricate an interaction.
 boundaries=[4,12,14.75,17.5,20.25,23,27,31,35,38,41,44,51,53,55]
 boundary=next((b for b in boundaries if b-.12<=t<b+.12),None)
 if boundary is None:dst=scene_frame(t)
 else:dst=Image.blend(scene_frame(boundary-.121),scene_frame(boundary+.121),(t-boundary+.12)/.24)
 captions(dst,t)
 if t<.3:dst=Image.blend(Image.new('RGB',(W,H),NAVY),dst,t/.3)
 if t>DURATION-.4:dst=Image.blend(dst,Image.new('RGB',(W,H),NAVY),(t-DURATION+.4)/.4)
 return dst

def music_and_voice():
 sr=48000;n=int(DURATION*sr);time=np.arange(n)/sr;rng=np.random.default_rng(161227)
 track=np.zeros(n,dtype=np.float64)
 for f in [146.832,174.614,220.0,261.626]:track+=.013*np.sin(2*np.pi*f*time)*(1+.12*np.sin(2*np.pi*.13*time))
 beat=(time%(60/96));track+=.13*np.exp(-beat*28)*np.sin(2*np.pi*(52*beat+25*(1-np.exp(-beat*30))/30))
 hat=(time%(60/192));track+=rng.normal(0,.01,n)*np.exp(-hat*65)
 fade=np.minimum(1,time/1.5)*np.minimum(1,(DURATION-time)/1.5);track*=fade
 music=np.column_stack((track,track*.96));narr=np.zeros((n,2),dtype=np.float64)
 if voice.get('generated'):
  for start,row in zip(VOICE_STARTS,voice['segments']):
   r=subprocess.run([FF,'-v','error','-i',str(OUT/row['file']),'-f','f32le','-ac','2','-ar',str(sr),'pipe:1'],capture_output=True,check=True);samples=np.frombuffer(r.stdout,dtype='<f4').reshape(-1,2)
   pos=round(start*sr);end=min(n,pos+len(samples));narr[pos:end]+=samples[:end-pos]
  peak=np.max(np.abs(narr));narr*=.82/max(peak,.001)
 def save(name,samples):
  p=SRC/'audio'/name;p.parent.mkdir(exist_ok=True)
  with wave.open(str(p),'wb') as wav:wav.setnchannels(2);wav.setsampwidth(2);wav.setframerate(sr);wav.writeframes((np.clip(samples,-.98,.98)*32767).astype('<i2').tobytes())
  return p
 return save('voice_music.wav',narr+music*.26),save('music_only.wav',music*.65)

def main():
 picture=RENDER/'picture.mp4';err=open(RENDER/'encode.log','wb')
 cmd=[FF,'-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','fast','-crf','20','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(picture)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=err)
 for i in range(round(DURATION*FPS)):
  im=frame(i/FPS);proc.stdin.write(im.tobytes())
  if i%150==0:print(f'render {i/FPS:.1f}/{DURATION}',flush=True)
 proc.stdin.close();assert proc.wait()==0;err.close()
 mixed,pure=music_and_voice()
 outputs=[('W16_夢回NBA_期末作品導覽_60秒.mp4',mixed),('W16_夢回NBA_純字幕版.mp4',pure)]
 for name,audio in outputs:subprocess.run([FF,'-y','-v','error','-i',str(picture),'-i',str(audio),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(DURATION),'-movflags','+faststart',str(OUT/name)],check=True)
 cover=Image.open(SRC/'city_still.png').convert('RGB').resize((W,H));overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay);d.rectangle((0,0,1300,H),fill=(8,24,39,205));cover=Image.alpha_composite(cover.convert('RGBA'),overlay).convert('RGB');d=ImageDraw.Draw(cover)
 txt(d,(130,100),'W16 期末專題｜生活中的網頁程式設計',30,fill=GOLD);txt(d,(120,270),'夢回 NBA',120,bold=True);txt(d,(133,430),'NBA THROUGH THE AGES',35,fill=GOLD);txt(d,(133,515),'穿越籃球歷史，打造屬於你的傳奇',38);txt(d,(133,650),'陳彥妤  /  S11127044',34);txt(d,(133,860),'30 支球隊 · 15 座公共球場 · 20 個街景',30);cover.paste(QR,(1590,720));cover.save(OUT/'W16_夢回NBA_影片封面.png')
 assert cv2.QRCodeDetector().detectAndDecode(np.array(cover))[0]==URL
 meta={'durationTarget':DURATION,'fpsTarget':FPS,'resolution':[W,H],'voiceGenerated':voice.get('generated',False),'voice':voice.get('voice'),'narrationActualSeconds':sum(r['seconds'] for r in voice.get('segments',[])),'voiceStarts':VOICE_STARTS,'cues':cues,'qrTarget':URL,'files':[],'note':'All website interactions use actual browser video. Explicit before/after comparison uses real screenshots. Original graphic titles and synthesized music are separate presentation assets.'}
 for name,_ in outputs:
  p=OUT/name;cap=cv2.VideoCapture(str(p));fps=cap.get(cv2.CAP_PROP_FPS);count=cap.get(cv2.CAP_PROP_FRAME_COUNT);resolution=[int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))];assert resolution==[W,H] and 55<=count/fps<=60 and abs(fps-30)<.01
  meta['files'].append({'file':name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'fps':fps,'frames':count,'duration':count/fps,'resolution':resolution});cap.release()
 (OUT/'video_manifest.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(meta['files'],ensure_ascii=False),flush=True)
if __name__=='__main__':main()
