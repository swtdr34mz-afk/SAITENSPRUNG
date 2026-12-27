"""The plugin's tones: python3 pack.py -> res/tones/*.ogg + res/tones/bank.bin (where each tone is, its pitch track, its strength over time, the wood)"""
import os,re,sys,glob,json,pickle,struct,numpy as np,soundfile as sf
from spieler import *;from gegen import FARBE,F3;from bank import FR,minphase,level
def inv(d):
    h=np.fft.rfft(d['wood'].astype(float),len(FR)*2-2);return minphase(-20*np.log10(abs(h)+1e-6))
from scan import load,key,f0track
from demo import WARM,bank as dbank
from scipy.signal import resample_poly
OUT='/home/claude/saitensprung/res/tones/';os.makedirs(OUT,exist_ok=True)
I=['bass','cello','viola','violin','violin2','celli','violas','violins'];V='/home/claude/work/vsco/Strings/';HOP=480
ART=dict(sus=0,stac=1,pizz=2,trem=3);LEN=dict(bass=3.4,cello=3.4,viola=5.2,violin=6.,violin2=5.5,celli=5.,violas=5.,violins=5.)
def octave(x,k):
    """file names count octaves in different ways: which one is it really"""
    best=None
    for o in(12,0,-12):
        f=440*2**((k+o-69)/12);s=x[int(.03*SR):int(.6*SR)]
        if not 25<f<3000 or len(s)<4000: continue
        c=np.median(f0track(s,f,960)[:,1]) if len(s)>max(2048,4*SR/f)+960 else 0
        if best is None or c>best[0]+.10: best=(c,k+o)
    return best[1] if best else k
def extra(inst,ps,art,base,vel,b,name):
    d=pickle.load(open('/home/claude/neu/%s.pkl'%inst,'rb'));h=inv(d);o=[]
    for p in ps:
        m=re.search(name,os.path.basename(p));k=key(m[1],base);x=load(p).astype(float);x=sosfiltfilt(butter(2,max(18,440*2**((k-69)/12)*.55),'high',fs=SR,output='sos'),x);e=level(x);on=int(np.argmax(e>e.max()*(.05 if art!='trem' else .1)))
        if art=='trem': end=len(x)-int(np.argmax(e[::-1]>np.percentile(e,95)*.3))
        else: en=int(np.argmax(e));t=e[en:]<e.max()*(.012 if art=='pizz' else .03);end=en+(int(np.argmax(t)) if t.any() else len(t))
        kk=k
        s=x[on+int(.05*SR):on+int(.6*SR)];tr=f0track(s,440*2**((k-69)/12),480) if len(s)>9000 and art!='trem' else []
        if len(tr)>3 and (tr[:,1]>.7).sum()>2: q=69+12*np.log2(np.median(tr[tr[:,1]>.7,0])/440);kk=q if abs(q-k)<.7 else k
        x=fftconvolve(x,h)[:len(x)];a,z=on+int(.03*SR),max(on+int(.12*SR),min(end,on+int(.5*SR)));x/=np.sqrt((x[a:z]**2).mean());r=dict(x=x.astype(np.float32),k=kk,key=k,v=vel(p),up='rr2' in p.lower(),art=art,on=on,end=max(end,on+int(.15*SR)),name=os.path.basename(p));a=on+int(.02*SR);r['b']=bands(x[a:max(a+4000,min(r['end'],on+int(.35*SR)))]);r['half']=0.;r['len']=(r['end']-on)/SR;o.append(r)
    return o
