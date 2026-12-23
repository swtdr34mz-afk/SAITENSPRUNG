"""The panel as it will look, put together from the renders.   python3 preview.py RENDERDIR OUT still NAME KEY i:pos,...   |   film EVENTS.json AUDIO.wav"""
import sys, os, json, math, subprocess; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from grade import *
from PIL import Image, ImageDraw, ImageFont
D,OUT,MODE=sys.argv[1:4]; K=2 if MODE=='still' else 1; W,H=1500,960; WX,WY,WW,WH=50,44,1400,576; PX=lambda i:round(82+1336/13*(i+.5)); YK=818; AMB=(255,190,92); NM=['bass','cello','viola','violin']; J=json.load(open(D+'/scene.json'))
def rs(a,w,h): return cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA if a.shape[1]>w else cv2.INTER_CUBIC) if a.shape[1]!=w else a
def rgba(p): c=OpenEXR.File(p).channels(); k=next(iter(c)); return np.ascontiguousarray(c[k].pixels if len(c)==1 else np.stack([c[x].pixels for x in 'RGBA'],2)).astype(np.float32)
night=rs(exr(D+'/night.exr'),WW*K,WH*K); glow=[np.maximum(rs(exr(f'{D}/glow{i}.exr'),WW*K,WH*K),0)*np.float32([1,.84,.55]) for i in range(4)]; bow=[rs(rgba(f'{D}/bow{i}.exr'),WW*K,WH*K) for i in range(4)]; rest=[rs(rgba(f'{D}/rest{i}.exr'),WW*K,WH*K) for i in range(4)]
yy=np.arange(WH*K)[:,None]/K; xx=np.arange(WW*K)[None]/K; sh=((1-.55*np.exp(-yy/12))*(1-.45*np.exp(-xx/9))*(1-.40*np.exp(-(WW-xx)/9))*(1-.45*np.exp(-(WH-yy)/16)))[...,None].astype(np.float32)
mk=Image.new('L',(WW*K*2,WH*K*2),0); ImageDraw.Draw(mk).rounded_rectangle((4*K,4*K,(WW-2)*K*2,(WH-2)*K*2),11*K*2,fill=255); mk=np.asarray(mk.resize((WW*K,WH*K),Image.LANCZOS))[...,None]/255.
def swing(a,i,amp):      # the strings between bridge and board, blurred by their own movement
    m=J[NM[i]]; x0,y0=m['board']; x1,y1=m['bridge']; w=m['w']; ya,yb=int((y0+3)*K),int((y1-2)*K); xa,xb=int((min(x0,x1)-w*.85)*K),int((max(x0,x1)+w*.85)*K); r=a[ya:yb,xa:xb].copy(); h,ww=r.shape[:2]; t=np.linspace(0,1,h); e=np.sin(np.pi*t)*amp*K; o=np.zeros_like(r); gx,gy=np.meshgrid(np.arange(ww,dtype='f4'),np.arange(h,dtype='f4'))
    for q,v in((-1,.30),(-.55,.2),(.55,.2),(1,.30)): o+=cv2.remap(r,(gx+(q*e)[:,None]).astype('f4'),gy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*v
    c=np.clip((ww/2-abs(np.arange(ww)-ww/2+.5))/(5*K),0,1)[None,:,None]; a[ya:yb,xa:xb]=r+(o-r)*c
def over(a,s,dx=0,dy=0,al=1.):
    if dx or dy: s=cv2.warpAffine(s,np.float32([[1,0,dx*K],[0,1,dy*K]]),(s.shape[1],s.shape[0]),flags=cv2.INTER_LINEAR)
    q=s[...,3:4]*al; return s[...,:3]*al+a*(1-q)
def shadow(a,s,dx,dy,al):
    m=cv2.GaussianBlur(s[...,3],(0,0),5*K); m=cv2.warpAffine(m,np.float32([[1,0,(dx+5)*K],[0,1,(dy+16)*K]]),(m.shape[1],m.shape[0])); return a*(1-.55*al*m)[...,None]
def sprite(f,u):
    im=Image.open(f).convert('RGBA').resize((u*K,u*K),Image.LANCZOS); a=np.asarray(im).astype(float).copy(); n=a.shape[0]; q=np.arange(n)-n/2+.5; r=np.hypot(q[None],q[:,None])/(n/2); al=a[...,3]; a[...,3]=np.where(al>=235,al,np.clip((al-5)*1.02,0,255)*np.clip((.99-r)/.22,0,1)); return Image.fromarray(a.astype('uint8'))
KV={4:40,5:48,6:52,7:60,8:28,9:95,10:57,11:40,12:66}; F=lambda z:ImageFont.truetype(HERE+'/fonts/Barlow-SemiBold.ttf',int(z*K)); panel=Image.open(D+'/panel.png').convert('RGB').resize((W*K,H*K),Image.LANCZOS)
def front(on,name):
    im=panel.copy()
    for i,v in KV.items(): s=sprite(f'{D}/knob{v:02d}.png',140); im.paste(s,((PX(i)+7-70)*K,(YK+7-70)*K),s)
    for i in range(4): s=sprite(f'{D}/key{i}{int(i==on)}.png',150); im.paste(s,((PX(i)+7-75)*K,(YK+7-75)*K),s)
    d=ImageDraw.Draw(im); t=Image.open(HERE+'/../../res/swtdr34mz-tag.png').convert('RGBA'); w=158*K; h=round(t.height*w/t.width); t=t.resize((w,h),Image.LANCZOS); im.paste(t,(77*K,round(661*K-h/2)),t)
    for x in(260,295): d.ellipse(((x-10.5)*K,650.5*K,(x+10.5)*K,671.5*K),outline=AMB,width=max(1,round(1.3*K)))
    d.text((260*K,661*K),'?',fill=AMB,font=F(16),anchor='mm'); d.rounded_rectangle((289*K,656.5*K,298*K,665.5*K),2*K,fill=AMB); d.arc((295.5*K,657.5*K,302*K,663.5*K),-90,90,fill=AMB,width=max(1,round(1.4*K))); d.text((1257*K,661*K),name,fill=(255,214,140),font=F(20),anchor='mm')
    for x,s in((1156,-1),(1424,1)): d.polygon([((x+5*s)*K,661*K),((x-4*s)*K,655*K),((x-4*s)*K,667*K)],fill=AMB)
    d.rounded_rectangle((1360*K,650*K,1404*K,672*K),4*K,outline=AMB,width=max(1,round(1.2*K))); d.text((1382*K,661*K),'SAVE',fill=AMB,font=F(12.5),anchor='mm'); return np.asarray(im)[...,::-1].copy()
def frame(sheet,st,lit=1.):
    """st[i] = (how loud 0..1, where the bow is -1..1, how far it has come from its hook 0..1)"""
    a=night.copy()
    for i,(l,p,b) in enumerate(st):
        if l>.02: swing(a,i,l*(3.2,2.5,1.9,1.6)[i])
    for i,(l,p,b) in enumerate(st):
        if l>.003: a+=glow[i]*l
    for i,(l,p,b) in enumerate(st):
        if b<1: a=over(a,rest[i],0,-26*b,1-b)
    for i,(l,p,b) in enumerate(st):
        if b>0: dx=p*(190,190,190,190)[i]; lf=(1-b)*18; a=shadow(a,bow[i],dx,-lf,b); a=over(a,bow[i],dx,-lf,b)
    im=film(bloom(a,K/2.)*sh); f=sheet.copy(); q=f[WY*K:(WY+WH)*K,WX*K:(WX+WW)*K]; q[:]=((im[...,::-1]*255)*mk+q*(1-mk)+.5).astype(np.uint8); return f
if __name__=='__main__':
    if MODE=='still':
        st=[(0,0,0)]*4
        for z in (sys.argv[6].split(',') if len(sys.argv)>6 and sys.argv[6] else []): i,p,l=z.split(':'); st[int(i)]=(float(l),float(p),1.)
        on,name=sys.argv[5].split(':'); cv2.imwrite(f'{OUT}/{sys.argv[4]}.png',frame(front(int(on),name),st))
    else:
        ev=json.load(open(sys.argv[4])); fps=30; T=ev['len']; sheet=front(0,ev['name']); l=[0.]*4; p=[.8,-.8,.8,-.8]; dr=[-1,1,-1,1]; b=[0.]*4; sp=[0.]*4; pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',sys.argv[5],'-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
        for n in range(int(T*fps)):
            t=n/fps
            for i in range(4):
                N=[q for q in ev['notes'][i] if q[0]<=t<q[1]]; soon=any(0<q[0]-t<.45 for q in ev['notes'][i]) or bool(N) or any(0<t-q[1]<.5 for q in ev['notes'][i]); b[i]=min(1,b[i]+.09) if soon else max(0,b[i]-.045)
                if N:
                    a0,a1,v=N[-1]
                    if abs(t-a0)<.5/fps: dr[i]=-1 if p[i]>0 else 1; sp[i]=min(1.5,abs(dr[i]*.85-p[i])/(a1-a0))
                    to=v*(.80+.20*math.sin(t*5.3+i*1.3)*min(1,(t-a0)*2))
                else: to=0
                l[i]+=(to-l[i])*(.20 if to>l[i] else .13); v_=sp[i] if N else 0; p[i]=float(np.clip(p[i]+dr[i]*v_/fps,-.9,.9))
            pr.stdin.write(frame(sheet,[(l[i],p[i],b[i]*b[i]*(3-2*b[i])) for i in range(4)]).tobytes())
        pr.stdin.close(); pr.wait()
