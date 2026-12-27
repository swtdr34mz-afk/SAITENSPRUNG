import sys;from gegen import *
from refs import stats
for w in sys.argv[1:] or ('v2','vc','va','vn','cb'):
    lo=dict(v2=55,vc=55,va=110,vn=150,cb=55)[w];x,m,tune,T,s=pickle.load(open(OUT%w,'rb'));o=[]
    for h in (0,.7,1.6):
        _,y,N,_=ref(w,haze=h);q=room(y,*ROOM[w]).mean(1);o.append((h,list(stats(q,m,tune,lo))))
    print(w,'[moves, order low mid high] real',list(stats(x,m,tune,lo)),'ours',o)
