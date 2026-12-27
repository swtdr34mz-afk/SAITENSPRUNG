"""The front (1 unit = 100 panel units; 15 x 9.6): the belly of a huge old cello seen close, its edge with two corners, purfling, cracked varnish; ebony knobs with a pearl eye like the frog of a bow, a ring of amber round each.
   python3 front.py OUTDIR PERCENT SAMPLES panel|ring|knob|key|look"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import common as C; from common import *
out=sys.argv[1]; pct=int(sys.argv[2]); spp=int(sys.argv[3]); what=sys.argv[4]; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','')
s=C.reset(8); W,H=15.0,9.6
U=lambda x,y:(x/100-W/2,H/2-y/100)          # panel units -> scene
def flamed(name,a,b_,axis=0,rough=.20,coat=.8,s=1.,deep=1.):
    """tiger maple: broken bands across the grain, fine pores along it"""
    m=mat(name,a,rough,0,rvar=.05,coat=coat); nt=m.node_tree; b=nt.nodes['Principled BSDF']; L=nt.links.new; tc=[n for n in nt.nodes if n.type=='TEX_COORD'][0]
    def noise(sc,det,dist,stretch):
        mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; L(tc.outputs['Object'],mp.inputs['Vector']); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Distortion'].default_value=dist; L(mp.outputs[0],n.inputs['Vector']); return n.outputs['Fac']
    al=(1,.16,1) if axis==0 else (.16,1,1); ac=(.05,1.6,1) if axis==0 else (1.6,.05,1)
    f=noise(3.1*s,2.5,.55,al); g=noise(26*s,6,.4,ac); w=noise(.55,3,.3,(1,1,1)); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[0].color=(*a,1); r.color_ramp.elements[1].position=.64; r.color_ramp.elements[1].color=(*b_,1); L(f,r.inputs['Fac'])
    q=nt.nodes.new('ShaderNodeMapRange'); q.inputs[1].default_value=.3; q.inputs[2].default_value=.7; q.inputs[3].default_value=.72; q.inputs[4].default_value=1.12; L(g,q.inputs['Value']); q2=nt.nodes.new('ShaderNodeMapRange'); q2.inputs[1].default_value=.3; q2.inputs[2].default_value=.7; q2.inputs[3].default_value=1-.38*deep; q2.inputs[4].default_value=1+.18*deep; L(w,q2.inputs['Value'])
    mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L(q.outputs[0],mu.inputs[0]); L(q2.outputs[0],mu.inputs[1]); h=nt.nodes.new('ShaderNodeHueSaturation'); L(r.outputs[0],h.inputs['Color']); L(mu.outputs[0],h.inputs['Value']); L(h.outputs[0],b.inputs['Base Color']); b.inputs['Coat Roughness'].default_value=.10; return m
maple=flamed('maple',(.060,.011,.0025),(.250,.062,.012),1,.22,.9); lac=mat('lac',(.010,.010,.012),.10,0,.01,3,.04,coat=1)
gren=flamed('gren',(.0190,.0042,.0015),(.092,.0230,.0060),0,.30,.40,1.05); grenk=wood('grenk',(.0045,.0040,.0038),(.016,.012,.010),.20,.8,2,1.6)
def brushed(name,col,rough,an=.75,axis='X'):
    m=mat(name,col,rough,1,.05,60,.05,stretch=(1,46,1),aniso=an); nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTangent'); t.direction_type='RADIAL'; t.axis='Y' if axis=='X' else 'X'; nt.links.new(t.outputs[0],b.inputs['Tangent']); return m
alu=brushed('alu',(.62,.62,.64),.26); chrome=mat('chrome',(.62,.40,.17),.27,1,rvar=.07); black=mat('black',(.17,.165,.16),.30,1,rvar=.04); gap=mat('gap',(.002,.002,.003),.8)
silver=mat('silver',(.86,.76,.57),.5,.0,rvar=0,emit=(.86,.74,.53),es=.17); dim=mat('dim',(.62,.42,.18),.4,.7,rvar=0); blk=mat('blk',(.026,.025,.025),.30,0,.05,120,.06,coat=.35)
face=turned('face',(.70,.69,.68),.25); edge=turned('edge',(.88,.60,.27),.08,0); rub=mat('rub',(.010,.010,.011),.55,0,.2,120)
for m_,b_ in ((grenk,.012),):      # polished wood, not leather
    for n_ in m_.node_tree.nodes:
        if n_.type=='BUMP': n_.inputs['Strength'].default_value=b_
fonts={}
def text(t,x,y,z,size,font,m,al='CENTER',sp=1.0,ext=0,bev=0,shear=0):
    f=fonts.setdefault(font,bpy.data.fonts.load(D+font+'.ttf')); c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=f; c.size=size; c.align_x=al; c.align_y='CENTER'; c.space_character=sp; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=4; c.shear=shear
    o=bpy.data.objects.new('t',c); C.sc.collection.objects.link(o); q=U(x,y); o.location=(*q,z); c.materials.append(m); return o
def rr(x,y,w,h,r,n=10):
    ps=[]
    for cx,cy,a in ((x+w/2-r,y+h/2-r,0),(x-w/2+r,y+h/2-r,90),(x-w/2+r,y-h/2+r,180),(x+w/2-r,y-h/2+r,270)):
        for i in range(n+1): t=math.radians(a+90*i/n); ps.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return ps
def slab(outer,holes,z0,z1,m,r=.03):
    cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
    for ps in [outer]+holes:
        sp=cu.splines.new('POLY'); sp.points.add(len(ps)-1); sp.use_cyclic_u=True
        for p,q in zip(sp.points,ps): p.co=(q[0],q[1],0,1)
    cu.extrude=(z1-z0)/2-r; cu.bevel_depth=r; cu.bevel_resolution=4; cu.offset=-r
    o=bpy.data.objects.new('slab',cu); C.sc.collection.objects.link(o); o.location.z=(z0+z1)/2; cu.materials.append(m); return o
def prect(x,y,w,h,r): q=U(x+w/2,y+h/2); return rr(*q,w/100,h/100,r)
def screw(x,y,z,m=black):
    q=U(x,y); link(lathe([(.082,0),(.082,.02),(.066,.036)],m,40),'s',None,(*q,z)); 
    a=random.uniform(0,3)
    for k in (0,1): box(q[0],q[1],z+.034,.085,.018,.008,gap,0,(0,0,a+k*math.pi/2))
gold=mat('gold',(.95,.68,.32),.13,1,rvar=.03); pearlm=mat('pearlm',(.80,.70,.52),.16,0,rvar=.05,coat=1)
velvet=wood('velvet',(.0050,.0040,.0036),(.017,.0125,.0100),.24,.5,0,1.3); bone=mat('bone',(.46,.33,.17),.4,0,rvar=0)
KN=.40
def knob(x,y,v=0,par=None):
    """the frog of a bow, turned: ebony, a collar of old silver, the eye of mother of pearl in its ring, a line of pearl that shows the way"""
    q=U(x,y) if par is None else (0,0); e=bpy.data.objects.new('k',None); C.sc.collection.objects.link(e); e.location=(*q,.0); k=KN
    fl=lambda t,h:(.010*max(0,math.cos(2*math.pi*t*60))**1.5 if .10<h<.30 else 0)
    link(lathe([(k*1.0,.0),(k*1.0,.045),(k*.985,.06),(k*.95,.066),(k*.93,.06)],edge,200),'b',None,(0,0,0),par=e)
    link(lathe([(k*.93,.05),(k*.935,.10),(k*.925,.14),(k*.91,.26),(k*.905,.31),(k*.88,.345),(k*.84,.362),(k*.80,.360),(k*.78,.350)],ebk,480,flute=fl),'b',None,(0,0,0),par=e)
    link(lathe([(k*.785,.345),(k*.775,.366),(k*.755,.374),(k*.735,.366),(k*.73,.350)],edge,160),'e',None,(0,0,0),par=e)
    link(lathe([(k*.735,.352),(k*.70,.362),(k*.5,.372),(k*.40,.374)],ebk,128),'f',None,(0,0,0),par=e)
    link(lathe([(k*.41,.368),(k*.405,.386),(k*.385,.392),(k*.360,.386),(k*.352,.370)],edge,128),'e',None,(0,0,0),par=e); link(lathe([(k*.355,.372),(k*.33,.381),(k*.18,.388),(.003,.390)],eye,96),'pp',None,(0,0,0),par=e)
    box(0,k*.575,.372,.034,k*.27,.012,eyeline,.004,par=e)
    e.rotation_euler[2]=math.radians(135-270*v); return e
def pearls(name,es=0):      # abalone: rose, green and blue lie in it in waves
    m=mat(name,(.8,.75,.68),.20,0,0,20,rvar=0,coat=.9); nt=m.node_tree; b=nt.nodes['Principled BSDF']; tc=[n for n in nt.nodes if n.type=='TEX_COORD'][0]; oi=nt.nodes.new('ShaderNodeObjectInfo'); mp=nt.nodes.new('ShaderNodeMapping'); nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(oi.outputs['Random'],mp.inputs['Location']); w=nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=1.9; w.inputs['Distortion'].default_value=7; w.inputs['Detail'].default_value=2.5; w.inputs['Detail Scale'].default_value=1.4; nt.links.new(mp.outputs[0],w.inputs['Vector']); r=nt.nodes.new('ShaderNodeValToRGB'); E=r.color_ramp.elements; E[0].position=0; E[0].color=(.40,.58,.50,1); E[1].position=1; E[1].color=(.70,.48,.46,1)
    for q,c in((.22,(.70,.68,.54,1)),(.42,(.82,.74,.58,1)),(.60,(.50,.54,.66,1)),(.80,(.78,.68,.60,1))): e_=E.new(q); e_.color=c
    nt.links.new(w.outputs['Fac'],r.inputs['Fac']); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    if es: nt.links.new(r.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=es
    return m
eye=pearls('eye'); eyeline=mat('eyeline',(.86,.78,.62),.25,0,rvar=0,emit=(.86,.76,.58),es=.35,coat=.6); ebk=mat('ebk',(.0085,.0072,.0066),.26,0,.05,70,.05,coat=.35,stretch=(1,.08,1))
# ---- the layout (panel units), shared with src/PluginEditor.cpp
import numpy as np, cv2
YK=826; PX=lambda i:round(75+1350/13*(i+.5))
KEYS=['ARCO','SPICCATO','TREMOLO','PIZZICATO']                      # four strokes, each with its sign from the score
KN_=[('BITE',4),('HAIR',5),('PLACE',6),('VIBRATO',7),('SLIDE',8),('PLAYERS',9),('SLOPPY',10),('HALL',11),('VOLUME',12)]
SR=.40
def key(n,on,par):
    """an ebony button in a brass ring, the sign let in as mother of pearl; lit from behind when it is on"""
    k=SR; z=-.05 if on else 0
    link(lathe([(k*1.13,0),(k*1.13,.03),(k*1.09,.06),(k*1.02,.065),(k*.99,.04),(k*.99,-.02)],chrome,160),'r',None,(0,0,0),par=par)
    link(lathe([(k*.93,-.05),(k*.93,z+.15),(k*.91,z+.185),(k*.86,z+.205),(k*.80,z+.200),(k*.5,z+.176),(.003,z+.168)],grenk,160),'h',None,(0,0,0),par=par)
    m=pearlm
    if on:
        m=mat('keylit',(.45,.25,.10),.3,0,rvar=0,emit=(1,.44,.085),es=3.2); g=mat('keyhalo',(0,0,0),1,0,rvar=0,alpha=0); nt=g.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); gr=nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/(k*.88),1/(k*.88),0); nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],gr.inputs[0]); pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.5; nt.links.new(gr.outputs['Fac'],pw.inputs[0]); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.50; nt.links.new(pw.outputs[0],mu.inputs[0]); nt.links.new(mu.outputs[0],b.inputs['Alpha']); b.inputs['Emission Color'].default_value=(1,.33,.05,1); b.inputs['Emission Strength'].default_value=1.3
        link(lathe([(k*.87,z+.214),(.002,z+.215)],g,64),'g',None,(0,0,0),par=par)
    h=z+.186; B=lambda x,y,w,d,r=0: box(x,y,h,w,d,.022,m,.004,(0,0,r),par=par)
    if n==0: B(0,.085,.27,.062); B(-.113,-.030,.044,.166); B(.113,-.030,.044,.166)
    elif n==1:
        for x in(-.125,0,.125): link(lathe([(.044,h-.02),(.044,h+.006),(.036,h+.013),(.001,h+.014)],m,40),'d',None,(x,-.055,0),par=par)
        P=[(.17*math.cos(t),.005+.115*math.sin(t)) for t in [math.pi*q/16 for q in range(17)]]
        for (xa,ya),(xb,yb) in zip(P,P[1:]): B((xa+xb)/2,(ya+yb)/2,math.hypot(xb-xa,yb-ya)+.008,.024,math.atan2(yb-ya,xb-xa))
    elif n==2:
        for y in(-.085,0,.085): B(0,y,.25,.040,.42)
    else: B(0,0,.255,.046); B(0,.0765,.046,.105); B(0,-.0765,.046,.105)

def edge_line():
    """the outline of a cello between its corners: outer bout, corner, the long hollow of the middle, corner, outer bout"""
    import shape; L=shape.cat([(-60,700),(-20,668),(30,634),(74,612),(104,601),(121,598)],16); R=shape.cat([(133,603),(150,614),(200,630),(300,642),(470,649),(750,651)],20); h=np.vstack([L,R]); return np.vstack([h,(h[::-1]*[-1,1]+[1500,0])[1:]])
def board():
    """height, colour and roughness of the belly as pictures, 2 pixels a unit"""
    from scipy.ndimage import distance_transform_edt, gaussian_filter; from scipy.spatial import cKDTree
    px=2; X0,Y0=-60,560; w,h=1620,460; Wp,Hp=w*px,h*px; P=edge_line(); poly=np.vstack([P,[(1640,1100),(-140,1100)]]); m=np.zeros((Hp,Wp),np.uint8); cv2.fillPoly(m,[np.round((poly-[X0,Y0])*px*16).astype(np.int32)],255,cv2.LINE_AA,4); d=distance_transform_edt(m>127)/px
    g=np.random.default_rng(5); n=lambda sx,sy,a=1:(lambda q:q/q.std()*a)(cv2.resize(cv2.GaussianBlur(g.normal(size=(max(8,int(Hp/sy)),max(8,int(Wp/sx)))).astype('f4'),(0,0),1.0),(Wp,Hp),interpolation=cv2.INTER_CUBIC))
    z=np.where(d<10,-6*(1-np.sqrt(np.clip(1-(1-d/10)**2,0,1))),0)-7*np.exp(-((d-30)/17)**2)+13*(1-np.exp(-np.clip(d-26,0,999)/70)); z=np.where(m>127,z,-30); z=gaussian_filter(z,1.2)
    x=np.arange(Wp)[None]/px+X0+n(90,1400,2.2)+n(24,900,.6); ph=x/7.6+np.interp(x,np.arange(-80,1600,10),np.cumsum(g.normal(size=168)*.18)); ring=ph%1; late=np.clip((ring-.52)/.36,0,1)**2*(ring<.96); tint=np.interp(ph,np.arange(-20,260),g.normal(size=280)*.12)
    c0,c1=np.array([.112,.0315,.0088]),np.array([.0175,.0056,.0028]); yy=(np.arange(Hp)/px+Y0)[:,None]; k=np.clip(.55+.17*n(700,900)+.09*n(260,300)+.35*np.exp(-d/40)+tint*.8+.30*np.clip((yy-880)/80,0,1),0,1); C=(1-k)[...,None]*c0+k[...,None]*c1; C=C*(1-.38*late)[...,None]
    flame=.10*np.sin((yy+.12*x)*.55+n(260,130,2.4))*np.clip(n(500,420)*.4+.4,0,1); C=C*(1+flame)[...,None]
    for a,ww,cc in((21.0,2.6,(.0030,.0026,.0024)),(24.8,3.4,(.30,.185,.075)),(28.6,2.6,(.0030,.0026,.0024))): q=np.clip(1.4-abs(d-a)/ww*2,0,1); C=C*(1-q[...,None]*.96)+np.array(cc)*(q*.96)[...,None]
    gold=np.array([.26,.115,.032]); bare=np.clip(np.exp(-((d-7)/6)**2)*(.35+.35*n(120,60)),0,.8); C=C+(gold-C)*(bare*.55)[...,None]      # where hands have touched the edge for two hundred years
    s=np.zeros((Hp,Wp),np.float32)
    for _ in range(230): p=np.array([g.uniform(0,Wp),g.uniform(0,Hp)]); a=g.normal(.3,.9); l=g.uniform(6,70)*px; q=p+np.array([np.cos(a),np.sin(a)])*l; cv2.line(s,tuple(p.astype(int).tolist()),tuple(q.astype(int).tolist()),float(g.uniform(.2,.9)),1,cv2.LINE_AA)
    P_=np.stack([g.uniform(0,w,3400),g.uniform(0,h,3400)],1); yq,xq=np.mgrid[0:Hp//2,0:Wp//2]; D,_=cKDTree(P_*[1,.62]).query(np.stack([xq.ravel()*2/px,yq.ravel()*2/px],1)*[1,.62],k=2); net=cv2.resize(np.exp(-((D[:,1]-D[:,0])/.55)**2).reshape(Hp//2,Wp//2).astype('f4'),(Wp,Hp))*np.clip(.30+.55*n(220,200),0,1)
    C=C*(1-.45*net)[...,None]+np.array([.16,.085,.035])*(.30*s)[...,None]; rough=np.clip(.27+.045*n(150,150)+.16*s+.10*bare+.12*net,.10,.7); bump=np.clip(.5-.20*late-.30*net-.25*s+.04*n(4,40),0,1); T='/tmp/board'; al=(m>0)
    cv2.imwrite(T+'_c.png',(np.clip(C[...,::-1],0,1)**(1/2.2)*65535).astype('u2')); cv2.imwrite(T+'_r.png',(rough*255).astype('u1')); cv2.imwrite(T+'_b.png',(bump*65535).astype('u2'))
    st=2; Z=z[::st,::st]; ny,nx=Z.shape; bm=bmesh.new(); uv=bm.loops.layers.uv.new('u'); M=al[::st,::st]; V=[[bm.verts.new((*U(c*st/px+X0,r*st/px+Y0),Z[r,c]/100-.13)) if M[r,c] else None for c in range(nx)] for r in range(ny)]
    for r in range(ny-1):
        for c in range(nx-1):
            q=(V[r+1][c],V[r+1][c+1],V[r][c+1],V[r][c])
            if None in q: continue
            f=bm.faces.new(q)
            for l,(a,b) in zip(f.loops,((r+1,c),(r+1,c+1),(r,c+1),(r,c))): l[uv].uv=(b*st/Wp,1-a*st/Hp)
    me=bpy.data.meshes.new('board'); bm.to_mesh(me); bm.free(); ma=mat('board',(1,1,1),.28,0,rvar=0,coat=.45); nt=ma.node_tree; B=nt.nodes['Principled BSDF']; B.inputs['Coat Roughness'].default_value=.13; B.inputs['Coat Tint'].default_value=(1,.86,.68,1); B.inputs['Specular IOR Level'].default_value=.3
    def im(p,data): t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p); t.interpolation='Cubic'; t.extension='EXTEND'; t.image.colorspace_settings.name='Non-Color' if data else 'sRGB'; return t
    nt.links.new(im(T+'_c.png',0).outputs[0],B.inputs['Base Color']); nt.links.new(im(T+'_r.png',1).outputs[0],B.inputs['Roughness']); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.30; bp.inputs['Distance'].default_value=.012; nt.links.new(im(T+'_b.png',1).outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],B.inputs['Normal']); link(me,'board',ma,smooth=True)
amber=mat('amber',(.30,.10,.01),.25,0,rvar=0,emit=(1,.30,.025),es=1.15,coat=1); unlit=mat('unlit',(.030,.012,.004),.16,0,rvar=0,coat=1)
def ring(i,m,v=1.):
    """a groove round the knob with a line of amber in it"""
    q=U(PX(i),YK); a0,a1=math.radians(225),math.radians(225-270*v)
    for r,w,z,mm in((KN*1.215,.052,.022,gap),(KN*1.215,.028,.034+(.008 if m is amber else 0),m)):
        n=120; bm=bmesh.new(); A=[(bm.verts.new((q[0]+(r-w/2)*math.cos(t),q[1]+(r-w/2)*math.sin(t),z)),bm.verts.new((q[0]+(r+w/2)*math.cos(t),q[1]+(r+w/2)*math.sin(t),z))) for t in np.linspace(a0+(.03 if mm is gap else 0),a1-(.03 if mm is gap else 0),n)]
        for a,b in zip(A,A[1:]): bm.faces.new((a[0],b[0],b[1],a[1]))
        me=bpy.data.meshes.new('r'); bm.to_mesh(me); bm.free(); link(me,'ring',mm)
def panel(lit=False):
    board()
    q=U(1284,692); slab(rr(*q,3.12,.44,.08),[rr(*q,2.99,.31,.05)],.0,.09,chrome,.02); box(q[0],q[1],.012,3.0,.34,.03,gap,0)
    text('Saitensprung',750,694,.035,.555,'Yellowtail-Regular',gold,ext=.016,bev=.008)
    def line(xa,xb,y): a=U(xa,y); b=U(xb,y); box((a[0]+b[0])/2,a[1],.004,b[0]-a[0],.012,.004,dim,0)
    def head(tx,i,j):
        xa,xb,y=PX(i)-38,PX(j)+38,750; w=len(tx)*5.4+12; m=(xa+xb)/2; text(tx,m,y,.006,.172,'Barlow-SemiBold',silver,sp=1.35)
        if m-w-6>xa+14: (line(xa,m-w-6,y), line(m+w+6,xb,y))
    for t,i,j in (('STROKE',0,3),('BOW',4,6),('LEFT HAND',7,8),('SECTION',9,10),('ROOM',11,12)): head(t,i,j)
    for n,i in KN_: text(n,PX(i),YK+76,.006,.185,'Barlow-Bold',silver,sp=1.04); ring(i,amber if lit else unlit)
    for i in range(4): text(KEYS[i],PX(i),YK+76,.006,.185,'Barlow-Bold',silver,sp=1.04); q=U(PX(i),YK); link(lathe([(SR*.98,.0),(SR*.90,-.001),(.001,-.002)],gap,64),'hole',None,(*q,.004))
def lights():
    """one lamp high on the left, its light grazes the wood; dim light from above so that nothing drowns"""
    world((.05,.06,.08),.25); area((-9,8,6),(-2,-2.5,0),1.6,2.0,1150,(1,.74,.46)); area((4,9,7),(2,-3,0),4,1.6,420,(1,.80,.56)); area((11,-1,3),(4,-3,0),1.2,6,260,(.50,.70,1)); area((0,-10,5),(0,-3,0),14,2,120,(1,.78,.55)); o=area((0,0,16),(0,-2.5,0),12,7,420,(1,.88,.74)); o.visible_glossy=False
    c=bpy.data.collections.new('m')      # the metal and the pearls mirror lamps of their own
    for o in C.sc.objects:
        if getattr(o.data,'materials',None) and any(m and m.name.split('.')[0] in('chrome','edge','gold','eye','eyeline','pearlm') for m in o.data.materials): c.objects.link(o)
    k=bpy.data.collections.new('eb')      # ebony is black, one sees it only by what it mirrors
    for o in C.sc.objects:
        if getattr(o.data,'materials',None) and any(m and m.name.split('.')[0] in('ebk','grenk') for m in o.data.materials): k.objects.link(o)
    for l in (area((-4.5,5.5,14),(0,-1,0),7,3.5,520,(1,.88,.72)),area((9,-6,10),(0,-2,0),3,6,170,(.80,.86,1)),area((0,-2,17),(0,-2,0),16,5,130,(1,.92,.82))):
        if len(k.objects): l.light_linking.receiver_collection=k
        else: bpy.data.objects.remove(l)
    for l in (area((0,-1,17),(0,-2.5,0),14,5,95,(1,.86,.62)),area((-5,3,13),(-3,1,0),5,2,120,(1,.92,.80)),area((-6,7,11),(0,0,0),7,3,260,(1,.90,.76)),area((7,-5,10),(0,0,0),4,5,110,(1,.78,.55)),area((-12,3,2.5),(0,0,0),4,8,380,(1,.88,.72)),area((12,2,2.5),(0,0,0),4,8,160,(.62,.78,1)),area((0,13,4),(0,0,0),14,2,170,(1,.92,.82))):
        if len(c.objects): l.light_linking.receiver_collection=c
        else: bpy.data.objects.remove(l)
C.sc.view_settings.exposure=.20
def camera(x,y,w,h,ppu):
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=max(w,h); o=bpy.data.objects.new('c',c); C.sc.collection.objects.link(o); C.sc.camera=o; o.location=(x,y,20); r=C.sc.render; r.resolution_x=round(w*ppu); r.resolution_y=round(h*ppu); r.resolution_percentage=pct
def catch():
    o=box(0,0,-.05,30,30,.1,gren,0); o.is_shadow_catcher=True; C.sc.render.film_transparent=True; C.sc.render.image_settings.color_mode='RGBA'
def key_at(i,on,flat=True):
    e=bpy.data.objects.new('s',None); C.sc.collection.objects.link(e); q=U(PX(i),YK) if not flat else (0,0); e.location=(*q,0); key(i,on,e); e.rotation_euler[2]=math.radians((1.2,-1.0,.6,-1.4)[i]); return e
if what in('panel','ring','look'):      # ring: the same with every line of amber lit
    panel(what=='ring'); camera(0,0,W,H,200); r=C.sc.render; r.film_transparent=True; r.image_settings.color_mode='RGBA'
    if what=='look':
        random.seed(3)
        for n,i in KN_: v=.5+random.uniform(-.25,.25); knob(PX(i),YK,v); ring(i,amber,v)
        for i in range(4): key_at(i,i==0,False)
    lights(); b=[float(q) for q in sys.argv[5:9]] if len(sys.argv)>5 else [0,590,1500,370]; x,y,w,h=b; r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x/1500; r.border_max_x=(x+w)/1500; r.border_min_y=1-(y+h)/960; r.border_max_y=1-y/960
    go(f'{out}/{sys.argv[9] if len(sys.argv)>9 else what}.png',spp)
elif what=='knob':
    catch(); e=knob(750,480); lights(); camera(.07,-.07,1.40,1.40,190); n=96
    for k in (range(n) if len(sys.argv)<6 else map(int,sys.argv[5:])): e.rotation_euler[2]=math.radians(135-270*k/(n-1)); go(f'{out}/knob{k:02d}.png',spp)
elif what=='key':
    catch(); E=[(i,on,key_at(i,on)) for i in range(4) for on in(0,1)]; lights(); camera(.07,-.07,1.50,1.50,190)
    for i,on,e in E:
        for j,o2,q in E:
            for c in q.children: c.hide_render=(j,o2)!=(i,on)
        go(f'{out}/key{i}{on}.png',spp)
