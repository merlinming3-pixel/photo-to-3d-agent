import bpy,math,numpy as np; from lib import *; import bld
def leafmat(n,a,b,c,rough=.45,tr=.3):
    M=M_(n,rough,spec=.35).col(a); vc=M.N.new('ShaderNodeVertexColor'); vc.layer_name='R'; q=sep(M,vc.outputs[0]); M.mix(q[0],b,1.); M.mix(M.rng(q[1],.7,1),c,.8); oi=M.N.new('ShaderNodeObjectInfo'); M.mix(oi.outputs['Random'],b,.25); return M.done(tr)
class Buf:
    def __init__(s): s.v=[];s.f=[];s.c=[];s.mi=[]
    def quad(s,P,col,mi=0): k=len(s.v); s.v+=[tuple(p) for p in P]; s.c+=[col]*len(P); s.f.append(tuple(range(k,k+len(P)))); s.mi.append(mi)
    def tube(s,pts,rs,n,cols,mi=0):
        k=len(s.v); pts=[Vector(p) for p in pts]
        for i,p in enumerate(pts):
            d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); x=d.cross(Vector((.13,.97,.2))).normalized(); y=d.cross(x)
            for j in range(n): a=2*math.pi*j/n; s.v.append(tuple(p+(x*math.cos(a)+y*math.sin(a))*rs[i])); s.c.append(cols[i])
        for i in range(len(pts)-1):
            for j in range(n): s.f.append((k+i*n+j,k+i*n+(j+1)%n,k+(i+1)*n+(j+1)%n,k+(i+1)*n+j)); s.mi.append(mi)
    def make(s,n,ms):
        me=bpy.data.meshes.new(n); me.from_pydata(s.v,[],s.f); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index',s.mi); me.shade_smooth(); me.color_attributes.new('R','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.array(s.c)[:,:3],np.ones(len(s.c))].astype(np.float32).ravel()); return me
def palm(h,lean,r0,ms,nl=60,skirt=46,sz=1.):
    B=Buf(); n=int(h*5); pts=[(lean*(t**1.7)*h*.09+.05*math.sin(t*9+h),.05*math.sin(t*7+2*h),h*t) for t in np.linspace(0,1,n)]; rs=[r0*(1+.75*math.exp(-i/3.2)-.30*(i/n))*(1+.014*(-1)**i+rng.normal(0,.012)) for i in range(n)]; B.tube(pts,rs,16,[(rng.random(),0,0)]*n,1); top=Vector(pts[-1])
    def fan(el,az,pet,R,dead):
        d=Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el))); sd=Vector((-math.sin(az),math.cos(az),0)); up=sd.cross(d)*-1; up=d.cross(sd)*-1 if up.z<0 else up; p=[]; droop=.10 if not dead else .0; q=top+(Vector((0,0,rng.uniform(-.25,.3))) if not dead else Vector((0,0,-abs(rng.normal(.1,.55)))))
        for t in np.linspace(0,1,5): p.append(q+d*pet*t+Vector((0,0,-droop*pet*t*t)))
        c0=(rng.random(),1. if dead else rng.random()*.6,0); B.tube(p,[.030,.026,.022,.018,.014],4,[c0]*5,0 if not dead else 2); tip=p[-1]; ax=(p[-1]-p[-2]).normalized(); un=up
        N_=26; spread=math.radians(128 if not dead else 55)
        for i in range(N_):
            a=(i/(N_-1)*2-1)*spread; L=R*(1-.28*abs(i/(N_-1)*2-1)**2)*rng.uniform(.9,1.06); dr=(ax*math.cos(a)+sd*math.sin(a)).normalized(); w=R*spread/N_*.98; nn=dr.cross(un).normalized(); sw=Vector((0,0,-1)); fold=un*(.05*R*(1-abs(a)/spread)); k=(np.clip(c0[0]+rng.normal(0,.15),0,1),c0[1],0); pr=None
            for t,ww in((.0,.10),(.30,.62),(.48,.74),(.75,.40),(1.,.03)):
                dd=.0 if t<.45 else (t-.45)**1.5*L*(1.0 if not dead else .3)*rng.uniform(.7,1.3); c=tip+dr*L*t+fold*math.sin(t*2)+sw*dd; e=(c-nn*w*ww/2,c+nn*w*ww/2)
                if pr: B.quad((pr[0],pr[1],e[1],e[0]),k,0 if not dead else 2)
                pr=e
    for i in range(int(rng.integers(90,150))):                  # 叶柄残桩
        t=1-abs(rng.normal(0,.075))-.004; k=max(0,min(n-1,int(t*(n-1)))); c=Vector(pts[k]); a=rng.uniform(0,6.28); d=Vector((math.cos(a),math.sin(a),0)); sd=Vector((-d.y,d.x,0)); b=c+d*rs[k]*.8; e=c+d*(rs[k]+rng.uniform(.06,.17))+Vector((0,0,rng.uniform(.12,.30))); w=.045; col=(rng.random(),1,0); B.quad((b-sd*w,b+sd*w,e+sd*w*.6,e-sd*w*.6),col,2); B.quad((b-sd*w-Vector((0,0,.07)),b+sd*w-Vector((0,0,.07)),e+sd*w*.6,e-sd*w*.6),col,2)
    for i in range(nl): u=(i+.5)/nl; el=math.radians(86-136*u**.9+rng.normal(0,8)); fan(el,i*2.39996+rng.normal(0,.15),sz*rng.uniform(1.05,1.65),sz*rng.uniform(1.0,1.28),False)
    for i in range(skirt): fan(math.radians(rng.uniform(-86,-60)),rng.uniform(0,6.28),sz*rng.uniform(.35,.8),sz*rng.uniform(.6,.85),True)
    return B.make('Palm',ms)
