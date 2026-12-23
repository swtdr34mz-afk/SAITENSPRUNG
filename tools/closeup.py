import sys;sys.path.insert(0,'/home/claude/saitensprung/tools');from truth import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
V='/home/claude/work/vsco/Strings/'
fig,ax=plt.subplots(4,3,figsize=(21,19))
def sg(a,y,t): y=y/abs(y).max();a.specgram(y+1e-7,NFFT=768,Fs=SR,noverlap=700,pad_to=2048,vmin=-135,vmax=-45,cmap='magma');a.set_ylim(0,7000);a.set_title(t)
for j,(f,i,k,v,w) in enumerate([('Solo Violin/Arco Vib/LLVln_ArcoVib_E4_f.wav',VN,64,.8,0),('Cello Section/susvib/susvib_D2_v3_1.wav',VC,50,.8,6),('Solo Contrabass/SusVib/BKCtbss_SusVib_C1_v3_rr1.wav',CB,36,.8,0)]):
    x=load(V+f);e=np.convolve(abs(x),np.ones(480)/480,'same');on=np.argmax(e>.03*e.max());sg(ax[0,j],x[max(0,on-2400):on+int(.55*SR)],'real '+f[-22:]);sg(ax[1,j],render([(.05,'on',i,k,v,w,1)],.6,quiet=True,room=0,stage=0,sag=0,vib=.5).mean(1),'ours')
x=load(REF);x=x/abs(x).max();y,N=ours(x);y=y.mean(1)
for j,(a,b) in enumerate([(.8,1.35),(2.2,2.75),(3.3,3.85)]): sg(ax[2,j],x[int(a*SR):int(b*SR)],f'real {a}');sg(ax[3,j],y[int(a*SR):int(b*SR)],'ours')
plt.tight_layout();plt.savefig('/tmp/w.png',dpi=48)
