import json,os,sys,subprocess as sp,math,re,unicodedata
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import correlate
cv2.setNumThreads(1)
items=[[25,4,253.92,274.1,"taux_livraison_stock"],[26,4,308.78,336.72,"etude_concurrence"],[27,4,339.62,360.44,"pas_de_taux_universel"],[28,4,360.44,428.8,"budget_apprentissage"],[29,4,428.8,503.1,"execution_rapide"],[30,5,134.8,162.8,"coulisses_resultats"],[31,5,291,316.3,"verifier_promesses"],[32,5,372.5,390.16,"eviter_epuisement"],[33,6,269.12,336.06,"relations_fournisseurs"],[35,6,461.7,494.26,"associes_distance"],[36,7,300.78,347.18,"entourage_focus"],[37,8,295.72,332.28,"repartition_roles"],[38,10,481.06,514.82,"systeme_autonome"],[39,11,77,138.88,"organiser_equipe_remote"],[40,11,146.26,196.88,"retours_livraison"],[41,11,271.68,290.3,"diagnostic_retours"],[34,12,45.46,71.64,"concurrence_prix"],[42,13,21.44,57.96,"confiance_brand"],[43,13,105.56,150.8,"identite_visuelle"],[44,13,369.68,418.28,"funnel_awareness"],[45,13,447.94,475.16,"analyse_creatives"],[46,14,3.2,54.38,"creative_strategist"],[47,14,103.08,172.24,"experience_client"],[48,14,172.3,225.16,"ux_mobile"],[49,14,226.02,255.14,"page_produit"],[50,14,294.12,341,"objections_clients"],[51,14,349.86,370.9,"confirmation_objection"],[52,14,424.4,484.94,"temoignage_authentique"],[53,14,484.94,527.8,"fidelisation_apres_vente"],[54,15,111.22,129.26,"qualite_scaling"],[55,15,263.24,323.68,"prototype_avant_lancement"],[56,15,327.66,400.26,"minimum_commande"],[57,16,151.97,203.09,"packs_produits"],[58,16,298.31,359.63,"aov_retours"],[59,16,382.03,406.91,"cpa_marge"],[60,16,415.67,467.01,"stock_securite"]]
n=int(os.environ['CHUNK'])
src=Path('window')/f'{n:02d}.mp4'
data=json.load(open('transcript/transcript.json'))
out=Path('out');out.mkdir(exist_ok=True)
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
font=ImageFont.truetype(fontpath,78)
face=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
profile=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_profileface.xml')
normal={'الكرياتيف':'creative','كرياتيف':'creative','البرودوي':'produit','البردوي':'produit','البرودوية':'produit','البردوية':'produit','البروديو':'produit','البرديو':'produit','البراند':'brand','براند':'brand','الستوك':'stock','ستوك':'stock','الأدز':'ads','الادز':'ads','الفانل':'funnel','الفونال':'funnel','الفونيل':'funnel','الروتور':'retour','روتور':'retour','الليفريزون':'livraison','لفريزون':'livraison','السكيل':'skill','النيش':'niche','نيش':'niche','التست':'test','تست':'test','الكنفرماتيون':'confirmation','الكونفيرمسيون':'confirmation','الكوماند':'commande','الكوماندا':'commandes','الكميونيوتي':'community','الأوردرز':'orders','الأبسل':'upsell','الأبسيل':'upsell','الكورسل':'cross-sell','الكروسيل':'cross-sell'}
def norm(t):
 t=unicodedata.normalize('NFC',t.strip());t=re.sub(r'[\u200e\u200f\u202a-\u202e\u2066-\u2069\[\]{}<>\\]','',t)
 m=re.fullmatch(r'([^،.?!؟:;]+)([،.?!؟:;]*)',t)
 return normal.get(m.group(1),m.group(1))+m.group(2) if m else t
def ltr(t):return bool(re.search(r'[A-Za-zÀ-ÿ0-9]',t)) and not re.search(r'[\u0600-\u06ff]',t)
def order(g):
 runs=[]
 for i,w in enumerate(g):
  b=ltr(w['text'])
  if b and runs and runs[-1][0]:runs[-1][1].append(i)
  else:runs.append([b,[i]])
 return [i for _,r in reversed(runs) for i in r]