def bush(R,H,n,ms,fl=0,box_=None,ls=.075):
    B=Buf()
    for i in range(n):
        if box_: 
            X,Y,Z=box_; f=rng.integers(3); p=np.array([rng.uniform(-X,X),rng.uniform(-Y,Y),rng.uniform(.02,Z)]); 
            if f==0: p[2]=Z-abs(rng.normal(0,.035))
            elif f==1: p[1]=(-1)**rng.integers(2)*(Y-abs(rng.normal(0,.035)))
            else: p[0]=(-1)**rng.integers(2)*(X-abs(rng.normal(0,.035)))
            d=np.array([0,0,1.])
        else:
            d=rng.normal(size=3); d/=np.linalg.norm(d); d[2]=abs(d[2])*1.0-.12; lump=1+.16*math.sin(d[0]*7+1)*math.cos(d[1]*6)+.10*math.sin(d[2]*11+d[0]*9); rr=(1-abs(rng.normal(0,.10)))*lump; p=np.array([d[0]*R*rr,d[1]*R*rr,max(.03,H*.42+d[2]*H*.58*rr)])
        o=Vector(rng.normal(size=3))+Vector(d)*1.1; o.normalize(); a=o.cross(Vector(rng.normal(size=3))).normalized(); b=o.cross(a); L=ls*rng.uniform(.7,1.35); isf=rng.random()<fl; k=(rng.random(),rng.random(),0); P=Vector(p)
        if isf: L*=1.25; B.quad((P-a*L*.6-b*L*.6,P+a*L*.6-b*L*.6,P+a*L*.6+b*L*.6,P-a*L*.6+b*L*.6),k,1); B.quad((P+o*L*.3-a*L*.5,P+b*L*.6,P+o*L*.3+a*L*.5,P-b*L*.6),k,1)
        else: B.quad((P-a*L,P-b*L*.42+o*L*.12,P+a*L,P+b*L*.42+o*L*.12),k,0)
    return B.make('Bush',ms)
