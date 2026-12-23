"""The window (14 x 5.76): four instruments at night before a velvet curtain.
   python3 scene.py OUTDIR PERCENT SAMPLES night|glow0..3|bow0..3 [x y w h name]
   night: the lamp; glowN: only the light out of instrument N; bowN: its bow alone, with alpha"""
import sys, os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import common as C; from common import *
import numpy as np, shape
out=sys.argv[1]; pct=int(sys.argv[2]); spp=int(sys.argv[3]); what=sys.argv[4]; W,H=14.0,5.76; s=C.reset(4); GL=int(what[-1]) if what.startswith('glow') else -1; BW=int(what[-1]) if what.startswith('bow') else -1; RS=int(what[-1]) if what.startswith('rest') else -1      # restN: the bow of instrument N on its hook
# name, centre x, foot y, scale (units per violin-mm), slope, varnish light/dark, seed, wear
INS=[('bass',-4.62,-3.30,.0198,1,((.190,.050,.011),(.042,.009,.003)),3,1.1,-1.2),
     ('cello',-.62,-2.78,.0156,0,((.330,.062,.010),(.080,.009,.003)),7,1.0,.9),
     ('viola',2.95,-2.58,.0126,0,((.430,.140,.020),(.120,.026,.006)),12,.9,-.8),
     ('violin',5.62,-2.50,.0111,0,((.390,.070,.011),(.100,.010,.0035)),21,1.1,1.0)]
TILT=math.radians(-15)       # they lean back a little, so that the bridges show their faces
ebony=mat('ebony',(.010,.008,.007),.30,0,.06,90,.08,coat=.25,stretch=(1,.06,1)); steel=mat('steel',(.62,.60,.57),.22,1,rvar=0); wound=mat('wound',(.55,.50,.44),.30,1,rvar=0); brass=mat('brass',(.88,.58,.24),.17,1,.02); 
bridgewood=wood('bridgew',(.42,.24,.095),(.60,.38,.17),.45,.05,0,3); gut=mat('gut',(.02,.015,.012),.5); hair=mat('hair',(.62,.55,.42),.42,0,.5,300,.05,stretch=(.02,8,1),sheen=.4); pern=wood('pern',(.100,.022,.006),(.24,.062,.015),.20,.8,0,3); pearl=mat('pearl',(.80,.78,.74),.14,0,.05,20,coat=1); silver=mat('silver',(.80,.79,.77),.18,1,.02)
dark=mat('dark',(.004,.002,.001),.9); glow=mat('glowm',(0,0,0),1,0,rvar=0,emit=(1,.40,.085),es=1); nt_=glow.node_tree; b_=nt_.nodes['Principled BSDF']; tc_=nt_.nodes.new('ShaderNodeTexCoord'); mp_=nt_.nodes.new('ShaderNodeMapping'); mp_.inputs['Location'].default_value=(0,-160/75,0); mp_.inputs['Scale'].default_value=(1/110,1/75,0); g_=nt_.nodes.new('ShaderNodeTexGradient'); g_.gradient_type='SPHERICAL'; nt_.links.new(tc_.outputs['Object'],mp_.inputs[0]); nt_.links.new(mp_.outputs[0],g_.inputs[0]); q_=nt_.nodes.new('ShaderNodeMapRange'); q_.inputs[3].default_value=.7; q_.inputs[4].default_value=6.5; nt_.links.new(g_.outputs['Fac'],q_.inputs['Value']); nt_.links.new(q_.outputs[0],b_.inputs['Emission Strength'])

def curtain():
    """heavy velvet, hung in uneven folds"""
    g=np.random.default_rng(3); nx,ny=1500,60; xs=np.linspace(-11,11,nx); f=np.cumsum(np.interp(xs,np.linspace(-9.5,9.5,46),g.uniform(.55,1.5,46)))*(19/nx)*2*math.pi/.80; bm=bmesh.new(); V=[]
    for j in range(ny):
        y=-5+10.5*j/(ny-1); k=.8+.2*j/ny; z=-5.6+.75*k*np.abs(np.sin(f/2+.10*math.sin(y*1.1)))**.8*np.interp(xs,np.linspace(-9.5,9.5,30),g.uniform(.55,1.15,30) if j==0 else AMP); 
        if j==0: AMP=g.uniform(.6,1.2,30)
        V.append([bm.verts.new((x+.03*math.sin(y*1.7+x),y,zz)) for x,zz in zip(xs,z)])
    for a,b in zip(V,V[1:]):
        for i in range(nx-1): bm.faces.new((a[i],a[i+1],b[i+1],b[i]))
    me=bpy.data.meshes.new('cur'); bm.to_mesh(me); bm.free(); m=mat('curtain',(.0028,.020,.030),.92,0,.25,240,rvar=.02,sheen=.9); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Sheen Tint'].default_value=(.10,.50,.70,1); b.inputs['Sheen Roughness'].default_value=.38; o=link(me,'curtain',m,smooth=True)
