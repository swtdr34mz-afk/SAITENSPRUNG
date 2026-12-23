"""The front (1 unit = 100 panel units; 15 x 9.6): cheeks and deck of flamed maple under old violin varnish, purfling, a rail of ebony, brass and mother of pearl.
   python3 front.py OUTDIR PERCENT SAMPLES panel|knob|key|look"""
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
alu=brushed('alu',(.62,.62,.64),.26); chrome=mat('chrome',(.80,.50,.20),.17,1,rvar=.05); black=mat('black',(.17,.165,.16),.30,1,rvar=.04); gap=mat('gap',(.002,.002,.003),.8)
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
    """turned grenadilla between silver rings, like the joint of an oboe; a line of mother of pearl"""
    q=U(x,y) if par is None else (0,0); e=bpy.data.objects.new('k',None); C.sc.collection.objects.link(e); e.location=(*q,.0); k=KN
    fl=lambda t,h:(.013*max(0,math.cos(2*math.pi*t*44))**1.3 if .05<h<.13 else 0)
    link(lathe([(k*1.02,.0),(k*1.04,.03),(k*1.04,.045),(k*1.05,.055),(k*1.05,.125),(k*1.03,.145),(k*.98,.155),(k*.9,.155)],chrome,440,flute=fl),'b',None,(0,0,0),par=e)
    link(lathe([(k*.95,.15),(k*.93,.18),(k*.885,.26),(k*.875,.34),(k*.89,.40),(k*.90,.43)],grenk,128),'b',None,(0,0,0),par=e)
    link(lathe([(k*.90,.42),(k*.935,.425),(k*.95,.445),(k*.94,.470),(k*.90,.485),(k*.855,.482),(k*.845,.465)],edge,160),'e',None,(0,0,0),par=e)
    link(lathe([(k*.85,.46),(k*.80,.470),(k*.6,.482),(k*.3,.489),(.004,.491)],grenk,128),'f',None,(0,0,0),par=e)
    link(lathe([(k*.225,.480),(k*.225,.497),(k*.212,.503),(k*.200,.499),(k*.198,.488)],edge,96),'e',None,(0,0,0),par=e); link(lathe([(k*.198,.488),(k*.185,.497),(k*.10,.503),(.003,.504)],pearlm,64),'pp',None,(0,0,0),par=e)
    wh=mat('wh',(.92,.91,.86),.25,rvar=0,emit=(.92,.90,.84),es=.30,coat=.5); box(0,k*.545,.486,.042,k*.50,.014,wh,.004,par=e)
    e.rotation_euler[2]=math.radians(135-270*v); return e
