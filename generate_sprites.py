from PIL import Image, ImageDraw
import math,json
from pathlib import Path
S=3; N=64
counts={'Standing':1,'Run':10,'Slide':16,'Falling':16,'Dive':20,'Header':10,'Aerial':10,'Jump':10}
colors={'shirt':(240,30,210),'shorts':(20,210,240),'socks':(240,220,20),'boots':(40,230,50)}
palettes={'blue':[(35,100,220),(35,42,55),(235,240,250),(30,30,35)],'red':[(210,40,48),(35,42,55),(235,240,250),(30,30,35)],'keeper-blue':[(35,100,220),(30,55,45),(220,235,220),(30,30,35)],'keeper-red':[(210,40,48),(30,55,45),(220,235,220),(30,30,35)]}
def frame(direction,anim,i,n,keeper,hair="bald",face=None):
 im=Image.new('RGBA',(N*S,N*S)); d=ImageDraw.Draw(im); a=-math.pi/2-direction*math.pi/4; f=(math.cos(a),math.sin(a)); r=(-f[1],f[0]); t=i/max(1,n-1); wave=math.sin(2*math.pi*i/n) if anim=='Run' else 0; fall=math.sin(math.pi*min(1,t*1.15)) if anim in ('Slide','Falling','Dive') else 0; jump=math.sin(math.pi*t)*9 if anim in ('Header','Aerial','Jump') else 0; lean=fall*(18 if anim=='Dive' else 13); base=(32,49-jump); outline=(27,25,29,255)
 def p(x,y,z=0):return (base[0]+r[0]*x+f[0]*y,base[1]+r[1]*x*.72+f[1]*y*.72-z)
 def line(a,b,w,c):
  a=tuple(round(v*S) for v in a);b=tuple(round(v*S) for v in b);d.line([a,b],fill=outline,width=round((w+2)*S));d.line([a,b],fill=c,width=round(w*S));
 def oval(pt,rx,ry,c):
  x,y=pt;d.ellipse(tuple(round(v*S) for v in (x-rx,y-ry,x+rx,y+ry)),fill=c,outline=outline,width=S)
 skin=(239,174,103); shirt=colors['shirt']; shorts=colors['shorts']; socks=colors['socks']; boots=colors['boots']; hip=p(0,lean*.2,9*(1-fall)); chest=p(0,lean*.65,20*(1-fall)+3*fall); head=p(0,lean,29*(1-fall)+5*fall)
 for k in (-1,1):
  stride=k*wave*5; foot=p(k*4,-lean*.55+stride,0); knee=p(k*4,-lean*.15+stride*.5,5*(1-fall)); line(hip,knee,6,shorts);line(knee,foot,4,socks);oval(foot,3.2,2.2,boots)
 for k in (-1,1):
  shoulder=(chest[0]+r[0]*k*6,chest[1]+r[1]*k*3); reach=lean+8 if anim=='Dive' else 0; raised=8*math.sin(math.pi*t) if anim in ('Jump','Aerial','Header') else 0; hand=p(k*9,reach-k*wave*4,12*(1-fall)+raised);line(shoulder,hand,4,shirt);oval(hand,3,3,(240,240,240) if keeper else skin)
 line(hip,chest,11,shirt);oval(head,8.4,8.4,skin);
 if hair!='bald':
  x,y=head; c=(45,29,22); 
  if hair=='mohawk': line((x-f[0]*5,y-f[1]*3-6),(x+f[0]*5,y+f[1]*3-6),3,c)
  elif hair=='afro':
   for lateral,back in [(-5,1),(0,4),(5,1),(-6,-2),(6,-2)]:
    oval((x+r[0]*lateral-f[0]*back,y+r[1]*lateral*.65-f[1]*back*.75-4),4,4,c)
  elif hair=='short':oval((x-f[0]*2,y-5-f[1]*2),7,4,c)
  elif hair=='sidepart':
   oval((x-f[0]*2+r[0]*2,y-5-f[1]*2),7,4,c);line((x-r[0]*3,y-8),(x+f[0]*3,y-5),1,(95,65,43))
  elif hair=='curly':
   for k in range(7):
    ang=k*math.pi/3;oval((x+math.cos(ang)*5-f[0]*2,y-5+math.sin(ang)*2-f[1]*2),3,3,c)
  elif hair=='slick':oval((x-f[0]*3,y-5-f[1]*3),7,3,c)
  elif hair=='buzz':oval((x-f[0]*2,y-5-f[1]*2),6,2,(103,71,48))
 if face:
  im=Image.new('RGBA',(N*S,N*S));d=ImageDraw.Draw(im)
  if f[1]>-.4:
   x,y=head; fx=x+f[0]*4; fy=y+f[1]*3+1
   for k in (-1,1):
    if abs(f[0])>.8 and k*f[0]<0:continue
    oval((fx+r[0]*k*3,fy+r[1]*k*2),.8,1.3,(35,24,20))
   if face=='beard':line((fx-3,fy+4),(fx+3,fy+4),2,(65,40,25))
   elif face=='mustache':line((fx-2.5,fy+2),(fx+2.5,fy+2),1,(65,40,25))
   elif face=='goatee':oval((fx,fy+4),1.7,1.5,(65,40,25))
   elif face=='stubble':
    for k in (-2,0,2):oval((fx+k,fy+4),.6,.6,(90,65,45))
   elif face=='smile':line((fx-2,fy+3),(fx,fy+4),.6,(75,40,25));line((fx,fy+4),(fx+2,fy+3),.6,(75,40,25))
   elif face=='serious':line((fx-3,fy-2),(fx+3,fy-1),.6,(65,40,25))
 return im.resize((64,64),Image.Resampling.LANCZOS)