def img(nt,p,data=False):
    n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(p); n.extension='CLIP'; n.interpolation='Cubic'
    if data: n.image.colorspace_settings.name='Non-Color'
    return n
def strip(P,name,m,par,w):       # a tube along points
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); sp.points.add(len(P)-1)
    for p,q in zip(sp.points,P): p.co=(*q,1)
    cu.bevel_depth=w; cu.bevel_resolution=3; cu.use_fill_caps=True; o=bpy.data.objects.new(name,cu); C.sc.collection.objects.link(o); cu.materials.append(m); o.parent=par; return o
def loft(rows,m,par,smooth=True,cap=True):
    bm=bmesh.new(); R=[[bm.verts.new(p) for p in r] for r in rows]; n=len(rows[0])
    for a,b in zip(R,R[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    if cap: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('lo'); bm.to_mesh(me); bm.free(); o=link(me,'lo',m,smooth=smooth,par=par)
    try: me.set_sharp_from_angle(angle=math.radians(38))
    except Exception: pass
    return o
TMP=os.environ.get('SHAPES','/tmp/shapes'); os.makedirs(TMP,exist_ok=True); BRY=161.5
def instrument(i):
    name,cx,foot,k,slope,tone,seed,wear,lean=INS[i]; f=f'{TMP}/{name}'; big=i==0; b=shape.Body(8 if i==0 else 7,slope,seed,tone,18 if big else 17,wear); 
    b.files(f); e=bpy.data.objects.new(name,None); C.sc.collection.objects.link(e); e.location=(cx,foot,-.9+.10*i); e.rotation_euler=(TILT,0,math.radians(lean)); e.scale=(k,k,k)
    zz=lambda x,y: float(b.z[int(np.clip((y-b.y0)*b.px,0,b.H-1)),int(np.clip((x-b.x0)*b.px,0,b.W-1))])
    # the belly
    st=max(1,int(b.px*.9)); Z=b.z[::st,::st]; ny,nx=Z.shape; bm=bmesh.new(); uv=bm.loops.layers.uv.new('u'); V=[[bm.verts.new((b.x0+c*st/b.px,b.y0+r*st/b.px,Z[r,c])) for c in range(nx)] for r in range(ny)]; M=b.m[::st,::st]>0
    from scipy.ndimage import binary_dilation; M=binary_dilation(M,iterations=2)
    for r in range(ny-1):
        for c in range(nx-1):
            if not(M[r,c] or M[r+1,c+1]): continue
            fc=bm.faces.new((V[r][c],V[r][c+1],V[r+1][c+1],V[r+1][c]))
            for l,(rr_,cc) in zip(fc.loops,((r,c),(r,c+1),(r+1,c+1),(r+1,c))): l[uv].uv=(cc*st/b.W,rr_*st/b.H)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); me=bpy.data.meshes.new('belly'); bm.to_mesh(me); bm.free()
    m=mat('var'+name,(1,1,1),.25,0,rvar=0,coat=.55); nt=m.node_tree; B=nt.nodes['Principled BSDF']; L=nt.links.new; B.inputs['Coat Roughness'].default_value=.10; B.inputs['Coat Tint'].default_value=(1,.80,.55,1); B.inputs['Specular IOR Level'].default_value=.35; B.inputs['Subsurface Weight'].default_value=0
    a=img(nt,f+'_c.png'); L(a.outputs[0],B.inputs['Base Color']); r_=img(nt,f+'_r.png',1); L(r_.outputs[0],B.inputs['Roughness']); a=img(nt,f+'_a.png',1); L(a.outputs[0],B.inputs['Alpha']); bb=img(nt,f+'_b.png',1); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.22; bp.inputs['Distance'].default_value=.6*k; L(bb.outputs[0],bp.inputs['Height']); L(bp.outputs[0],B.inputs['Normal'])
    link(me,'belly',m,smooth=True,par=e)
    # its rounded edge, the ribs, and the dark inside
    O=b.O; edge=mat('edge'+name,tuple(np.array(tone[1])*.8+np.array(tone[0])*.25),.24,0,.05,3,.05,coat=.7); strip([(x,y,-1.2) for x,y in np.vstack([O,O[:1]])*[1,1]],'rim',edge,e,1.55)
    c=O.mean(0); ins=O+(c-O)/np.linalg.norm(c-O,axis=1)[:,None]*3.2; dp=60 if not big else 74
    rib=mat('rib'+name,tuple(np.array(tone[1])*.75),.25,0,.1,8,.08,coat=.6,stretch=(1,1,.1)); n=len(ins); bm=bmesh.new(); A=[[bm.verts.new((x,y,z)) for x,y in ins] for z in (-1,-dp*.72)]
    for q in range(n): bm.faces.new((A[0][q],A[0][(q+1)%n],A[1][(q+1)%n],A[1][q]))
    me=bpy.data.meshes.new('rib'); bm.to_mesh(me); bm.free(); link(me,'rib',rib,smooth=True,par=e)
    bm=bmesh.new(); bm.faces.new([bm.verts.new((x,y,-26)) for x,y in ins]); me=bpy.data.meshes.new('back'); bm.to_mesh(me); bm.free(); link(me,'back',glow if GL==i else dark,par=e)
    # bridge: carved maple between the f-holes
    zt=zz(0,BRY); bh=31 if not big else 36; pts=[(-20.5,0),(-20.5,2.6),(-15,4.2),(-13.6,8.5),(-16.5,12.0),(-18.6,14.8),(-17.4,18.0),(-19.4,21.5),(-18.2,bh-4.6),(-9,bh-.9),(0,bh),(9,bh-.9),(18.2,bh-4.6),(19.4,21.5),(17.4,18.0),(18.6,14.8),(16.5,12.0),(13.6,8.5),(15,4.2),(20.5,2.6),(20.5,0),(9.5,0),(8.5,3.6),(4,6.2),(0,6.9),(-4,6.2),(-8.5,3.6),(-9.5,0)]
    P=shape.cat(pts,5); hole=lambda x,y,rx,ry: [(x+rx*math.cos(t),y+ry*math.sin(t)) for t in np.linspace(0,2*math.pi,22,endpoint=False)]
    heart=[(3.4*math.sin(t)**3*1.0,17.2+.24*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in np.linspace(0,2*math.pi,36,endpoint=False)]
    cu=bpy.data.curves.new('br','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
    for ps in (P,heart,hole(-11.5,15.0,3.0,2.3),hole(11.5,15.0,3.0,2.3)):
        sp=cu.splines.new('POLY'); sp.points.add(len(ps)-1); sp.use_cyclic_u=True
        for p,q in zip(sp.points,ps): p.co=(q[0],q[1],0,1)
    cu.extrude=1.3; cu.bevel_depth=.35; cu.bevel_resolution=2; o=bpy.data.objects.new('br',cu); C.sc.collection.objects.link(o); cu.materials.append(bridgewood); o.parent=e; o.location=(0,BRY,zt-.8); o.rotation_euler=(math.radians(90-4),0,0)
    top=lambda x: zt-.8+bh-.9-(x/18.)**2*4.2
    # fingerboard, tailpiece, strings, saddle, button
    top_y=402 if big else 356; y0,y1=(238,640) if not big else (250,640); rows=[]
    for q in range(2):
        t=q; y=y0+(y1-y0)*t; w=(21.2-9.*t); z=zz(0,y0)+17.5-.0*t+(0 if not t else 6); r=[]
        for a in np.linspace(0,math.pi,17): r.append((-w*math.cos(a),y,z+5.5*math.sin(a)**.9))
        r+= [(w,y,z-4.5),(-w,y,z-4.5)]; rows.append(r)
    loft(rows,ebony,e); rows=[]; nk=mat('neck'+name,tuple(np.array(tone[0])*.7),.35,0,.1,8,coat=.4); 
    for y,w,d in((top_y-14,17,26),(top_y+12,15,18),(top_y+30,12.5,16),(y1,11,15)): z=zz(0,y0)+13+(y-y0)/(y1-y0)*6; rows.append([(w*math.cos(a),y,z+d*(-abs(math.sin(a)))) for a in np.linspace(0,math.pi,15)])
    loft(rows,nk,e)
    rows=[]; TY=[(12,8.5,9),(40,11,10.5),(75,14.5,12),(104,19.5,13),(112,21.5,13),(116,21,12)]
    for y,w,h in TY: z=zz(0,y)*.55+15+(y/116)*5; rows.append([(-w*math.cos(a),y,z+h*.52*math.sin(a)**.8) for a in np.linspace(0,math.pi,17)]+[(w*.96,y,z-2.6),(-w*.96,y,z-2.6)])
    loft(rows,ebony,e); zt2=zz(0,112)*.55+15+5; box(0,107,zt2+5.9,37,1.5,1.6,pearl if i!=0 else ebony,.4,par=e)
    for q in(-1,1): strip([(q*5,14,zz(0,14)*.55+16),(q*5,3,8),(q*3,-1.5,-3)],'gutx',gut,e,1.4)
    link(lathe([(5.5,0),(6.5,2),(6.5,6),(3.8,9.5),(.01,10)],ebony,40),'btn',None,(0,-1,-14),(math.radians(90),0,0),par=e)
    for q in range(4):
        x=-16.4+q*10.95; xt=x*.92; r=[.95,.80,.62,.42][q]*(1.25 if big else 1.); xe=-7.6+q*5.1; m_=steel if q==3 or i==3 and q==3 else wound
        strip([(xt,108,zt2+6.6),(x*1.0,BRY-.5,top(x)+.9),(x+(xe-x)*.42,BRY+(y1-BRY)*.42,top(x)*.58+.42*(zz(0,y0)+17.5+6+9)),(xe,y1,zz(0,y0)+17.5+6+8.4)],'str',m_,e,r)
        if i>0 or 1: link(lathe([(1.9,0),(2.3,.8),(2.3,2.2),(1.6,2.8),(.01,3)],silver if i else brass,24),'tun',None,(xt,99,zt2+5.2),(0,0,0),par=e)
    if GL==i:     # light leaves through the f-holes and lies on the wood around
        for sg in(-1,1):
            l=bpy.data.lights.new('p','POINT'); l.energy=20*(k/.0156)**2; l.color=(1,.50,.14); l.shadow_soft_size=.05; o=bpy.data.objects.new('p',l); C.sc.collection.objects.link(o); o.parent=e; o.visible_glossy=False; o.location=(sg*39,160,24)
        l=bpy.data.lights.new('p','POINT'); l.energy=60*(k/.0156)**2; l.color=(1,.42,.10); l.shadow_soft_size=.3; o=bpy.data.objects.new('p',l); C.sc.collection.objects.link(o); o.parent=e; o.visible_glossy=False; o.location=(0,180,-95)
    return e
def bow(par,L=520,cx=0,y=205,z=None,flip=1,vert=None,k=1):
    """stick with its camber, ribbon of hair, ebony frog with a pearl eye, silver winding"""
    e=bpy.data.objects.new('bow',None); C.sc.collection.objects.link(e); e.parent=par; X=np.linspace(-L/2,L/2,40); cam=lambda x: 13.5-7.5*(1-(2*x/L)**2)
    strip([(x,0,cam(x)) for x in X],'stick',pern,e,2.35)
    box(0,0,0,L*.955,8.2,.55,hair,.12,par=e)
    rows=[[(L/2-2+q,w*.5*sx,z_) for sx,z_ in((-1,-1.),(1,-1.),(.75,zt_),(-.75,zt_))] for q,w,zt_ in((-7,5,12.5),(-1,7,13.5),(4,8,14.),(7,6,9))]; loft(rows,pern,e,False); box(L/2+1.5,0,-1.4,13,8.4,.9,pearl,.2,par=e)
    x0=-L/2+4; box(x0+13,0,6.0,34,9.4,12.5,ebony,1.6,par=e); link(lathe([(3.2,0),(3.2,.4),(2.3,.6),(2.2,.3),(.01,.35)],pearl,32),'eye',None,(x0+14,-4.7,6.2),(math.radians(90),0,0),par=e); box(x0+30,0,1.0,6,9.8,4.0,silver,.7,par=e)
    link(lathe([(2.9,0),(3.2,1),(3.2,9),(2.6,11),(.01,11.4)],silver,32),'but',None,(x0-4,0,cam(-L/2)),(0,math.radians(-90),0),par=e); link(lathe([(2.95,0),(2.95,26)],silver,32),'wind',None,(x0+34,0,cam(-L/2+50)+.4),(0,math.radians(90),0),par=e)
    return e
curtain()
E=[instrument(i) for i in range(4)] 
floor=box(0,-3.62,-1.2,20,.5,5.5,wood('floor',(.010,.0045,.002),(.045,.019,.007),.16,.7,0,.7),.02)
R=[dict(y=205+0,L=560) for _ in range(4)]
def resting(only=None):      # the bows hang between the instruments, frog up
    for q,(x,yy,k,r) in enumerate(((-2.36,.55,.0112,.5),(1.42,.62,.0104,-1.2),(4.47,.72,.0100,.3),(7.06,.80,.0098,.2))):
        if only is not None and q!=only: continue
        p=bpy.data.objects.new('h',None); C.sc.collection.objects.link(p); p.location=(x,yy,-1.75); p.scale=(k,k,k); p.rotation_euler=(0,0,math.radians(-90+r)); b=bow(p); b.rotation_euler=(math.radians(62),0,0)
if BW>=0 or RS>=0:
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE'): o.is_holdout=False; o.visible_camera=False; o.hide_render=True
    if RS>=0: resting(RS)
    else: b=bow(E[BW],(290,362,446,506)[BW])
    if BW>=0: b.location=(0,(206,206,205,204)[BW],55); b.rotation_euler=(math.radians(18),0,math.radians(0))
def lights():
    world((.05,.07,.10),.20 if GL<0 else 0)
    if GL>=0: return
    area((-7.5,7.5,7),(-1.0,-.6,-1),1.5,2.0,600,(1,.76,.48)); area((4.0,8.5,5),(4.2,-.4,-1.2),1.0,1.3,380,(1,.78,.52))        # the lamps above
    area((10,2.5,3),(5,0,-2),1.0,7,190,(.50,.72,1)); area((-11,0,1.5),(-4,-.5,-2),1.0,7,210,(.48,.70,1))                                 # night from both sides
    area((0,8,-2.6),(0,0,-5.4),18,1.0,330,(.55,.85,1)); area((-3,-3,-3.4),(-3,1,-5.5),12,1,60,(1,.62,.30),False)                         # the curtain
    area((1,1,14),(.5,-.5,0),12,6,40,(1,.84,.66),False)
lights()
c=bpy.data.cameras.new('c'); c.lens=85; c.sensor_width=36; o=bpy.data.objects.new('c',c); C.sc.collection.objects.link(o); C.sc.camera=o; dist=14.0/36*85+0; CY=-7.0; o.location=(0,CY,dist-.6); c.shift_y=-CY/14.0; r=C.sc.render; r.resolution_x=2800; r.resolution_y=1152; r.resolution_percentage=pct
if what=='map':      # where things are in the picture (window units)
    import json; from bpy_extras.object_utils import world_to_camera_view as wv; bpy.context.view_layer.update(); o_={}
    for i,e in enumerate(E):
        f=lambda x,y,z: (lambda v:[round(v.x*1400,1),round((1-v.y)*576,1)])(wv(C.sc,C.sc.camera,e.matrix_world@Vector((x,y,z)))); o_[INS[i][0]]=dict(bridge=f(0,BRY,48),board=f(0,238 if i else 250,42),tail=f(0,112,34),bow=f(0,206,55),w=f(18,BRY,46)[0]-f(-18,BRY,46)[0],holes=[f(-39,160,16),f(39,160,16)],unit=(f(100,206,55)[0]-f(0,206,55)[0])/100)
    json.dump(o_,open(out+'/scene.json','w')); print(o_); sys.exit()
r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; C.sc.view_settings.view_transform='Raw'; C.sc.view_settings.look='None'
if BW>=0 or RS>=0: r.film_transparent=True; r.image_settings.color_mode='RGBA'
else: r.image_settings.color_mode='RGB'
if what=='night' and 0: pass
nm=what
if len(sys.argv)>5: x,y,w,h=map(float,sys.argv[5:9]); nm=sys.argv[9]; r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x/1400; r.border_max_x=(x+w)/1400; r.border_min_y=1-(y+h)/576; r.border_max_y=1-y/576
C.sc.cycles.max_bounces=5; C.sc.cycles.transparent_max_bounces=12; go(f'{out}/{nm}.exr',spp)
