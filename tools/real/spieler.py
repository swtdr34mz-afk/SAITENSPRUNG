"""One player: real tones, moved like fingers and a bow move a string; the wood stands still behind it."""
import pickle,numpy as np,numba as nb
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
from scan import f0track,SR
from bank import minphase,FR,level
TAPS=16;PH=1024
_t=np.arange(TAPS)-(TAPS//2-1);TAB=np.array([np.sinc((_t-p/PH)*.94)*.94*np.kaiser(TAPS+2,7.)[1:-1] for p in range(PH+1)],np.float32);TAB/=TAB.sum(1,keepdims=True)
@nb.njit(fastmath=True,cache=True)
def read(x,pos,T):
    n=len(x);o=np.zeros(len(pos),np.float32)
    for i in range(len(pos)):
        p=pos[i];k=int(p);f=(p-k)*1024;j=int(f);w=f-j
        if k<8 or k>=n-9: continue
        s=0.
        for t in range(16): s+=x[k+t-7]*((1-w)*T[j,t]+w*T[j+1,t])
        o[i]=s
    return o
def cross(u,c):
    """two waves that agree by c: the sum keeps its strength"""
    a,b=u,1-u;return a/np.sqrt(np.maximum(a*a+b*b+2*c*a*b,1e-9))
def smo(u): u=np.clip(u,0,1);return u*u*(3-2*u)
def slow(rng,n,every,sd):
    """a wandering hand: smooth noise"""
    m=int(n/SR/every)+5;p=rng.normal(size=m)*sd;t=np.arange(n)/SR/every+1;i=t.astype(int);u=t-i;a,b,c,d=p[i-1],p[i],p[i+1],p[np.minimum(i+2,m-1)]
    return b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))
BC=np.array([60,120,250,500,1000,2000,4000,8000.])
def bands(x):
    S=abs(np.fft.rfft(x*np.hanning(len(x))))**2;f=np.fft.rfftfreq(len(x),1/SR);b=np.array([10*np.log10(S[(f>=c/1.42)&(f<c*1.42)].sum()+1e-9) for c in BC]);return b-10*np.log10(S.sum()+1e-9)
