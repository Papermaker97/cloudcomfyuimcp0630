# Winter Show booth diagrams, true scale in inches. Drawn with Claude.
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse, FancyBboxPatch
P='#E98FAE'; B='#8A5A3C'; G='#555'; L='#BBB'
def R(a,x,y,w,h,fc='white',ec=G,lw=1.4,ls='-',**k): a.add_patch(Rectangle((x,y),w,h,fc=fc,ec=ec,lw=lw,ls=ls,**k))
def dim(a,x1,y1,x2,y2,t,off=(0,0),c='#1a6fd1',fs=8,rot=0):
    a.annotate('',(x1,y1),(x2,y2),arrowprops=dict(arrowstyle='<->',color=c,lw=0.9))
    a.text((x1+x2)/2+off[0],(y1+y2)/2+off[1],t,color=c,fontsize=fs,ha='center',va='center',rotation=rot,
           bbox=dict(fc='white',ec='none',pad=0.5))
def lab(a,x,y,t,fs=8,**k): a.text(x,y,t,fontsize=fs,ha='center',va='center',**k)

# ---------- FRONT ----------
MW,MH=14.3,24.2; C=60; mb,mt=C-MH/2,C+MH/2
f,a=plt.subplots(figsize=(8,10))
a.axhline(0,color='k',lw=2)
R(a,0,28.5,48,1.5,fc='#ddd'); R(a,1,0,1.5,28.5,fc='#eee'); R(a,45.5,0,1.5,28.5,fc='#eee')
lab(a,24,29.25,'TABLE 48 in',7)
R(a,24-5,30,10,mb-30,fc='#f3f3f3',ls='--'); lab(a,24,41.2,'riser + stand\n(set height so\nscreen center\n= 60 in)',7)
R(a,24-MW/2,mb,MW,MH,fc='#222'); R(a,24-MW/2+0.6,mb+0.9,MW-1.2,MH-1.8,fc='#ffd6e5',ec='none')
lab(a,24,C,'27 in monitor\nPORTRAIT\n(Acer XV272U)',8)
R(a,24-2,mt,4,1.2,fc='#333'); lab(a,24,mt+2.1,'webcam',7)
lW,lH,lb=18,6,mt+5
R(a,24-lW/2,lb,lW,lH,fc=B,ec=B); R(a,24-lW/2+0.6,lb+0.6,lW-1.2,lH-1.2,fc=P,ec='none')
lab(a,24,lb+lH/2,'PPOMO',16,color='white',weight='bold')
lab(a,24,lb+lH+1.6,'laser-cut acrylic logo, 2 layers (brown outline + pink letters), hung',7)
# ppomo on base (in front)
a.add_patch(Ellipse((24,31.0),8,2,fc='#f4e1c1',ec=G)); a.add_patch(Ellipse((24,34.0),4.3,4.2,fc='#cfe8ff',ec=G,alpha=.95))
lab(a,24,36.9,'Ppomo + base',7)
# left items
R(a,4,30,7,9.8,fc='#444'); R(a,4.4,30.4,6.2,9.0,fc='#e8f2ff',ec='none'); lab(a,7.5,35,'iPad\n(explainer)',7)
a.add_patch(Ellipse((15.5,31.6),9,3.2,fc='#f7f0ea',ec=G)); lab(a,15.5,34.4,'mini Ppomo\nbowl (~30)',7)
R(a,1.8,30,1.8,0.4,fc='#ffe08a'); lab(a,2.7,31.6,'stickers',6)
# right laptop
R(a,35,30,11,0.6,fc='#aaa'); R(a,35.5,30.6,10,7.5,fc='#ccc'); lab(a,40.5,34.5,'laptop',7)
# dims
dim(a,-3,0,-3,30,'30 in',(-1.5,0),rot=90)
dim(a,-7,0,-7,C,'60 in screen center\n= standing eye height',(-2.5,0),rot=90)
a.plot([-7,24-MW/2],[C,C],color='#1a6fd1',lw=.6,ls=':')
dim(a,24+MW/2+2,mb,24+MW/2+2,mt,f'{MH} in',(1.8,0),rot=90)
dim(a,24-MW/2,mb-1.2,24+MW/2,mb-1.2,f'{MW} in',(0,-1))
dim(a,24-lW/2,lb+lH+3.4,24+lW/2,lb+lH+3.4,f'{lW} in',(0,0.9))
dim(a,24+lW/2+1.5,lb,24+lW/2+1.5,lb+lH,f'{lH} in',(1.4,0),rot=90)
dim(a,52,0,52,lb+lH,f'{lb+lH:.0f} in (logo top)',(1.8,0),rot=90)
dim(a,0,-2.5,48,-2.5,'48 in',(0,-1.2))
a.set_xlim(-12,57); a.set_ylim(-6,lb+lH+7); a.set_aspect('equal'); a.axis('off')
a.set_title('PPOMO — Front view (inches, to scale)',fontsize=12,weight='bold')
plt.tight_layout(); plt.savefig('ppomo-front-view.png',dpi=200)