v12=lambda p:.45 if '_v1' in p or '_p_' in p else .9
def takes(inst):
    b=dbank(inst);R=[r for r in b.R if r['art']=='sus' and r.get('fault',0)<6 and r['len']>1.5]
    if inst=='cello': R=[r for r in R if r['v']!=.5 and not(r['v']==.25 and r['up'])]
    if inst=='bass': R=[r for r in R if r['v'] in(.6,1.) or (r['v'] in(.35,.82) and not r['up'])]
    n0=len(R);g=lambda q:sorted(glob.glob(q))
    if inst=='cello':
        S=[r for r in b.R if r['art']=='stac' and r['v'] in(.5,.95)];cnt={}
        for r in S:
            c=(r['key'],r['v']);cnt[c]=cnt.get(c,0)+1
            if cnt[c]<=3: R.append(r)
        R+=extra(inst,g('/home/claude/ref/bigcat/Samples/pizzcato/*.wav'),'pizz',2,lambda p:.8,b,r'^([A-G]#?b?\d)_')
    if inst=='bass': c=V+'Solo Contrabass/';R+=extra(inst,g(c+'Spic/*'),'stac',2,v12,b,r'Spic_([A-G]#?\d)')+extra(inst,g(c+'Pizz/*'),'pizz',2,v12,b,r'Pizz_([A-G]#?\d)')+extra(inst,g(c+'Trem/*'),'trem',2,v12,b,r'Trem_([A-G]#?\d)')
    if inst=='violin': c=V+'Solo Violin/';R+=extra(inst,g(c+'spic/*'),'stac',2,v12,b,r'spic_([A-G]#?\d)')+extra(inst,g(c+'Pizz/*'),'pizz',1,v12,b,r'Pizz_([A-G]#?\d)')+extra(inst,g(c+'Trem/*'),'trem',2,v12,b,r'trem_([A-G]#?\d)')
    if inst=='violins': c=V+'Violin Section/';R+=extra(inst,g(c+'Spic/*'),'stac',2,v12,b,r'Spic_([A-G]#?\d)')+extra(inst,g(c+'Pizz/*'),'pizz',2,v12,b,r'Pizz_([A-G]#?\d)')+extra(inst,g(c+'Trem/*'),'trem',2,v12,b,r'Trem_([A-G]#?\d)')
    if inst=='violas': c=V+'Viola Section/';R+=extra(inst,g(c+'spic/*'),'stac',2,v12,b,r'spic_([A-G]#?\d)')+extra(inst,g(c+'pizz/*'),'pizz',2,v12,b,r'pizz_([A-G]#?\d)')+extra(inst,g(c+'trem/*'),'trem',2,v12,b,r'trem_([A-G]#?\d)')
    if inst=='celli': c=V+'Cello Section/';R+=extra(inst,g(c+'spic/*'),'stac',2,v12,b,r'spic_([A-G]#?\d)')+extra(inst,g(c+'pizzT/*'),'pizz',2,v12,b,r'pizzT_([A-G]#?\d)')+extra(inst,g(c+'trem/*'),'trem',2,v12,b,r'trem_([A-G]#?\d)')
    if inst=='viola':      # a viola between its neighbours: their short strokes and plucks behind its own wood
        for o,lo,hi in(('cello',47,70),('violin',71,90)): R+=[dict(r,x=sosfilt(butter(4,7000,fs=SR,output='sos'),r['x'].astype(float))) for r in ALL[o] if r['art'] in('stac','pizz') and lo<=r['key']<=hi]
    if inst=='violin2': R+=[dict(r) for r in ALL['violin'] if r['art']!='sus']
    return b,R