# ---- the layout (panel units), shared with src/PluginEditor.cpp
YK=818; PX=lambda i:round(82+1336/13*(i+.5))
KEYS=['ARCO','SPICCATO','TREMOLO','PIZZICATO']                      # four strokes, each with its sign from the score
KN_=[('BITE',4),('HAIR',5),('PLACE',6),('VIBRATO',7),('SLIDE',8),('PLAYERS',9),('SLOPPY',10),('HALL',11),('VOLUME',12)]
def ticks(x,y,n=11,m=silver):
    for k in range(n):
        a=math.radians(225-270*k/(n-1)); q=U(x,y); L=.040 if k in (0,n//2,n-1) else .022; r=KN*1.135+L/2
        box(q[0]+r*math.cos(a),q[1]+r*math.sin(a),.002,L,.013,.004,m,0,(0,0,a))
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
def panel():
    for sx in (-1,1): box(sx*(W/2-.16),0,-.1,.40,H+.2,.72,maple,.09)
    x0,x1=34,1466
    slab(prect(x0,6,x1-x0,630,.10),[prect(50,44,1400,576,.13)],-.3,.20,gren,.05)
    slab(prect(41,35,1418,594,.20),[prect(51,45,1398,574,.12)],.10,.24,gold,.035); slab(prect(46,40,1408,584,.16),[prect(51,45,1398,574,.12)],.12,.30,chrome,.022)
    slab(prect(x0,636,x1-x0,60,.03),[],-.2,.02,gap,.01); q=U(750,657)
    me=bpy.data.meshes.new('v'); bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=400,y_segments=20,size=1)
    for v in bm.verts: xx,yy=v.co.x*7.14,v.co.y*.32; v.co=Vector((xx,yy+q[1]+.0,.045+.008*math.sin(xx*3.1)*math.sin(yy*9+xx)))
    bm.to_mesh(me); bm.free(); link(me,'velvet',velvet,smooth=True)
    for x,w in ((192,2.60),(1290,3.22)):
        q=U(x,661); slab(rr(*q,w,.48,.09),[rr(*q,w-.18,.32,.05)],.05,.19,chrome,.025); box(q[0],q[1],.06,w-.14,.36,.05,gap,0)
    text('Saitensprung',741,659,.13,.62,'Yellowtail-Regular',gold,ext=.020,bev=.009)
    slab(prect(x0,692,x1-x0,262,.10),[],-.2,.0,gren,.03)
    a=U(47,705); b=U(1453,941)      # an inlaid line of brass
    for q,w_,m_ in((.0,.030,gap),(.031,.030,bone),(.062,.030,gap)):        # purfling, as along the edge of a violin
        xl,xr,yt,yb=a[0]+.10+q,b[0]-.10-q,a[1]-.10-q,b[1]+.10+q; slab(rr((xl+xr)/2,(yt+yb)/2,xr-xl,yt-yb,.16-q),[rr((xl+xr)/2,(yt+yb)/2,xr-xl-2*w_,yt-yb-2*w_,.13-q)],-.01,.004,m_,.001)
    def line(xa,xb,y): a=U(xa,y); b=U(xb,y); box((a[0]+b[0])/2,a[1],.002,b[0]-a[0],.012,.004,dim,0)
    def head(tx,i,j):
        xa,xb,y=PX(i)-40,PX(j)+40,738; w=len(tx)*5.7+13; m=(xa+xb)/2; text(tx,m,y,.004,.185,'Barlow-SemiBold',silver,sp=1.35)
        if m-w-6>xa+14: (line(xa,m-w-6,y), line(m+w+6,xb,y))
    for t,i,j in (('STROKE',0,3),('BOW',4,6),('LEFT HAND',7,8),('SECTION',9,10),('ROOM',11,12)): head(t,i,j)
    for n,i in KN_: ticks(PX(i),YK); text(n,PX(i),YK+78,.004,.185,'Barlow-Bold',silver,sp=1.04)
    for i in range(4): text(KEYS[i],PX(i),YK+78,.004,.185,'Barlow-Bold',silver,sp=1.04); q=U(PX(i),YK); link(lathe([(SR*.98,.0),(SR*.90,-.001),(.001,-.002)],gap,64),'hole',None,(*q,.004))