# ---------- PLAN ----------
f,a=plt.subplots(figsize=(8,10))
R(a,0,-36,48,60,fc='none',ec=L,ls='--'); lab(a,24,-37.5,'floor area 48 x 60 in',7,color='#888')
R(a,0,0,48,24,fc='#f2f2f2',lw=2)
a.text(1,25,'WALL / BACK',fontsize=7,color='#888')
R(a,19,13,10,10,fc='white',ls='--'); lab(a,24,16,'riser +\nstand',7)
R(a,24-MW/2,20.5,MW,2.2,fc='#222'); lab(a,24,25.0,'27 in monitor, portrait (14.3 in wide) + webcam on top',7)
R(a,22,22.7,4,1,fc='#555')
a.add_patch(Circle((24,6),4,fc='#f4e1c1',ec=G)); a.add_patch(Ellipse((24,6),4.3,2.6,fc='#cfe8ff',ec=G)); lab(a,24,0.9,'Ppomo + base (8 in)',7)
R(a,3,14,8,6,fc='#444'); lab(a,7,17,'iPad',7,color='white')
a.add_patch(Circle((13,7),4.5,fc='#f7f0ea',ec=G)); lab(a,13,7,'mini Ppomo\nbowl ~30',6.5)
R(a,1.5,2,6,4,fc='#ffe08a'); lab(a,4.5,4,'stickers',6.5)
lab(a,4,9.5,'take one\n+ @insta',6,style='italic')
R(a,34.5,11.5,11.5,8.5,fc='#ccc'); lab(a,40.25,15.75,'laptop\n(Chrome kiosk)',7)
R(a,36,24.3,10,1.4,fc='#ff9f43',ec=G); lab(a,41,26.8,'power strip (under/behind)',6.5)
cab=dict(color='#d1471a',lw=1.2,ls='--')
a.plot([24,24,40],[22.7,24.0,24.0],**cab); a.plot([40,40],[24,20],**cab)        # webcam USB -> laptop
a.plot([28,33,33,40.5],[21.5,21.5,22,22],**cab)                                    # monitor HDMI -> laptop
a.plot([29,37],[22.2,24.3],**cab); a.plot([44,44],[20,24.3],**cab)                # power
lab(a,40.25,9,'cables along back edge\n(HDMI, USB, power)',6,color='#d1471a')
a.text(48.8,26,'⚡ POWER: laptop + monitor\n(+ iPad, LED base)',fontsize=7.5,color='#c0392b',va='center')
a.text(48.8,20,'Wi-Fi: needed\n(web + QR download)',fontsize=7.5,color='#1a6fd1',va='center')
R(a,12,-30,24,22,fc='#e9f7ec',ec='#3c9d5d',ls='--'); lab(a,24,-19,'VISITOR STANDS HERE\n1 person at a time\nface the camera',8,color='#2d7a46',weight='bold')
dim(a,0,-3,48,-3,'48 in',(0,-1.2)); dim(a,-2,0,-2,24,'24 in',(-1.3,0),rot=90)
dim(a,-6,-36,-6,0,'36 in',(-1.3,0),rot=90)
dim(a,32,-6,32,20.5,'≈ 26 in screen → face',(1.6,-8),rot=90)
a.set_xlim(-9,62); a.set_ylim(-40,29); a.set_aspect('equal'); a.axis('off')
a.set_title('PPOMO — Plan view (inches, to scale)',fontsize=12,weight='bold')
plt.tight_layout(); plt.savefig('ppomo-plan-view.png',dpi=200)
