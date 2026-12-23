from micro import *;from body import f0,partials
B='/home/claude/ref/sso/Sonatina Symphonic Orchestra/Samples/'
D={}
for nm,i,pat,dyn in(('Cello',VC,B+'Cello/cello-[a-g]*',.6),('Viola',VA,B+'Viola/viola-sus*',.6),('Bass',CB,'/home/claude/ref/db/arco/arco_*_mf_down.wav',.5)):
    A=[];O=[];HA=[];HO=[];TA=[];TO=[]
    for p in sorted(glob.glob(pat)):
        if 'noise' in p: continue
        m=re.search(r'[-_]([a-g]#?)(\d)[._]',os.path.basename(p).lower())
        if not m: continue
        k=N[m[1]]+12*(int(m[2])+1)
        x=load(p);x=x/abs(x).max()
        if i==CB: k=k if True else k
        g=440*2**((k-69)/12);s=x[int(.6*SR):int(2*SR)]
        y=render([(.02,'on',i,k,dyn,0,1),(2.6,'off',i,k)],2.7,quiet=True,room=0,stage=0,sag=0).mean(1);t=y[int(.6*SR):int(2*SR)]
        for q,L,H in((s,A,HA),(t,O,HO)):
            L.append(band(q)[1]);F,_=f0(q,g*.95,g*1.05);P,Nn=partials(q,F,cents=50);h=10*np.log10(np.maximum(P,1e-20)/np.maximum(Nn,1e-20));f=np.arange(1,len(P)+1)*F;H.append([np.nanmean(h[(f>a)&(f<b)]) if ((f>a)&(f<b)).any() else np.nan for a,b in((60,500),(500,1500),(1500,4000),(4000,8000))])
    print(nm,'\n real',np.mean(A,0).round().astype(int),'hnr',np.nanmean(HA,0).round(),'\n ours',np.mean(O,0).round().astype(int),'hnr',np.nanmean(HO,0).round())

    D[nm]=np.mean(A,0)-np.mean(O,0)
import re as R
if len(sys.argv)>1:
    p='/home/claude/saitensprung/dsp/wood.inc';t=open(p).read();e=np.array([200*2**(i/2+.25) for i in range(13)]);f=30*2**(np.arange(112)/12)
    for nm in D:
        m=R.search(r'W_%s_SOLO\[NW\] = \{(.*?)\}'%nm.upper(),t);v=np.array([float(x.rstrip('f')) for x in m[1].split(',')]);d=D[nm].copy();d[:2]*=0.0;d[2:4]*=.5;v=v+np.clip(np.interp(np.log2(f),np.log2(e),d),-8,8)*.8;t=t.replace(m[1],','.join('%.1ff'%x for x in v))
    open(p,'w').write(t)