def paving(n,kind):
    M=M_(n,.72); 
    br=M.N.new('ShaderNodeTexBrick'); M.l.new(M.pos,br.inputs[0]); br.inputs['Scale'].default_value=1
    if kind=='brick': br.inputs['Brick Width'].default_value=.40; br.inputs['Row Height'].default_value=.20; br.inputs['Mortar Size'].default_value=.012; c=(srgb(158,102,80),srgb(112,72,60),srgb(128,114,102))
    elif kind=='quarry': br.offset=0; br.inputs['Brick Width'].default_value=.40; br.inputs['Row Height'].default_value=.40; br.inputs['Mortar Size'].default_value=.010; c=(srgb(176,112,84),srgb(150,90,68),srgb(120,106,94))
    else: br.offset=0; br.inputs['Brick Width'].default_value=1.4; br.inputs['Row Height'].default_value=1.4; br.inputs['Mortar Size'].default_value=.012; c=(srgb(164,156,144),srgb(152,144,132),srgb(92,86,80))
    br.inputs['Color1'].default_value,br.inputs['Color2'].default_value,br.inputs['Mortar'].default_value=c; M.cur=br.outputs[0]; M.mix(M.noise(.25,6),srgb(98,86,76),.45); M.mix(M.noise(2.6,7,.5,.75),srgb(70,58,52),.35); M.mix(M.noise(9,4,.6,.75),srgb(206,186,164),.18); vg=M.N.new('ShaderNodeTexVoronoi'); vg.inputs['Scale'].default_value=1.7; M.l.new(M.pos,vg.inputs[0]); M.mix(M.rng(vg.outputs[0],.035,.055,1,0),srgb(52,46,42),.55); M.mix(M.noise(.9,8,.56,.62),srgb(58,48,44),.38); M.mix(M.noise(1,6,.55,.7,M.scaled(2.2,.12,1)),srgb(72,62,56),.30)
    if kind=='brick': d,r=M.tex('red_brick_floor',2.3); keep=M.cur; M.cur=d; M.mix(1.,srgb(255,236,214),1.,'MULTIPLY'); M.mix(1.,srgb(176,140,112),.22); M.mix(M.noise(.25,6),srgb(104,88,74),.35); bk=M.N.new('ShaderNodeTexBrick'); M.l.new(M.pos,bk.inputs[0]); bk.inputs['Scale'].default_value=1; bk.inputs['Brick Width'].default_value=.23; bk.inputs['Row Height'].default_value=.0885; bk.inputs['Mortar Size'].default_value=0; bk.inputs['Color1'].default_value=(1.55,1.30,1.08,1); bk.inputs['Color2'].default_value=(.78,.68,.60,1); M.mix(1.,bk.outputs[0],.85,'MULTIPLY'); M.mix(M.noise(.7,8,.50,.66),srgb(150,128,110),.38); M.mix(M.noise(2.6,7,.5,.75),srgb(84,66,56),.25); M.mix(M.noise(1.1,9,.58,.64),srgb(60,48,42),.22); M.mix(M.rng(M.grey(d),.13,.20),srgb(150,136,120),.55); M.mix(M.rng(vg.outputs[0],.022,.030,1,0),srgb(48,42,38),.6)
    else: d,r=M.tex('concrete_pavement_02' if kind=='conc' else 'terracotta_floor_tiles',2.7); M.tint(d,.24 if kind=='conc' else .045,.75 if kind=='conc' else .5)
    M.bump(M.grey(d),.012,.7) if kind!='brick' else M.bump(M.rng(M.grey(d),.10,.2,1,0),.008,1.)
    if kind!='brick': M.bump(br.outputs['Fac'],.014,-1)
    M.bump(M.noise(30,5,0,1),.004,.5); M.bump(M.noise(1.4,3,0,1),.03,.5); M.l.new(M.rng(M.noise(.5,5,.35,.7),0,1,.42,.85),M.b.inputs['Roughness']); return M.done()
def lamp(D,x,y,col):
    pr=[(.34,0),(.34,.18),(.26,.26),(.24,.75),(.16,.9),(.12,1.1),(.09,1.4),(.075,4.6),(.12,4.7),(.09,4.8)]; a=np.linspace(0,2*math.pi,14,endpoint=False); v=[(x+r*math.cos(t),y+r*math.sin(t),z) for r,z in pr for t in a]; mesh('LP',v,[(i*14+j,i*14+(j+1)%14,(i+1)*14+(j+1)%14,(i+1)*14+j) for i in range(len(pr)-1) for j in range(14)],D['lpost'],True,col)
    box('LA',x-.62,x+.62,y-.035,y+.035,4.72,4.80,D['lpost'],.01)
    for s in(-1,1):
        X=x+s*.60; bpy.ops.mesh.primitive_uv_sphere_add(radius=.21,segments=24,ring_count=16,location=(X,y,5.12)); o=bpy.context.object; o.scale=(1,1,1.22); o.data.shade_smooth(); o.data.materials.append(D['globe']); box('LC',X-.09,X+.09,y-.09,y+.09,4.80,4.92,D['lpost'],.02); box('LT',X-.05,X+.05,y-.05,y+.05,5.35,5.46,D['lpost'],.02)