ALL={}
def pack(inst):
    b,R=takes(inst);ALL[inst]=R;rate=24000 if inst=='bass' else 48000;div=SR//rate;parts=[];at=0;rows=[];tabs=[];ta=0;best={}
    for r in R:
        if 'rough' in r: best[r['key']]=min(best.get(r['key'],0),r['rough'])
    R.sort(key=lambda r:(ART[r['art']],r['key'],r['v']))
    for r in R:
        art=r['art'];x=r['x'].astype(float);e=np.clip(.75*(b.aim(r['k'],r['v'])-r['b']),-14,9)*(1 if art in('sus','stac','trem') else .5);e-=e[2]
        cap=LEN[inst] if art=='sus' else 3.2 if art=='trem' else .55 if art=='stac' else 1.7 if inst!='bass' else 2.4
        i0=max(0,r['on']-480);x=fftconvolve(x,eqfir(e))[:len(x)];i1=min(r['end']+int((.12 if art=='stac' else .02)*SR),r['on']+int(cap*SR),len(x)-20);x=x[i0:i1].copy();on=r['on']-i0;m=int(.03*SR);x[-m:]*=np.linspace(1,0,m)**2
        a,z=(on+int(.10*SR),min(len(x),on+int(1.6*SR))) if art in('sus','trem') else (on,min(len(x),on+int(.3*SR)));q=x[a:z];S=abs(np.fft.rfft(q*np.hanning(len(q))))**2;f=np.fft.rfftfreq(len(q),1/SR);L=(np.sqrt((S*np.interp(f,FR,b.ear)).sum())/len(q)*2.3)**.8*np.sqrt((q**2).mean())**.2;x/=L
        n=len(x)//HOP+2;P=SR/(440*2**((r['k']-69)/12));pos=np.arange(len(x),dtype=float);pad=np.pad(x,(4000,4000)).astype(np.float32)
        if art=='sus':
            wt=np.interp(np.arange(n)*HOP-on,np.arange(len(r['wob']))*240,r['wob']);sl=np.interp(np.arange(n)*HOP-on,np.arange(len(r['slow']))*240,r['slow']);tr=np.interp(pos,np.arange(n)*HOP,wt+sl);PP=P*2**(-tr/12);res=x-.5*(read(pad,pos+4000-PP,TAB)+read(pad,pos+4000+PP,TAB))
        else: wt=sl=np.zeros(n);res=np.zeros(len(x))
        w=np.hanning(1443)[1:-1];w/=w.sum();en=lambda y:np.sqrt(np.maximum(np.interp(np.arange(n)*HOP,pos,np.convolve(y*y,w,'same')),1e-12));e0,er=en(x),en(res);mid=slice(max(1,int((on+.25*SR)/HOP)),max(3,min(n-3,int((on+2*SR)/HOP)))) if art in('sus','trem') else slice(int((on+.02*SR)/HOP),max(int((on+.02*SR)/HOP)+2,min(n-1,int((on+.15*SR)/HOP))));m0,mr=float(np.median(e0[mid])),float(np.median(er[mid]))
        hp=sosfilt(butter(2,max(500,2.2*440*2**((r['k']-69)/12)),'high',fs=SR,output='sos'),x);hh=float(np.sqrt((hp[on:on+int(.09*SR)]**2).mean())) if art=='stac' else float(np.sqrt((hp[on+int(.12*SR):on+int(.5*SR)]**2).mean()))
        y=x if div==1 else resample_poly(x,1,div);pk=abs(y).max();k=9;half=r['half'] if art in('sus',) else 0.
        l=level(x[:on+int(.3*SR)],480);rise=float(np.argmax(l>.6*l.max())/SR-on/SR)
        fz=440*2**((r['k']-69)/12);pt=[float(np.sqrt(S[(f>h*fz*.97)&(f<h*fz*1.03)].sum())/len(q)*2.3/L) if h*fz<12000 else 0. for h in range(1,25)]
        mk=[float(q) for q in r.get('marks',[]) if q<cap][:6];mk+=[99.]*(6-len(mk))
        rows.append([r['k'],r['v'],float(r['up']),ART[art],at,len(y),on,(i1-i0-m)/1.,half,pk/.92,m0,mr,hh,rise,min(9,r.get('fault',0)),max(0,r.get('rough',-99)-best.get(r['key'],-99)) if 'rough' in r else 0,ta,n]+mk+pt)
        q8=lambda v,s:np.clip(np.round(v*s),-127,127).astype(np.int8);tabs.append(np.stack([q8(wt,150),q8(sl,150),q8(20*np.log10(np.maximum(e0/m0,1e-3)),2.),q8(20*np.log10(np.maximum(er/m0,1e-4)),1.5)],1).tobytes());ta+=n
        parts+=[y/pk*.92,np.zeros(512)];at+=len(y)+512
    y=np.concatenate(parts).astype('f4');fn=OUT+inst+'.ogg'
    with sf.SoundFile(fn,'w',rate,1,format='OGG',subtype='VORBIS',compression_level=.45) as f:
        for i in range(0,len(y),SR): f.write(y[i:i+SR])
    z,_=sf.read(fn);N=min(len(z),len(y));print(inst,{a:sum(r['art']==a for r in R) for a in ART},'%.0f s %.1f MB, coding noise %.1f dB, length %d %d'%(len(y)/rate,os.path.getsize(fn)/1e6,10*np.log10(((z[:N]-y[:N])**2).mean()/(y**2).mean()),len(y),len(z)),flush=True)
    C=np.asarray(b.C,dtype='f4')      # how colour follows key and strength
    return struct.pack('<iii',len(rows),ta,rate)+np.array(rows,'<f4').tobytes()+b''.join(tabs)+C.astype('<f4').tobytes()+earlog(b).tobytes()
def earlog(b):
    """how loud the wood makes each pitch: 48 steps an octave from 24 Hz, as wide as a vibrato"""
    l=np.arange(432)/48;f=24*2**l;e=sum(np.interp(f*2**(c/1200),FR,b.ear) for c in(-30,-15,0,15,30))/5;return np.asarray(e,'<f4')
def curve(h): return 20*np.log10(abs(np.fft.rfft(h,len(FR)*2-2))+1e-7)
def third_(d): return np.interp(np.log2(np.maximum(FR,20)),np.log2(F3),d)
def firs():
    E=json.load(open('eich.json'));o=[]
    for i in I:
        w=curve(pickle.load(open(i+'.pkl','rb'))['wood'].astype(float))+(third_(FARBE[i]) if i in FARBE else 0)
        if i in WARM: g,a,b=WARM[i];l=np.log2(np.maximum(FR,20));w1=w+g*np.clip((l-np.log2(a*.7))/(np.log2(a)-np.log2(a*.7)),0,1)*np.clip((np.log2(b*1.7)-l)/(np.log2(b*1.7)-np.log2(b)),0,1)-1.2*np.clip((l-np.log2(3000))/1,0,1);o.append(minphase(w1))
        else: o.append(np.zeros(5760))
        o.append(minphase(w+third_(E['bal']['orchestra'])))
    o.append(minphase(third_(E['bal']['quartet'])));return np.array(o,'<f4')
if __name__=='__main__':
    B=[None]*len(I)
    for i in('cello','violin','bass','viola','violin2','celli','violas','violins'): B[I.index(i)]=pack(i)
    F=firs();open(OUT+'bank.bin','wb').write(struct.pack('<4siii',b'STS1',len(I),F.shape[0],F.shape[1])+b''.join(B)+F.tobytes());print('bank.bin %.2f MB'%(os.path.getsize(OUT+'bank.bin')/1e6),F.shape)
