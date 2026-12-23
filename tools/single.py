"""Single real notes against ours: colour in half octaves, noise between the overtones, how long the note takes to speak"""
import sys,glob,re,pickle;from truth import *;sys.argv=['x','/home/claude/work/vsco/Strings'];from body import f0,partials
R=pickle.load(open('/home/claude/work/body.pkl','rb'));V=sys.argv[1]
def rise(x,sr=SR):
    e=np.sqrt(np.convolve(x**2,np.ones(720)/720,'same'));m=np.median(e[int(.5*sr):int(1.2*sr)]);a=np.argmax(e>.03*m);return [round((np.argmax(e[a:]>q*m))/sr*1000) for q in(.25,.5,.8)]
for S,inst,who in(('Solo Violin/Arco Vib',VN,0),('Violin Section/susVib',VN,8),('Viola Section/susvib',VA,8),('Cello Section/susvib',VC,8),('Solo Contrabass/SusVib',CB,0)):
    A=[];B=[];HA=[];HB=[];TA=[];TB=[]
    for q in [q for q in R if q['set']==S and q['r']>.9 and q['F']>30]:
        x=load(f"{V}/{S}/{q['file']}");e=np.convolve(abs(x),np.ones(960)/960,'same');on=np.argmax(e>.05*e.max());x=x[max(0,on-2400):on+int(2.4*SR)];d=q['dyn']
        y=render([(.05,'on',inst,q['key'],d,who,0),(2.4,'off',inst,q['key'])],2.5,quiet=True,room=0,stage=0,sag=0,vib=.5 if 'Vib' in S or 'vib' in S else 0).mean(1)
        for z,L1,H1,T1 in((x,A,HA,TA),(y,B,HB,TB)):
            s=z[int(.6*SR):int(2.2*SR)];L1.append(band(s)[1]);F,_=f0(s,q['F']*.955,q['F']*1.05);P,N=partials(s,F,cents=60);h=10*np.log10(np.maximum(P,1e-20)/np.maximum(N,1e-20));f=np.arange(1,len(P)+1)*F;H1.append([np.mean(h[(f>a)&(f<b)]) if ((f>a)&(f<b)).any() else np.nan for a,b in((300,1200),(1200,3000),(3000,7000))]);T1.append(rise(z))
    print(S);print(' real',np.mean(A,0).round().astype(int),'hnr',np.nanmean(HA,0).round(),'ms',np.median(TA,0));print(' ours',np.mean(B,0).round().astype(int),'hnr',np.nanmean(HB,0).round(),'ms',np.median(TB,0))