def people(): print('（示例里不含行人：行人用 scripts/motion 的做法另外生成）')
def build(D):
    M=M_('Asphalt',.82).col(srgb(92,90,88)); d_,_=M.tex('asphalt_02',4.2); M.tint(d_,.13,.8); M.bump(M.grey(d_),.01,.7); M.mix(M.noise(.12,6),srgb(66,65,64),.6); M.mix(M.noise(60,3,.45,.7),srgb(130,127,122),.35); M.mix(M.noise(1.2,8,.56,.66),srgb(50,49,48),.35); M.bump(M.noise(70,4,0,1),.006,.7); D['asph']=M.done()
    M=M_('LampPost',.45,.3).col(srgb(44,58,50)); M.mix(M.noise(6,5),srgb(26,34,30),.5); D['lpost']=M.done(); M=M_('Globe',.25).col(srgb(250,244,230)); M.b.inputs['Emission Color'].default_value=srgb(255,206,140); M.b.inputs['Emission Strength'].default_value=1.3; D['globe']=M.done()
    D['brick'],D['quarry'],D['conc']=paving('PBrick','brick'),paving('PQuarry','quarry'),paving('PConc','conc'); M=M_('Line',.7).col(srgb(214,208,192)); M.mix(M.noise(3,8,.45,.6),srgb(120,114,106),.7); D['line']=M.done(); D['curb']=(lambda M:(M.mix(M.noise(1.5,6),srgb(120,112,102),.5),M.done())[-1])(M_('Curb',.8).col(srgb(176,166,152))); D['red']=(lambda M:(M.mix(M.noise(2,8,.45,.65),srgb(150,130,118),.6),M.done())[-1])(M_('RedCurb',.6).col(srgb(158,44,36)))
    Ms=M_('Soil',.95).col(srgb(78,60,44)); Ms.mix(Ms.noise(3,8),srgb(48,38,28),.7); Ms.bump(Ms.noise(9,8,0,1),.05,1); D['soil']=Ms.done()
    gl=leafmat('Lawn',srgb(74,102,40),srgb(112,136,58),srgb(158,150,84),.6,.35); leaf=leafmat('Leaf',srgb(46,74,30),srgb(84,112,44),srgb(128,140,62)); hedge=leafmat('Hedge',srgb(44,70,32),srgb(72,100,44),srgb(104,122,56)); pal=leafmat('PalmLeaf',srgb(92,112,56),srgb(134,142,78),srgb(178,162,100),.38,.45); dead=leafmat('PalmDead',srgb(118,92,60),srgb(150,120,80),srgb(84,64,44),.8,.2)
    fy=(lambda M:M.done(.35))(M_('FlY',.6).col(srgb(250,196,40))); fp=(lambda M:M.done(.4))(M_('FlP',.6).col(srgb(214,52,112))); M=M_('Trunk',.92).col(srgb(96,80,64)); X,Y,Z=sep(M,M.pos); M.mix(M.noise(1,8,.42,.62,M.scaled(14,14,9)),srgb(56,45,37),.6); M.mix(M.noise(1,4,.5,.7,M.scaled(2,2,30)),srgb(60,49,40),.65); M.mix(M.noise(5,6,.5,.75),srgb(132,116,98),.4); d_,_=M.tex('palm_tree_bark',1.5); M.tint(d_,.33,.8); M.bump(M.grey(d_),.02,.8); M.bump(M.noise(1,6,0,1,M.scaled(16,16,8)),.02,.6); M.bump(M.noise(1,4,0,1,M.scaled(2.5,2.5,30)),.03,1); trunk=M.done()
    core=M_('HedgeCore',.95).col(srgb(26,36,18)).done()
    M=M_('Iron',.6,.5).col(srgb(96,88,80)); M.mix(M.noise(8,6,.4,.7),srgb(70,54,44),.6); D['iron']=M.done()
    M=M_('Wood',.6).col(srgb(134,98,66)); d_,_=M.tex('brown_planks_09',1.1); M.tint(d_,.25,.9); D['wood']=M.done()
    # 地面分区：建筑 y≈0；人行道、车道、前广场
    def slab(n,x0,x1,y0,y1,z,m,th=.3): return box(n,x0,x1,y0,y1,z-th,z,m)
    slab('Base',-3000,3000,-1500,3000,-.16,D['asph'],.1); slab('Walk',-90,86,-4.2,8.5,.0,D['conc']); slab('WalkBand',-90,86,-4.2,-3.6,.004,D['quarry'],.1); box('CurbA',-90,86,-4.45,-4.2,-.2,.0,D['red'],.02); 
    yr=-11.5; slab('Plaza',-90,86,-96,yr,.0,D['conc']); box('CurbB',-90,86,yr,yr+.22,-.2,.0,D['curb'],.02)
    slab('Axis',-6.2,6.2,-96,yr-.02,.010,D['brick'],.1)
    for s in(-1,1): slab('AxisB',min(s*6.2,s*7.0),max(s*6.2,s*7.0),-96,yr-.02,.012,D['quarry'],.1); slab('AxisC',min(s*2.0,s*2.35),max(s*2.0,s*2.35),-96,yr-.02,.014,D['conc'],.1)
    for y in range(-92,-12,8): slab('AxisX',-6.2,6.2,y,y+.4,.013,D['conc'],.1)
    for x in np.arange(-3.2,3.3,.95): slab('Zebra',x,x+.5,-11.0,-4.7,-.155,D['line'],.02)
    slab('RoadL',-80,80,-7.95,-7.83,-.155,D['line'],.02)
    veg=newcol('Veg')
    # 花坛：矮墙+绿篱+灌木+草坪
    hm=[bush(0,0,4200,[hedge],0,(1.0,.42,.78),.05) for _ in range(3)]; bm=[bush(1.15,2.0,15000,[leaf,fy],.008,None,.048),bush(1.0,1.6,12000,[leaf,fy],.014,None,.046),bush(.95,1.25,11000,[leaf,fp],.16,None,.044),bush(.6,.8,5000,[hedge],0,None,.045)]
    bpatch=Buf()
    for i in range(1500):
        x,y=rng.uniform(-.75,.75,2); h=rng.uniform(.03,.075); a=rng.uniform(0,6.28); w=.005; dx,dy=math.cos(a)*w,math.sin(a)*w; l=rng.normal(0,.02,2); k=(rng.random(),rng.random(),0); bpatch.quad(((x-dx,y-dy,0),(x+dx,y+dy,0),(x+l[0]+dx*.2,y+l[1]+dy*.2,h),(x+l[0]-dx*.2,y+l[1]-dy*.2,h)),k)
    gp=bpatch.make('GrassP',[gl])
    for s in(-1,1):
        for (a,b) in((-22.5,-13.2),(-38,-25),(-56,-41),(-74,-59),(-92,-77)):
            for (x0,x1) in((8.2,20.5),(24,44),(48,74)):
                X0,X1=(x0,x1) if s>0 else (-x1,-x0); slab('Bed',X0,X1,a,b,.10,D['soil'],.25); w=.22
                for q in((X0-w,X1+w,a-w,a),(X0-w,X1+w,b,b+w),(X0-w,X0,a,b),(X1,X1+w,a,b)): box('BedWall',*q,-.1,.42 if x0<9 else .16,D['stucco'] if x0<9 else D['curb'],.03)
                if x0>30: continue
                for yc in(b-.62,a+.62): box('HedgeCore',X0+.75,X0+.75+1.95*(len(np.arange(X0+1.15,X1-.6,1.95))-1)+.8,yc-.30,yc+.30,.05,.76,core)
                for x in np.arange(X0+1.15,X1-.6,1.95): instance(hm[rng.integers(3)],[(x,b-.62,.1),(x,a+.62,.1)],[0,math.pi],[(1,1,rng.uniform(.95,1.05))]*2,veg)
                gx,gy=np.meshgrid(np.arange(X0+.8,X1-.6,1.4),np.arange(a+2,b-1.6,1.4)); G=np.c_[gx.ravel(),gy.ravel(),np.full(gx.size,.11)]; instance(gp,G,rng.uniform(0,6.28,len(G)),None,veg)
                for x in np.arange(X0+1.6,X1-1,3.4): j=rng.integers(3); instance(bm[j],[(x+rng.normal(0,.5),rng.uniform(a+2.2,b-2.4),.05)],[rng.uniform(0,6)],[rng.uniform(.75,1.05)],veg)
    # 前景：木槿花丛
    for x,y,k,sc in((-8.9,-58.4,0,1.0),(-10.6,-57.6,1,1.05),(-12.6,-58.6,2,1.1),(9.4,-57.8,0,1.0),(11.2,-58.4,2,1.1),(13.4,-57.6,1,1.1)): instance(bm[k],[(x,y,.1)],[x],[sc],veg)
    # 棕榈
    P1=[palm(rng.uniform(16,20),rng.uniform(-1.3,1.3),rng.uniform(.215,.25),[pal,trunk,dead],nl_,sk_,sz_) for nl_,sk_,sz_ in((38,10,.86),(46,24,.95),(52,90,1.0),(60,40,1.12),(66,130,1.05),(44,60,.9),(70,18,1.16),(56,0,1.0),(48,150,.96),(62,70,1.08))]; P2=[palm(27,1.6,.20,[pal,trunk,dead],52,44,.95),palm(25,-1.2,.19,[pal,trunk,dead],48,40,.9)]; pc=newcol('Palms')
    pts=[(s*x,y) for s in(-1,) for x in(11.2,18.6) for y in np.arange(-28.8,-13,7.2)]+[(x,y) for x in(25.5,33.) for y in np.arange(-72,-13,7.2)]+[(x,-15.2) for x in np.arange(-60,-24,5.2)]+[(x,-15.4) for x in np.arange(41,74,6)]
    pts+=[(s_*(11.0 if s_<0 else 12.2),y) for s_ in(-1,1) for y in np.arange(-86,-34,7.4)]
    for x,y in pts: sz_=rng.uniform(.84,1.12); instance(P1[rng.integers(10)],[(x+rng.normal(0,.25),y+rng.normal(0,.3),0)],[rng.uniform(0,6.28)],[(sz_*rng.uniform(.95,1.05),sz_*rng.uniform(.95,1.05),sz_*rng.uniform(.9,1.1))],pc)
    instance(P2[0],[(19.6,-15.2,0)],[3.4],[1.],pc); instance(P2[1],[(23.4,-17.6,0)],[.2],[1.02],pc); instance(P2[0],[(-23.5,31,0),(30,33,0),(-38,34,0)],[1,2,4],[1.1,1.05,1.],pc); instance(P2[1],[(48,30,0),(-60,33,0)],[1,3],[1.1,1.],pc)
    # 灯柱、护柱
    lc=newcol('Lamps')
    for y in(-19,-36,-57.5,-75.5):
        for s in(-1,1): lamp(D,s*7.6,y,lc)
    a=np.linspace(0,2*math.pi,14,endpoint=False)
    for x in np.arange(-15,8.6,1.95):
        if abs(x)<.4: continue
        v=[(x+r*math.cos(t),-3.3+r*math.sin(t),z) for r,z in((.085,0),(.085,.72),(.10,.74),(.10,.80),(.07,.86),(.0,.88)) for t in a]; mesh('Bol',v,[(i*14+j,i*14+(j+1)%14,(i+1)*14+(j+1)%14,(i+1)*14+j) for i in range(5) for j in range(14)],D['black'],True); mesh('BolBand',[(x+.09*math.cos(t),-3.3+.09*math.sin(t),z) for z in(.60,.66) for t in a],[(j,(j+1)%14,14+(j+1)%14,14+j) for j in range(14)],D['white'],True)
    global D_; D_=D
    B=Buf()
    for i in range(2600):
        x=rng.uniform(-7.6,7.6) if rng.random()<.45 else (-1)**rng.integers(2)*rng.uniform(6.6,8.0); y=rng.uniform(-95,-11.8); L=rng.uniform(.02,.06); a=rng.uniform(0,6.28); u=Vector((math.cos(a),math.sin(a),0))*L; v=Vector((-u.y,u.x,0))*rng.uniform(.25,.5); c=Vector((x,y,.018)); k=(rng.random(),rng.random(),0); B.quad((c-u,c-v+Vector((0,0,L*rng.uniform(.05,.4))),c+u,c+v+Vector((0,0,L*rng.uniform(.0,.3)))),k)
    link(bpy.data.objects.new('Litter',B.make('Litter',[dead])))
    for x,y in((2.9,-70.5),(-4.4,-49.),(3.6,-27.5),(-3.4,-16.4)): bpy.ops.mesh.primitive_cylinder_add(radius=.36,depth=.012,vertices=48,location=(x,y,.0125)); o=bpy.context.object; o.data.materials.append(D['iron']); [box('MhB',x-math.sqrt(max(.001,.31**2-q*q)),x+math.sqrt(max(.001,.31**2-q*q)),y+q-.012,y+q+.012,.018,.0225,D['iron']) for q in np.arange(-.28,.29,.07)]; bpy.ops.mesh.primitive_torus_add(major_radius=.36,minor_radius=.02,major_segments=48,location=(x,y,.010)); bpy.context.object.data.materials.append(D['steel'])
    for y in(-81,-66,-47.5,-29.5):
        for s_ in(-1,1):
            X=s_*7.2; [box('BnS',X-.24+i*.115,X-.14+i*.115,y-.85,y+.85,.43,.47,D['wood'],.008) for i in range(4)]; [box('BnB',X+s_*.27-.02,X+s_*.27+.02,y-.85,y+.85,.56+i*.13,.66+i*.13,D['wood'],.008) for i in range(3)]; [box('BnL',X-.25,X+.25,y+q-.03,y+q+.03,.0,.43,D['lpost'],.01) for q in(-.65,.65)]; [box('BnL2',X+s_*.30-.02,X+s_*.30+.02,y+q-.03,y+q+.03,.0,.95,D['lpost'],.01) for q in(-.65,.65)]
        bpy.ops.mesh.primitive_cylinder_add(radius=.26,depth=.85,vertices=28,location=(7.2,y+1.7,.43)); bpy.context.object.data.materials.append(D['lpost'])
    # 背景高楼（简化）
    M=M_('Tower2',.8).col(srgb(206,170,126)); M.mix(M.noise(.3,5),srgb(180,146,106),.5); T2=M.done(); M=M_('T3',.25).col(srgb(66,70,76)); T3=M.done(); T4=M_('T4',.7).col(srgb(122,98,74)).done(); bx,by=-36,175; box('HR',bx-23,bx+23,by,by+34,0,103,T2,.3); box('HR2',bx-28,bx+28,by+7,by+27,0,90,T2,.3); box('HRt',bx-19,bx+19,by+3,by+30,103,108,T2,.3)
    for i in range(11):
        x=bx-20.4+i*4.08; box('HRw',x-1.05,x+1.05,by-.02,by+.02,14,97,T3); box('HRp',x+1.05,x+3.03,by-1.1,by,8,100,T2)
    for z in np.arange(17,97,3.9): box('HRs',bx-21.8,bx+21.8,by-.28,by-.03,z,z+1.0,T4)
    pass
    # 远处城市与山
    hz=[]
    for k,c in enumerate((srgb(206,192,172),srgb(184,166,146),srgb(168,170,172),srgb(150,112,92),srgb(220,212,198))):
        M=M_(f'City{k}',.85).col(c); X,Y,Z=sep(M,M.pos); wn=M.math('MULTIPLY',M.rng(M.math('FRACT',M.math('MULTIPLY',Z,1/3.6)),.42,.46),M.rng(M.math('FRACT',M.math('MULTIPLY',M.math('ADD',X,Y),1/2.7)),.40,.44)); M.mix(wn,srgb(62,70,80),.75); hz.append(M)
    tr=leafmat('Tree',srgb(52,72,36),srgb(84,100,52),srgb(110,118,66)); hl=M_('Hill',.95).col(srgb(128,116,88)); hl.mix(hl.noise(.01,7),srgb(92,98,66),.7)
    for M in hz+[hl]:
        m=M.done(); N_=M.N; em=N_.new('ShaderNodeEmission'); em.inputs[0].default_value=srgb(212,202,200); em.inputs[1].default_value=.75; cd=N_.new('ShaderNodeCameraData'); mx=N_.new('ShaderNodeMixShader'); M.l.new(M.rng(cd.outputs['View Distance'],110,1700,0,.90),mx.inputs[0]); M.l.new(M.b.outputs[0],mx.inputs[1]); M.l.new(em.outputs[0],mx.inputs[2]); M.l.new(mx.outputs[0],N_['Material Output'].inputs[0])
    for i in range(620):
        y=80+1100*rng.random()**1.5; x=rng.uniform(-1,1)*(150+y*1.1); hh=rng.choice([5,7,9,12,16])*rng.uniform(.8,1.2)
        if y<110 and -120<x<100: continue
        if -75<x<10 and y<230: continue
        w_,d_=rng.uniform(12,38,2); box('City',x-w_/2,x+w_/2,y,y+d_,-.2,hh,hz[rng.integers(5)].m)
    for sd_ in(-1,1):
        for i in range(60): x=sd_*rng.uniform(100,320); y=rng.uniform(-60,120); w_,d_=rng.uniform(12,34,2); box('City',x-w_/2,x+w_/2,y,y+d_,-.2,rng.choice([6,9,13])*rng.uniform(.8,1.2),hz[rng.integers(5)].m)
    tm=[bush(4.2,8.5,4200,[tr],0,None,.42) for _ in range(3)]; P=[(rng.uniform(-1,1)*(130+y),y,0) for y in rng.uniform(42,420,260)]; P=[p for p in P if not(-95<p[0]<95 and p[1]<48) and not(-21<p[0]<21 and p[1]<100)]; instance(bush(3.6,9.5,16000,[tr],0,None,.17),[(-rng.uniform(22,27),y,0) for y in(33,42.5,51,60)],[1,2,3,4],None,veg); instance(tm[0],P[::3],rng.uniform(0,6,len(P[::3])),rng.uniform(.7,1.3,len(P[::3])),veg); instance(tm[1],P[1::3],rng.uniform(0,6,len(P[1::3])),rng.uniform(.6,1.2,len(P[1::3])),veg); instance(tm[2],P[2::3],rng.uniform(0,6,len(P[2::3])),rng.uniform(.7,1.3,len(P[2::3])),veg)
    P=[(x+rng.uniform(-3,3),-rng.uniform(112,130),0) for x in np.arange(-130,130,8.5)]; instance(tm[1],P,rng.uniform(0,6,len(P)),rng.uniform(.8,1.25,len(P)),veg)
    for x in np.arange(-170,170,34): box('Opp',x,x+rng.uniform(22,32),-165,-140,-.2,rng.uniform(8,15),hz[rng.integers(5)].m)
    n=160; a=np.linspace(-1.9,1.9,n); v=[];
    for j,(d_,) in enumerate(((2300,),(2700,),(3200,))):
        for t in a: v.append((d_*math.sin(t),d_*math.cos(t),0 if j==0 else (90+70*math.sin(t*5+1)+45*math.sin(t*11+2)+22*math.sin(t*27))*(1 if j==1 else 1.7)))
    mesh('Hills',v,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(2) for i in range(n-1)],hl.m,True)
    # 天空与太阳
    s=bpy.context.scene; w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; N=w.node_tree.nodes;l=w.node_tree.links; bg=N['Background']; sk=N.new('ShaderNodeTexSky'); sk.sky_type='MULTIPLE_SCATTERING'; import datetime,sun as SUN; e_,az_=SUN.sun(datetime.date(2026,2,15),16+10/60); print('CHECK 太阳 高度%.1f 方位%.1f'%(e_,az_)); el=math.radians(e_); rel=math.radians(279-az_); sk.sun_elevation=el; sk.sun_disc=False; sk.altitude=90; sk.aerosol_density=1.1; sd=Vector((math.sin(rel)*math.cos(el),-math.cos(rel)*math.cos(el),math.sin(el))).normalized(); sk.sun_rotation=math.atan2(sd.x,sd.y); bg.inputs[1].default_value=.155
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.1,1.1,5.5); mp.inputs['Rotation'].default_value=(0,.12,.5); l.new(tc.outputs['Generated'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.1; n.inputs['Detail'].default_value=11; n.inputs['Roughness'].default_value=.62; n.inputs['Distortion'].default_value=.5; l.new(mp.outputs[0],n.inputs[0]); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.53; r.inputs[2].default_value=.82; r.inputs[4].default_value=.55; l.new(n.outputs[0],r.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(r.outputs[0],mx.inputs[0]); hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.18; hs.inputs['Value'].default_value=.86; l.new(sk.outputs[0],hs.inputs['Color']); l.new(hs.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(6.4,4.6,3.5,1); l.new(mx.outputs[2],bg.inputs[0])
    L=bpy.data.lights.new('Sun','SUN'); L.energy=5.0; L.angle=.0095; L.color=(1,.74,.48); o=link(bpy.data.objects.new('Sun',L)); o.rotation_euler=(-sd).to_track_quat('-Z','Y').to_euler()