for anim,n in counts.items():
 for keeper in (False,True):
  atlas=Image.new('RGBA',(64*n,512));
  for direction in range(8):
   for i in range(n):atlas.paste(frame(direction,anim,i,n,keeper),(i*64,direction*64))
  # recolor exact material hues, including antialiased interior pixels
  import numpy as np
  arr=np.array(atlas); rgb=arr[:,:,:3].astype(float); masks=[]
  for c in colors.values(): masks.append(np.max(abs(rgb-np.array(c)),axis=2)<65)
  for team,palette in palettes.items():
   if team.startswith('keeper')!=keeper:continue
   out=arr.copy()
   for mask,c in zip(masks,palette):out[:,:,:3][mask]=c
   Image.fromarray(out).save('assets/'+team+'-'+anim+'.png')
  atlas.save('assets/'+('keeper' if keeper else 'player')+'-mask-'+anim+'.png')
# Only regenerate changed Afro and new keeper hair atlases; preserve existing player art.
for hair in ['mohawk','afro','short','buzz','sidepart','curly','slick']:
 for anim,n in counts.items():
  for keeper in (False,True):
   if not keeper and hair not in ('afro','sidepart','curly','slick'):continue
   atlas=Image.new('RGBA',(64*n,512))
   for direction in range(8):
    for i in range(n):atlas.paste(frame(direction,anim,i,n,keeper,hair),(i*64,direction*64))
   arr=np.array(atlas);rgb=arr[:,:,:3].astype(float);masks=[np.max(abs(rgb-np.array(c)),axis=2)<65 for c in colors.values()]
   for team in (['keeper-blue','keeper-red'] if keeper else ['blue','red']):
    out=arr.copy()
    for mask,c in zip(masks,palettes[team]):out[:,:,:3][mask]=c
    Image.fromarray(out).save('assets/'+team+'-'+anim+'-'+hair+'.png')

for anim,n in counts.items():
 for face in ['neutral','beard','mustache','goatee','stubble']:
  atlas=Image.new('RGBA',(64*n,512))
  for direction in range(8):
   for i in range(n):atlas.paste(frame(direction,anim,i,n,False,face=face),(i*64,direction*64))
  atlas.save('assets/face-'+anim+'-'+face+'.png')
