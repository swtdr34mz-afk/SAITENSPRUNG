import ctypes as C,numpy as np,time
L=C.CDLL('/tmp/raw.so')
def ph(inst,notes,sec,vib=0,attack=.5,grit=.5,life=.3,tone=.5,slide=0,art=0):
    n=int(sec*96000);o=np.zeros(n,'f4');a=np.array(notes,'f4').ravel();h=np.array([vib,attack,grit,life,tone,slide],'f4');L.phrase(inst,len(notes),a.ctypes.data_as(C.c_void_p),h.ctypes.data_as(C.c_void_p),art,n,o.ctypes.data_as(C.c_void_p));return o
def per(x,hz):
    n=len(x);r=np.fft.irfft(abs(np.fft.rfft(x*np.hanning(n),2*n))**2);a,b=int(96000/hz*.45),int(96000/hz*2.2);i=a+r[a:b].argmax();return 96000/i,r[i]/r[0]
if __name__=='__main__':
    t=time.time();bad=0;c=0
    for inst,ks in((0,range(55,101,5)),(1,range(48,90,6)),(2,range(36,82,5)),(3,range(28,66,4))):
        for v in(.15,.5,.95):
            row=[]
            for k in ks:
                hz=440*2**((k-69)/12);x=ph(inst,[(0,1.5,k,v)],1.6)
                q=[]
                for a in(.08,.2,.7,1.2):
                    w=int(max(.05,5/hz)*96000);s=x[int(a*96000):int(a*96000)+w];F,r=per(s,hz);cents=1200*np.log2(F/hz);q.append('.' if abs(cents)<35 and r>.72 else 'x')
                row.append(f'{k}'+''.join(q))
            print(inst,v,' '.join(row))
    print('speed',8*0+time.time()-t,'s for',3*(10+7+10+10)*1.6)