def lights():
    world((.10,.095,.09),.35); room=set(bpy.data.objects)
    area((-7,7,8),(0,0,0),5,2.4,700,(1,.94,.86)); area((8,5,5),(2,-1,0),3,6,40,(1,.92,.84)); area((-13,-3,3),(0,-2,0),3,8,300,(1,.88,.74)); area((0,-13,4),(0,-2,0),14,2,170,(1,.80,.60)); o=area((-3,-1,14),(-1,-1.5,0),10,6,300,(1,.93,.85)); o.visible_glossy=False
    # the turned caps mirror nothing but their own two lamps
    c=bpy.data.collections.new('room')
    for o in C.sc.objects:
        if o.type in('MESH','FONT','CURVE') and not any(m and m.name.split('.')[0]=='none' for m in o.data.materials): c.objects.link(o)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o not in room: o.light_linking.receiver_collection=c
    def only(names,ls):
        c=bpy.data.collections.new('x')
        for o in C.sc.objects:
            if getattr(o.data,'materials',None) and any(m and m.name.split('.')[0] in names for m in o.data.materials): c.objects.link(o)
        for l in ls:     # an empty collection would mean: everything
            if len(c.objects): l.light_linking.receiver_collection=c
            else: bpy.data.objects.remove(l)
    only(('chrome','wash','edge','gold'),(area((0,0,16),(0,0,0),16,12,85,(1,.95,.90)),area((-5,3,13),(-3,1,0),5,2,170,(1,.95,.88)),area((-6,7,11),(0,0,0),7,3,430,(1,.95,.88)),area((7,-5,10),(0,0,0),4,5,190,(1,.82,.62)),area((1,2,15),(0,0,0),9,5,90,(1,.96,.92)),area((-12,3,2.5),(0,0,0),4,8,600,(1,.93,.84)),area((12,-6,2.5),(0,0,0),4,8,200,(1,.80,.60)),area((0,-12,3),(0,0,0),14,3,170,(1,.90,.80)),area((0,13,4),(0,0,0),14,2,240,(1,.95,.90))))
    g=float(os.environ.get('CAP','1'))
    only(('none',),(area((-4.2,5.6,14),(0,0,0),1.6,1.2,190*g,(1,.95,.88)),area((4.6,-5.2,14),(0,0,0),1.2,1.4,95*g,(1,.84,.66)),area((0,0,16),(0,0,0),12,12,56*g,(1,.96,.92))))
    only(('black',),(area((-3,4,12),(0,0,0),9,5,260,(1,.94,.86)),area((9,-7,7),(4,-2,0),5,5,120,(1,.88,.74))))
    only(('gren',),(area((-6.5,-1.2,13),(-4.2,-2.4,0),5,3.2,34,(1,.93,.84)),area((3,-6,17),(2,-3,0),13,6,26,(1,.90,.80)),area((7.5,-2,13),(6,-3.4,0),3,3,14,(.80,.88,1))))
    only(('velvet','pearlm','bone'),(area((-3,6,11),(-1,-.6,0),12,2.5,150,(1,.94,.86)),))
    only(('grenk',),(area((-3.2,4.2,14),(0,0,0),5,3,330,(1,.94,.86)),area((8,-4,9),(0,0,0),3,5,90,(1,.86,.70))))
C.sc.view_settings.exposure=.35
def camera(x,y,w,h,ppu):
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=max(w,h); o=bpy.data.objects.new('c',c); C.sc.collection.objects.link(o); C.sc.camera=o; o.location=(x,y,20); r=C.sc.render; r.resolution_x=round(w*ppu); r.resolution_y=round(h*ppu); r.resolution_percentage=pct
def catch():
    o=box(0,0,-.05,30,30,.1,gren,0); o.is_shadow_catcher=True; C.sc.render.film_transparent=True; C.sc.render.image_settings.color_mode='RGBA'
def key_at(i,on,flat=True):
    e=bpy.data.objects.new('s',None); C.sc.collection.objects.link(e); q=U(PX(i),YK) if not flat else (0,0); e.location=(*q,0); key(i,on,e); e.rotation_euler[2]=math.radians((1.2,-1.0,.6,-1.4)[i]); return e
if what in('panel','look'):
    panel(); camera(0,0,W,H,200)
    if what=='look':
        random.seed(3)
        for n,i in KN_: knob(PX(i),YK,.5+random.uniform(-.25,.25))
        for i in range(4): key_at(i,i==0,False)
    box(0,0,-1,40,40,.1,gap,0); lights(); r=C.sc.render
    if len(sys.argv)>5: x,y,w,h=map(float,sys.argv[5:9]); r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x/1500; r.border_max_x=(x+w)/1500; r.border_min_y=1-(y+h)/960; r.border_max_y=1-y/960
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