try: BISS=pickle.load(open('/home/claude/neu/biss.pkl','rb'))
except OSError: BISS={}
class Bank:
    def __init__(s,inst):
        d=pickle.load(open('/home/claude/neu/%s.pkl'%inst,'rb'));s.sec=inst in('violins','violas','celli');s.R=d['R'];s.wood=d['wood'].astype(float);s.open=d['open'];s.inst=inst;s.low=min(s.open);A=[];B=[]
        for r in s.R:
            a=r['on']+int(.25*SR);b=r['end']-int(.1*SR)
            if r['art']=='stac' or b-a<6000: a,b=r['on']+int(.05*SR),max(r['on']+int(.2*SR),r['end'])
            r['b']=bands(r['x'][a:b].astype(float));r['len']=(r['end']-r['on'])/SR;e_=level(r['x'][r['on']:r['on']+int(.9*SR)].astype(float),1200);r['half']=float(np.argmax(e_>.45*np.percentile(e_,90))/SR)
            f=440*2**((r['k']-69)/12)
            if r['art']=='sus':
                t=f0track(r['x'][r['on']:].astype(float),f,240,int(max(1500,3*SR/f)));c=69+12*np.log2(t[:,0]/440)-r['k'];c[(abs(c)>.8)|(t[:,1]<.5)]=0;w=int(.06*SR/240)|1;c=np.convolve(np.pad(c,w//2,'edge'),np.hanning(w+2)[1:-1]/np.hanning(w+2).sum(),'valid');sl=np.convolve(np.pad(c,30,'edge'),np.ones(61)/61,'valid');r['wob']=(c-sl)*(not s.sec);r['slow']=sl*(not s.sec)
                A.append((1,(r['k']-60)/12,((r['k']-60)/12)**2,r['v'],r['v']*(r['k']-60)/12));B.append(r['b'])
        s.ear=abs(np.fft.rfft(s.wood,len(FR)*2-2))**2*(FR**2/(FR**2+140.**2));s.ear/=np.median(s.ear[(FR>150)&(FR<1500)])
        s.C=np.linalg.lstsq(np.array(A),np.maximum(np.array(B),-60),rcond=None)[0]
    def aim(s,k,v): u=(k-60)/12;return np.array((1,u,u*u,v,v*u))@s.C
def eqfir(d):
    c=np.interp(np.log2(np.maximum(FR,20)),np.log2(BC),d);return minphase(c)[:2400]
def strings(keys,op,dur=None,sul=1.,stay=None):
    """which string takes which note"""
    n=len(keys);cost=np.full((n,len(op)),1e9);back=np.zeros((n,len(op)),int)
    for i,k in enumerate(keys):
        for j,o in enumerate(op):
            p=k-o
            if p<0 or p>22: continue
            own=.12/sul*max(0,p-7)+(.8 if p==0 and k>op[0] else 0)
            if i==0: cost[i,j]=own;continue
            best=1e9
            for q,oo in enumerate(op):
                c=cost[i-1,q]
                if c>1e8: continue
                pp=keys[i-1]-oo;sp=1 if dur is None else np.clip(.42/dur[i],.35,6.);c+=(.55*sul*abs(j-q)+(.10*sp*max(0,abs(p-pp)-4) if p and pp else .1))if j!=q else .09*sp*max(0,abs(p-pp)-3)
                if c<best: best=c;back[i,j]=q
            cost[i,j]=best+own
    j=int(cost[-1].argmin());o=[j]
    for i in range(n-1,0,-1): j=back[i,j];o.append(j)
    return o[::-1]
def play(bank,notes,seed=1,vib=(18,5.2),vibgain=1.5,slide=.35,noise=1.,tail=2.5,secs=None,life=1.,expr=None,ring=1.,haze=0.,sul=1.,stroke=0.,hair=2.,bite=.6,push=.06,lay=0.,detail=None,span=17,tune=0.,swell=2.2):
    """notes: (start,end,key,strength,bound[,slide seconds])"""
    rng=np.random.default_rng(seed);N=[]
    for q in notes:                                   # a bow is only so long
        a,b,k,v,bd=q[:5];sl=q[5] if len(q)>5 else None;lim=7. if bank.sec or bank.inst=='violin' else 3.1
        m=int(np.ceil((b-a)/lim));m=max(1,m)
        for i in range(m): N.append(dict(a=a+(b-a)*i/m,b=a+(b-a)*(i+1)/m,k=k,v=v,bd=bool(bd) if i==0 else True,turn=i>0,sl=sl if i==0 else None))
    T=secs or N[-1]['b']+tail;n=int(T*SR);y=np.zeros(n+SR);t=np.arange(n+SR)/SR
    st=strings([q['k'] for q in N],bank.open,[min(q['b']-q['a'],(N[i-1]['b']-N[i-1]['a']) if i else 9) for i,q in enumerate(N)],sul)
    for q,s in zip(N,st): q['s']=s
    # strength over time: every note is an arch, a phrase breathes
    if expr is None:
        xs=[0];ys=[N[0]['v']]
        for i,q in enumerate(N):
            d=q['b']-q['a'];u=swell/span*min(1,d/.9)*(.6+.8*rng.random())
            pk=.30+.25*rng.random();o=0 if q['bd'] else .02
            xs+=[q['a']+.02,q['a']+d*pk,q['b']-.02];ys+=[q['v']-o-u*(.55 if not q['bd'] else .15),q['v']+u*.55,q['v']-u*(.45 if i+1<len(N) and N[i+1]['bd'] else .9)]
        E=np.interp(t,xs,ys);w=int(.09*SR);E=fftconvolve(np.pad(E,w,'edge'),np.hanning(2*w+1)/np.hanning(2*w+1).sum(),'valid')
        E=E+slow(rng,len(t),.33,.028*life)+slow(rng,len(t),.09,.011*life)
    else: E=np.interp(t,*expr)
    best_rough={}
    for r in bank.R:
        if 'rough' in r: best_rough[r['key']]=min(best_rough.get(r['key'],0),r['rough'])
    def roll(q,p):
        """how the lying bow goes over from p to q: decided once, both tones keep to it"""
        if 'roll' in q: return
        q['fast']=float(np.clip(min(q['b']-q['a'],p['b']-p['a'])/.42,.55,1.2));q['roll']=((.085+.050*rng.random()) if p['s']!=q['s'] else (.045+.025*rng.random()))*q['fast'];q['grow']=(.13+.09*rng.random())*q['fast']*{'cello':1.15,'bass':1.3}.get(bank.inst,1.);q['in']=q['a']-.45*q['roll']
    lastb=[]
    used=[];chain=None;old=None;info=[]
    vr=vib[1]*(1+.05*slow(rng,len(t),.5,1.));vp=2*np.pi*np.cumsum(vr)/SR+rng.random()*6.28
    synth=bank.inst not in('violin','violin2')
    for i,q in enumerate(N):
        a,b,k,v=q['a'],q['b'],q['k'],q['v'];d=b-a;p=N[i-1] if i else None;nx=N[i+1] if i+1<len(N) else None
        same=q['bd'] and p['s']==q['s'];iv=abs(k-p['k']) if p else 0;kind='new' if not q['bd'] else 'turn' if q['turn'] else 'stroke' if stroke and not q['sl'] else 'same' if same else 'cross'
        # which recording
        short=d<.30 and kind=='new' and any(r['art']=='stac' for r in bank.R);best=None
        for r in bank.R:
            if (r['art']=='stac')!=short: continue
            c=abs(r['k']-(k+tune))*1.5+abs(r['v']-min(v+push,.97))*7+(r['v']<v-.1)*1.0+(used[-3:].count(r['name']))*3+max(0,min(d,3.)+.45-r['len'])*2.2+(r['up']==q.get('up',i%2==1))*.4+r.get('fault',0)*.8+.16*max(0,r.get('rough',-99)-best_rough.get(r['key'],-99))+1.2*sum(m<d+(.5 if kind!='new' else .1) for m in r.get('marks',()))+rng.random()*.5
            if best is None or c<best[0]: best=(c,r)
        r=best[1];used.append(r['name']);q['rec']=r['name']
        # pitch of this string
        if kind in('new','cross','stroke'): chain=dict(k=np.full(len(t),float(k)),t0=a)
        K=chain['k']
        if kind=='same':
            far=iv>=5 or (q['sl'] or 0)>0;w=q['sl'] if q['sl'] else (.055+.013*iv)*(.7+.7*rng.random()) if far else (.010+.012*rng.random()) if rng.random()>slide or iv<2 or min(d,p['b']-p['a'])<.22 else (.035+.012*iv)*(.7+.7*rng.random())
            w=min(w*np.clip(min(d,p['b']-p['a'])/.38,.3,1),.45*min(d,p['b']-p['a'])+.004);lead=.62 if w>.03 else .5;u=(t-(a-w*lead))/w;s_=smo(np.clip(u,0,1)**1.2);K+=(k-p['k'])*np.where(t>=a-w*lead-1,s_,0)
            q['arr']=a+w*(1-lead);q['w']=w
        else: q['arr']=a;q['w']=0
        # landing beside the tone and finding it
        off=(rng.normal()*.055*life if kind!='turn' and k>bank.open[q['s']] else 0);late=(t>=a-.01)&(t<b+tail)
        # vibrato: late, growing, never on an open string
        dep=np.zeros(len(t))
        can=k>bank.open[q['s']] or bank.inst.startswith('viol')
        if d>.24 and can: dep=smo((t-a-(.10+.10*rng.random()))/(.22+.2*rng.random()))*min(1,(d/.7))*(1-.8*smo((t-(b-.05))/.06) if nx and nx['bd'] and not nx['turn'] else 1)*(.75+.5*rng.random())
        if kind=='turn': dep=np.maximum(dep,.9*(t>=a-.1))
        if kind=='stroke' and lay: roll(q,p)
        s0=q['in'] if kind=='stroke' and lay else a-.022-.012*rng.random() if kind=='stroke' else q['arr']-.012 if kind=='same' else a-.014 if kind=='cross' else a-.03 if kind=='turn' else a;xf=(.030+.020*rng.random())*(3.2 if bank.sec else 1.25 if bank.inst in('cello','bass') else 1)
        if kind=='turn': xf=.07
        # how long does it sound
        nk=None if nx is None else('new' if not nx['bd'] else 'turn' if nx['turn'] else 'stroke' if stroke and not nx['sl'] else 'same' if nx['s']==q['s'] else 'cross');s1=b+.20 if nk in('same','turn') else b+1.6
        i0,i1=int(s0*SR),min(int(s1*SR),len(t));tt=t[i0:i1];Ks=K[i0:i1].copy()
        if nk=='same':                                   # the next finger or slide comes on this string: do it here too
            iv2=N[i+1]['k']-k;d2=nx['b']-nx['a'];q2=nx;far=abs(iv2)>=5 or (nx['sl'] or 0)>0;w2=nx['sl'] if nx['sl'] else (.055+.013*abs(iv2))*(.7+.7*rng.random()) if far else (.010+.012*rng.random()) if rng.random()>slide or abs(iv2)<2 or min(d,d2)<.22 else (.035+.012*abs(iv2))*(.7+.7*rng.random())
            nx['sl']=min(w2*np.clip(min(d,d2)/.38,.3,1),.45*min(d,d2)+.004);w2=nx['sl'];lead=.62 if w2>.03 else .5;Ks+=iv2*smo(np.clip((tt-(b-w2*lead))/w2,0,1)**1.2)
        Ks+=tune+off*np.exp(-np.clip(tt-a,0,9)/.09)*(tt>=a-.02)+.035*life*slow(rng,len(tt),.4,1.)+.012*life*slow(rng,len(tt),.07,1.)
        if synth: Ks+=vib[0]/100*dep[i0:i1]*(np.sin(vp[i0:i1])+.12*np.sin(2*vp[i0:i1]+.6)-.25)
        x=r['x'];own=r['k'];on=r['on']
        if r['art']=='sus':
            wb=r['wob'];hop=240
        rate=2**((Ks-own)/12)
        def path(start):
            pos=start+np.cumsum(rate)-rate[0]
            if r['art']=='sus':                          # make the vibrato of the recording as deep as the player wants it; take slow drift out
                h=(pos-on)/hop;j=np.arange(len(wb));f=(0 if synth else vibgain-1)
                g=f*np.interp(h,j,wb)*(1 if synth else 1)-(0 if synth else (1-np.minimum(1,dep[i0:i1]+(kind!='new')*.0))*vibgain*np.interp(h,j,wb))-.7*np.interp(h,j,r['slow']);pos=start+np.cumsum(rate*2**(g/12))-rate[0]
            return pos
        inside=r['end']-int(.05*SR)
        quick={'violin':.055,'violin2':.055,'viola':.075,'cello':.060,'bass':.100}.get(bank.inst,.15)*(1.5-.7*v)*(.8+.5*rng.random())
        if kind=='new': start=float(on-int(.004*SR)+max(0,int((r['half']-quick)*SR)))
        elif kind=='stroke':                             # a new stroke: its real beginning, quickly
            if lay: roll(q,p)
            qk={'violin':.034,'violin2':.034,'viola':.045,'cello':.045,'bass':.070}.get(bank.inst,.1)*(.8+.6*rng.random());start=float(on-int(.004*SR)+max(0,int((r['half']-qk)*SR)))
            if lay: start=float(on+int((max(.20,r['half'])+.22*rng.random())*SR)) if r['len']>1.2 else float(on+int(.12*SR))   # the bow lies on the string: no new beginning, the middle of a stroke
        else:
            start=on+int((.22+.25*rng.random())*SR) if r['len']>1.2 else on+int(.12*SR)
            if kind in('same','turn'):
                m=int(xf*1.3*SR)+int(3*SR/(440*2**((k-69)/12)));ref=y[i0:i0+m];P=SR/(440*2**((own-69)/12));bst=-9;at=start
                for c in np.arange(0,2*P,max(1.,P/64)):
                    z=read(x,start+c+np.cumsum(rate[:m]),TAB);g=(z*ref).sum()/np.sqrt((z*z).sum()*(ref*ref).sum()+1e-9)
                    if g>bst: bst,at=g,start+c
                start=at;info.append(round(float(bst),2));q['fit']=max(0.,float(bst))
        pos=path(start)
        lim=inside;ov=pos>lim
        if ov.any(): A_=max(on+.35*SR,lim-1.2*SR);L_=lim-A_;z_=(pos-lim)%(2*L_);pos=np.where(ov,np.where(z_<L_,lim-z_,A_+(z_-L_)),pos)
        z=read(x,pos,TAB).astype(float)
        if haze and r['art']=='sus':                     # what the hair does between the overtones, taken out of the same recording
            f_=440*2**((own+np.interp((pos-on)/hop,np.arange(len(wb)),wb+r['slow'])-69)/12);P_=SR/f_;amt=np.full(len(z),float(haze))
            if stroke:                                   # the hair speaks round every change: 10 dB more for a tenth of a second
                wd=1.75 if lay else 1.;up_=lambda c,l,rr:np.exp(-np.where(tt<c,((tt-c)/(l*wd))**2,((tt-c)/(rr*wd))**2))
                w_=(.75+.5*rng.random());amt+=(1+haze)*hair*w_*(.8*up_(a+.010,.048,.075) if kind!='turn' else .5*up_(a,.05,.06))
                if nk is not None: amt+=(1+haze)*hair*(.7+.6*rng.random())*(up_(b,.045,.06) if nk!='turn' else .5*up_(b,.05,.05))
            res=z-.5*(read(x,pos-P_,TAB)+read(x,pos+P_,TAB))
            if stroke: res=res*float(haze)+(amt-haze)*sosfilt(butter(2,max(450,3.2*440*2**((k-69)/12)),'high',fs=SR,output='sos'),res);z0_=z;z=z+res
            else: z=z+amt*res
            if stroke:                                   # more hair must not mean louder: the shape of the recorded stroke stays
                w9=int(.030*SR)|1;ev=lambda q9:np.sqrt(np.convolve(q9*q9,np.hanning(w9)/np.hanning(w9).sum(),'same'))+1e-5;r9=ev(z)/ev(z0_);m9=np.median(r9[int(.25*SR):max(int(.4*SR),int(min(d,2.)*SR))]);z=z*np.clip(m9/r9*1.06,.25,1.06);e9=ev(z);s9=np.median(e9[int(.2*SR):max(int(.4*SR),int(min(d,2.)*SR))])*1.12;z=z*np.where(e9>s9,(s9/e9)**.85,1)
        e=np.clip(.75*(bank.aim(k,v)-r['b']),-14,9);e-=e[2];z=fftconvolve(z,eqfir(e))[:len(z)]
        ca,cb=int((s0+.10)*SR)-i0,max(int((min(b,s0+1.6)-.02)*SR)-i0,int(.14*SR));q_=z[min(ca,cb-2000):cb];z_=np.fft.rfft(q_*np.hanning(len(q_)));f_=np.fft.rfftfreq(len(q_),1/SR);z/=(np.sqrt((abs(z_)**2*np.interp(f_,FR,bank.ear)).sum())/len(q_)*2.3+1e-9)**.8*(np.sqrt((q_**2).mean())+1e-6)**.2
        # hands
        g=np.ones(len(z))
        if kind=='new': g*=smo((tt-a)/({'bass':.050,'cello':.034,'viola':.024}.get(bank.inst,.10 if bank.sec else .016)+.06*(1-v)*(rng.random()*.6+.5))/(1+.9*lay))
        elif kind=='stroke' and lay: g*=smo((tt-s0)/q['roll'])*10**(-(2.4+2.2*rng.random())*lay/20*(1-smo((tt-a+.02)/q['grow'])))
        elif kind=='stroke': g*=smo((tt-s0)/(.016+.012*rng.random()))
        elif kind=='cross': g*=smo((tt-s0)/((.030+.02*rng.random())*(3 if bank.sec else 1)));
        else: g*=cross(smo((tt-s0)/xf),q['fit'])
        if kind in('same','turn'):                        # the old recording leaves while the new one enters in step
            f=1-smo((t[i0:]-s0)/xf);y[i0:]*=cross(f,q['fit'])
        if kind in('same','cross'):                      # the bow loses the string for a moment, never twice the same
            dp=(.10+.055*min(iv,7))*(.4+1.1*rng.random())*life;dp=min(dp,.55);dw=(.016+.014*rng.random())*{'bass':1.7,'cello':1.35}.get(bank.inst,1);g*=1-dp*np.exp(-((tt-a)/dw)**2);j0=max(0,i0-int(4*dw*SR))
            if kind=='same': y[j0:i1]*=1-dp*np.exp(-((t[j0:i1]-a)/dw)**2)
        if kind=='turn': g*=1-.30*np.exp(-((tt-a)/.022)**2)
        if nk=='stroke' and lay:                         # the hair leaves this tone while it already moves the next one
            roll(nx,q);u_=smo((tt-nx['in'])/(nx['roll']*1.15));lp=sosfilt(butter(1,700,fs=SR,output='sos'),z);rg=(.30 if nx['s']!=q['s'] else .10)*np.exp(-np.clip(tt-nx['in'],0,9)/(.16 if nx['s']!=q['s'] else .05));z=z*(1-u_)+lp*u_*rg
        elif nk in('new','cross','stroke',None):
            gap=(nx['a']-b) if nx else 9;stop=k==bank.open[q['s']];t1=(.05*(2 if bank.sec else 1) if nk=='cross' and not stop else .11 if gap>.12 else .055)*(1.6 if stop else 1)*{'bass':1.7,'cello':1.4,'viola':1.1}.get(bank.inst,.8);t2=t1*.38
            if nk=='stroke': other=nx['s']!=q['s'];t1=(.10 if other else .045)*(1.5 if stop and other else 1)*{'bass':1.5,'cello':1.35,'viola':1.1}.get(bank.inst,1.);t2=t1*(.8 if lay else .55)
            lp=sosfilt(butter(1,700,fs=SR,output='sos'),z);c=np.clip(tt-(b-(.012 if nk!='new' and nk!='stroke' else .02)),0,9);z=lp*np.exp(-c/t1)+(z-lp)*np.exp(-c/t2)
        if stroke:                                       # the bow turns or changes the string: for a moment it hardly moves, the old tone only rings
            dpp={'violin':.46,'violin2':.46,'viola':.27,'cello':.34,'bass':.26}.get(bank.inst,.3)
            dpp*=.5 if lay else 1.;hole=lambda c,q_:1-min(.62,dpp*q_)*np.exp(-np.where(tt<c,((tt-c)/(.062 if lay else .034))**2,((tt-c)/(.095 if lay else .062))**2))
            if kind=='stroke': g*=hole(a+.006,q.setdefault('hole',(.65+.7*rng.random())*(.45 if rng.random()<.22 else 1)))
            if nk=='stroke': g*=hole(b+.006,nx.setdefault('hole',(.65+.7*rng.random())*(.45 if rng.random()<.22 else 1)))
        z*=g*10**(span*(E[i0:i1]-1)/20)
        if stroke and bite and (kind=='new' or kind=='stroke' and not lay):  # how the hair takes the string, from a real short stroke; only its upper part, the tone itself is already there
            c=min(BISS[bank.inst],key=lambda c:abs(c['k']-(k+tune))*1.4+abs(c['v']-min(.95,v+.1))*3+(c['up']!=(i%2==1))*.5+(id(c) in lastb)*4+rng.random()*.8);lastb.append(id(c));del lastb[:-3]
            m=int(.20*SR);rt=2**((k+tune+off-c['k'])/12);bx=read(c['x'],8+np.arange(m)*rt,TAB).astype(float);bx=sosfilt(butter(2,max(500,2.2*440*2**((k-69)/12)),'high',fs=SR,output='sos'),bx);tb=np.arange(m)/SR;bx*=smo(1-(tb-.055)/.10);bx=sosfilt(butter(2,{'viola':4200,'cello':4200,'bass':2600}.get(bank.inst,6500),fs=SR,output='sos'),bx)
            p0=int((a-min(.030,c['rise']*.6))*SR);ref_=np.sqrt((sosfilt(butter(2,max(500,2.2*440*2**((k-69)/12)),'high',fs=SR,output='sos'),z[int(.12*SR):int(.30*SR)])**2).mean())+1e-6;bx*=ref_/(np.sqrt((bx[:int(.09*SR)]**2).mean())+1e-6)*bite*(.6+.8*rng.random())*(1. if kind=='stroke' else .32 if lay else .8)
            if p0>=0: n_=min(m,len(y)-p0);y[p0:p0+n_]+=bx[:n_]
        if kind in('same','turn'): y[i0:i1]+=z
        else: 
            # what still rings of the last string stays where it is
            y[i0:i1]+=z
    y=y[:n]
    # stronger is also brighter, moment by moment
    lp=sosfilt(butter(1,1100,fs=SR,output='sos'),y);w=E[:n]-np.interp(t[:n],[(q['a']+q['b'])/2 for q in N],[q['v'] for q in N]);y=lp+(y-lp)*10**(span*.55*np.clip(w,-.4,.4)/20)
    if detail is not None: detail.update(N=N,info=info,E=E)
    return y
def body(bank,y,ring=1.):
    """the other strings ring along, then the wood"""
    s=np.zeros(len(y))
    if ring: s=sympathy(y,np.array([SR/(440*2**((o-69)/12)) for o in bank.open]),np.array([dict(bass=1.3,cello=3.2,viola=1.8).get(bank.inst,1.1)]*len(bank.open)))
    return fftconvolve(y+ring*s,bank.wood)[:len(y)]
@nb.njit(cache=True)
def sympathy(y,P,T60):
    o=np.zeros(len(y))
    for j in range(len(P)):
        p=P[j]-.5;n=int(p);fr=p-n;b=np.zeros(n+2);w=0;l=0.;g=10**(-3*P[j]/48000/T60[j]);
        for i in range(len(y)):
            r=w-n
            if r<0: r+=n+2
            r1=r-1
            if r1<0: r1+=n+2
            v=(1-fr)*b[r]+fr*b[r1];l=.5*v+.5*l;b[w]=.19*(1-g)*y[i]+g*l;o[i]+=l;w+=1
            if w==n+2: w=0
    return o