def ts(t):
 t=round(max(0,t)*100);return f'{t//360000}:{t//6000%60:02d}:{t//100%60:02d}.{t%100:02d}'
def aud(p,a,d):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-ss',str(a),'-i',str(p),'-t',str(d),'-vn','-ac','1','-ar','8000','-f','s16le','-']),dtype=np.int16).astype(float)
for i,ch,a,b,slug in items:
 if ch!=n:continue
 d=b-a;words=[]
 for s in data:
  for w in s.get('words',[]):
   if w['end']<=a or w['start']>=b:continue
   t=norm(w['word'])
   if not t or t in ['♪','موسيقى','اشتركوا']:continue
   x=max(a,w['start'])-a;y=min(b,w['end'])-a
   if y-x>.01:words.append(dict(text=t,start=x,end=y,prob=w.get('probability',0)))
 groups=[];g=[]
 for w in words:
  if g and (len(g)>=4 or w['start']-g[-1]['end']>.5 or w['end']-g[0]['start']>2.2 or sum(font.getlength(z['text'])+20 for z in g+[w])>900 or g[-1]['text'].endswith(('؟','!','.'))):groups.append(g);g=[]
  g.append(w)
 if g:groups.append(g)
 ass=out/f'{i}.ass'
 head='[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Caption,DejaVu Sans,78,&H00FFFFFF,&H0000FFFF,&H00101010,&H00000000,-1,0,0,0,100,100,0,0,1,5,1,5,30,30,30,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
 events=[];bounds=[]
 for gi,g in enumerate(groups):
  x=g[0]['start'];y=min(d,g[-1]['end']+.10,groups[gi+1][0]['start'] if gi+1<len(groups) else d)
  if y<=x:continue
  sizes=[font.getlength(w['text']) for w in g];fs=78;width=sum(sizes)+18*(len(g)-1)
  if width>900:
   fs=max(40,int(78*900/width));f=ImageFont.truetype(fontpath,fs);sizes=[f.getlength(w['text']) for w in g];width=sum(sizes)+18*(len(g)-1)
  cursor=(1080-width)/2;positions={}
  for k in order(g):positions[k]=cursor+sizes[k]/2;cursor+=sizes[k]+18
  for k,w in enumerate(g):
   wa=max(x,w['start']);wb=min(y,w['end'])
   for p,q,col in [(x,wa,'FFFFFF'),(wa,wb,'00FFFF'),(wb,y,'FFFFFF')]:
    if q-p>.011:
     tag=r'{\an5\pos('+str(round(positions[k]))+',1450)'+r'\fs'+str(fs)+r'\1c&H'+col+r'&}'
     events.append(f"Dialogue: 0,{ts(p)},{ts(q)},Caption,,0,0,0,,{tag}{w['text']}")
  bounds.append(width)
 ass.write_text(head+'\n'.join(events),encoding='utf-8')
 cap=cv2.VideoCapture(str(src));fps=cap.get(cv2.CAP_PROP_FPS) or 30;w=int(cap.get(3));h=int(cap.get(4));cw=int(h*9/16)//2*2;cap.set(cv2.CAP_PROP_POS_MSEC,a*1000)
 step=max(1,round(fps*.5));j=0;prev=None;shots=[];cur=[]
 while j/fps<d:
  ok=cap.grab()
  if not ok:break
  if j%step==0:
   ok,frame=cap.retrieve()
   if not ok:break
   t=j/fps;sm=cv2.resize(frame,(48,27)).astype(float)
   if prev is not None and np.mean(np.abs(sm-prev))>28 and cur:shots.append(cur);cur=[]
   prev=sm
   gray=cv2.equalizeHist(cv2.cvtColor(cv2.resize(frame,(320,180)),cv2.COLOR_BGR2GRAY))
   faces=list(face.detectMultiScale(gray,1.12,3,minSize=(15,15)))
   if not faces:faces=list(profile.detectMultiScale(gray,1.12,3,minSize=(15,15)))
   if not faces:faces=[(320-x-p,y,p,q) for x,y,p,q in profile.detectMultiScale(cv2.flip(gray,1),1.12,3,minSize=(15,15))]
   faces=[((x+p/2)*w/320,p*w/320,q*h/180) for x,y,p,q in faces if y<110]
   faces.sort(key=lambda f:f[1]*f[2],reverse=True);cur.append((t,faces))
  j+=1
 if cur:shots.append(cur)
 cap.release();plan=[]
 for k,s in enumerate(shots):
  x=0 if k==0 else s[0][0];y=shots[k+1][0][0] if k+1<len(shots) else d
  good=[f[0] for t,f in s if f];wide=not good or sum(len(f)>=2 and abs(f[0][0]-f[1][0])>cw*.8 for t,f in s)>max(1,len(s)*.25)
  center=float(np.median([f[0] for f in good])) if good else w/2
  if good and np.median([f[1] for f in good])<h*.10:wide=True
  crop=int(max(0,min(w-cw,center-cw/2)))//2*2;plan.append((x,y,crop,bool(wide),len(good),len(s)))
 if not plan:plan=[(0,d,(w-cw)//4*2,True,0,0)]
 expr=str(plan[-1][2])
 for x,y,crop,wide,*_ in reversed(plan[:-1]):expr=f'if(lt(t,{y:.3f}),{crop},{expr})'
 wide='+'.join(f'between(t,{x:.3f},{y:.3f})' for x,y,crop,iswide,*_ in plan if iswide) or '0'
 filt=f"[0:v]fps=25,split=2[base][wide];[base]crop={cw}:{h}:x='{expr}':y=0,scale=360:640:flags=bicubic,boxblur=8:enable='{wide}'[bg];[wide]scale=360:-2:flags=bicubic[fg];[bg][fg]overlay=0:155:enable='{wide}',scale=1080:1920:flags=bicubic,ass='{ass}'[v]"
 path=out/f'{i:02d}_{slug}.mp4'
 sp.run(['ffmpeg','-v','error','-y','-threads','1','-ss',str(a),'-i',str(src),'-t',str(d),'-filter_complex_threads','1','-filter_complex',filt,'-map','[v]','-map','0:a:0','-c:v','libx264','-preset','ultrafast','-crf','27','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(path)],check=True)
 p=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]));v=next(s for s in p['streams'] if s['codec_type']=='video')
 dec=sp.run(['ffmpeg','-v','error','-threads','2','-i',str(path),'-f','null','-'],stdout=sp.DEVNULL,stderr=sp.PIPE)
 aa=aud(src,a,d);bb=aud(path,0,d);m=min(len(aa),len(bb));q=min(m,80000);c=correlate(aa[:q],bb[:q],mode='full',method='fft');lag=int(np.argmax(c[q-1-1200:q-1+1201])-1200);u=aa[max(lag,0):m+min(lag,0)];z=bb[max(-lag,0):m-max(lag,0)];corr=float(np.corrcoef(u,z)[0,1])
 times=sorted(set(min(d-.1,max(.1,t)) for t in [d*.06,d*.25,d*.5,d*.75,d*.94]+[(x+y)/2 for x,y,*_ in plan]))
 if len(times)>12:times=[times[int(k*(len(times)-1)/11)] for k in range(12)]
 cap=cv2.VideoCapture(str(path));th=Image.new('RGB',(180*min(6,len(times)),342*math.ceil(len(times)/6)),(20,20,20));dr=ImageDraw.Draw(th)
 for k,t in enumerate(times):
  cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,f=cap.read()
  if ok:th.paste(Image.fromarray(cv2.cvtColor(cv2.resize(f,(180,320)),cv2.COLOR_BGR2RGB)),(k%6*180,k//6*342+22));dr.text((k%6*180+3,k//6*342+3),f'{t:.1f}s',fill='white')
 cap.release();th.save(out/f'{i:02d}_frames.jpg',quality=85)
 r=dict(id=i,chunk=f'{ch:02d}',start=a,end=b,base=max(0,ch*480-30),slug=slug,filename=path.name,duration=float(p['format']['duration']),width=v['width'],height=v['height'],source_resolution=f'{w}x{h}',decode_ok=dec.returncode==0 and not dec.stderr,correlation=corr,audio_lag_ms=lag/8,word_count=len(words),low_conf=sum(w['prob']<.55 for w in words),groups=len(groups),caption_bounds=max(bounds),wide_seconds=sum(y-x for x,y,crop,iswide,*_ in plan if iswide),shots=plan,bytes=path.stat().st_size,word_text=' '.join(w['text'] for w in words))
 (out/f'{i:02d}.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
 print('RENDERED',i,r['duration'],corr,flush=True)
