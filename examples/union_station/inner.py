"""室内：入口厅 + 候车大厅。尺寸依据：候车厅约 43×24m、石材地毯宽 3.4m、瓷砖墙裙 0.9m（车站官方资料），其余按照片目测"""
import bpy,math,os,numpy as np; from lib import *
VY0,VY1,AY1,WY1=4.45,18.0,24.0,67.0      # 入口厅前后墙、深拱末端、候车厅尽头
PG,PF=1.9,1.9
VX,WX,VH,EH,RH=9.33,12.2,14.0,10.2,13.6   # 入口厅半宽、候车厅半宽、入口厅顶高、候车厅檐高、脊高
def img(n,a):
    h,w=a.shape[:2]; i=bpy.data.images.new(n,w,h); i.pixels.foreach_set(np.dstack([np.clip(a/255,0,1),np.ones((h,w))]).astype(np.float32).ravel()); i.pack(); return i
def dado_img(n=512):
    g=(np.arange(n)+.5)/n*2-1; U,V=np.meshgrid(g,g); d=abs(U)+abs(V); im=np.zeros((n,n,3)); C=dict(y=(196,152,62),b=(52,74,112),w=(196,190,172),r=(132,62,40),k=(34,32,36),t=(92,120,122))
    im[:]=C['b']
    for r,c in((1.72,'r'),(1.50,'y'),(1.28,'w'),(1.20,'b'),(1.0,'y'),(.78,'k'),(.70,'w'),(.60,'r'),(.42,'b'),(.26,'y'),(.12,'k')): im[d<r]=C[c]
    st=(np.floor((U+1)*8)+np.floor((V+1)*8))%2; m=(d>1.0)&(d<1.2); im[m&(st>0)]=C['t']
    q=np.minimum(abs(((U+1)*2)%1-.5),abs(((V+1)*2)%1-.5)); im[(abs(((U+1)*2)%1)<.05)|(abs(((V+1)*2)%1)<.05)]=(58,50,42); im*=.86+.2*np.random.default_rng(2).random((8,8)).repeat(n//8,0).repeat(n//8,1)[...,None]; return im
def runner_img(w=680,h=640):
    """石材地毯一个循环：3.4m 宽 × 3.2m 长"""
    x=(np.arange(w)+.5)/w*3.4-1.7; y=(np.arange(h)+.5)/h*3.2-1.6; X,Y=np.meshgrid(x,y); im=np.zeros((h,w,3)); im[:]=(204,182,150); A=abs(X)
    k=1.22/1.6; dg=np.minimum(abs(abs(X)-(1.6-abs(Y))*k),9); L=math.hypot(1,k)
    im[(dg/L<.25)&(A<1.22)]=(214,196,166); im[(dg/L<.19)&(A<1.22)]=(150,104,76)
    c=(A/.34+abs(Y)/.42); im[(A<.30)&(abs(Y)<.34)]=(214,196,166); im[(A<.25)&(abs(Y)<.29)]=(74,58,46)
    Y2=1.6-abs(Y); im[(A<.30)&(Y2<.34)]=(214,196,166); im[(A<.25)&(Y2<.29)]=(74,58,46)
    for s in(-1,1): q=abs(X-s*.98)/.20+abs(abs(Y)-1.6)/.42; q2=abs(X-s*.98)/.17+abs(Y)/.40; im[q<1]=(196,146,66); im[(q2<1)]=(196,146,66)
    im[(A>1.22)]=(62,50,44); im[(A>1.24)&(A<1.46)]=(70,58,50); im[(A>1.46)]=(206,186,156); im[(A>1.62)]=(92,56,42); return im
def mats(D):
    # 墙：一张材质按高度分层
    M=M_('InnerWall',.6,spec=.4); X,Y,Z=sep(M,M.pos); H=M.math('ADD',X,Y); cb=M.N.new('ShaderNodeCombineXYZ'); M.l.new(H,cb.inputs[0]); M.l.new(Z,cb.inputs[1])
    br=M.N.new('ShaderNodeTexBrick'); M.l.new(cb.outputs[0],br.inputs[0]); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=.92; br.inputs['Row Height'].default_value=.46; br.inputs['Mortar Size'].default_value=.006; br.inputs['Mortar Smooth'].default_value=.4; br.inputs['Color1'].default_value=srgb(172,152,124); br.inputs['Color2'].default_value=srgb(148,127,101); br.inputs['Mortar'].default_value=srgb(112,92,68)
    M.cur=br.outputs[0]; M.mix(M.noise(60,5,.50,.66),srgb(92,74,54),.62).mix(M.noise(150,2,.56,.68),srgb(204,184,152),.4).mix(M.noise(.5,5,.4,.7),srgb(128,102,74),.35)
    M.mix(M.math('MULTIPLY',M.rng(Z,3.55,3.56),M.rng(Z,3.98,3.97)),srgb(222,212,194),1.)
    # 石灰华（实拍大理石纹理 + 琥珀色）
    keep=M.cur; b2=M.N.new('ShaderNodeTexBrick'); c3=M.N.new('ShaderNodeCombineXYZ'); M.l.new(H,c3.inputs[0]); M.l.new(M.math('SUBTRACT',Z,.95),c3.inputs[1]); M.l.new(c3.outputs[0],b2.inputs[0]); b2.offset=0; b2.inputs['Scale'].default_value=1; b2.inputs['Brick Width'].default_value=1.29; b2.inputs['Row Height'].default_value=.866; b2.inputs['Mortar Size'].default_value=.0045; b2.inputs['Color1'].default_value=srgb(190,146,92); b2.inputs['Color2'].default_value=srgb(150,106,60); b2.inputs['Mortar'].default_value=srgb(66,46,30); M.cur=b2.outputs[0]
    fl=M.N.new('ShaderNodeVectorMath'); fl.operation='FLOOR'; q0=M.N.new('ShaderNodeVectorMath'); q0.operation='MULTIPLY'; M.l.new(c3.outputs[0],q0.inputs[0]); q0.inputs[1].default_value=(1/1.29,1/.866,1); M.l.new(q0.outputs[0],fl.inputs[0]); wn=M.N.new('ShaderNodeTexWhiteNoise'); M.l.new(fl.outputs[0],wn.inputs[0]); of=M.N.new('ShaderNodeVectorMath'); of.operation='MULTIPLY_ADD'; M.l.new(wn.outputs['Color'],of.inputs[0]); of.inputs[1].default_value=(7,7,7); M.l.new(M.pos,of.inputs[2]); V=of.outputs[0]
    M.mix(M.noise(1,9,.40,.64,M.scaled(.8,.8,5,V)),srgb(140,94,52),.50); M.mix(M.noise(1,8,.52,.70,M.scaled(2.2,2.2,6,V)),srgb(208,166,108),.42); M.mix(M.noise(1,5,.44,.68,M.scaled(.9,.9,1.3,V)),srgb(160,102,46),.5); pore=M.noise(1,4,.68,.71,M.scaled(24,24,46,V)); M.mix(pore,srgb(72,48,28),.6)
    fu=M.math('ABSOLUTE',M.math('SUBTRACT',M.math('FRACT',M.math('MULTIPLY',H,1/1.29)),.5)); fv=M.math('ABSOLUTE',M.math('SUBTRACT',M.math('FRACT',M.math('MULTIPLY',M.math('SUBTRACT',Z,.95),1/.866)),.5)); M.mix(M.math('MULTIPLY',M.rng(fu,.461,.463),M.rng(fv,.441,.443)),srgb(92,92,78),.55); tr=M.cur; M.cur=keep; low=M.rng(Z,3.55,3.54); M.mix(low,tr,1.); trf=M.math('MULTIPLY',M.math('ADD',b2.outputs['Fac'],M.math('MULTIPLY',pore,.4)),low)
    t=M.N.new('ShaderNodeTexImage'); t.image=img('dado',dado_img()); t.extension='REPEAT'; c2=M.N.new('ShaderNodeCombineXYZ'); M.l.new(M.math('MULTIPLY',H,1/.84),c2.inputs[0]); M.l.new(M.math('MULTIPLY',M.math('SUBTRACT',Z,.11),1/.84),c2.inputs[1]); M.l.new(c2.outputs[0],t.inputs[0]); M.mix(M.rng(Z,.951,.95),t.outputs[0],1.); M.mix(M.math('MULTIPLY',M.rng(Z,.95,.955),M.rng(Z,1.0,.995)),srgb(58,40,30),1.); M.mix(M.rng(Z,.111,.11),srgb(20,19,20),1.)
    M.bump(M.math('MULTIPLY',br.outputs['Fac'],M.rng(Z,3.97,3.98)),.006,-1); M.bump(M.math('MULTIPLY',M.noise(110,3,0,1),M.rng(Z,3.97,3.98)),.004,.6); M.bump(trf,.003,-1); M.bump(M.noise(1.4,3,0,1),.02,.2); M.l.new(M.math('ADD',M.rng(Z,3.54,3.56,.20,.80),M.math('MULTIPLY',M.noise(2,6,.3,.7),.16)),M.b.inputs['Roughness']); D['iw']=M.done()
    # 陶砖地面
    M=M_('Terracotta',.2,spec=.5); d,r=M.tex('terracotta_floor_tiles',3.0); M.cur=d; M.mix(1.,srgb(214,176,160),1.,'MULTIPLY'); hs=M.N.new('ShaderNodeBrightContrast'); M.l.new(M.cur,hs.inputs[0]); hs.inputs['Bright'].default_value=.045; M.cur=hs.outputs[0]; M.mix(M.noise(.4,5,.4,.7),srgb(120,56,34),.30); bt=M.N.new('ShaderNodeTexBrick'); M.l.new(M.pos,bt.inputs[0]); bt.offset=0; bt.inputs['Scale'].default_value=1; bt.inputs['Brick Width'].default_value=.30; bt.inputs['Row Height'].default_value=.30; bt.inputs['Mortar Size'].default_value=.006; bt.inputs['Color1'].default_value=(1.12,1.10,1.06,1); bt.inputs['Color2'].default_value=(.70,.68,.68,1); bt.inputs['Mortar'].default_value=(.30,.30,.32,1); M.mix(1.,srgb(150,82,54),.45); M.mix(1.,bt.outputs[0],1.,'MULTIPLY'); M.bump(bt.outputs['Fac'],.004,-1); M.bump(M.noise(1.2,3,0,1),.012,.35); M.l.new(M.math('ADD',M.math('ADD',M.rng(M.noise(.7,7,.3,.75),0,1,.20,.42),M.rng(M.grey(bt.outputs[0]),.6,1.15,.14,0)),M.math('MULTIPLY',bt.outputs['Fac'],.4)),M.b.inputs['Roughness']); D['terra']=M.done()
    M=M_('Runner',.14); t=M.N.new('ShaderNodeTexImage'); t.image=img('runner',runner_img()); X,Y,Z=sep(M,M.pos); c2=M.N.new('ShaderNodeCombineXYZ'); M.l.new(M.math('ADD',M.math('MULTIPLY',X,1/3.4),.5),c2.inputs[0]); M.l.new(M.math('MULTIPLY',Y,1/3.2),c2.inputs[1]); M.l.new(c2.outputs[0],t.inputs[0]); M.cur=t.outputs[0]
    vn=M.N.new('ShaderNodeTexNoise'); vn.inputs['Scale'].default_value=3.2; vn.inputs['Detail'].default_value=10; vn.inputs['Distortion'].default_value=1.6; M.l.new(M.pos,vn.inputs[0]); vein=M.rng(M.math('ABSOLUTE',M.math('SUBTRACT',vn.outputs[0],.5)),0,.035,1,0); M.mix(vein,srgb(222,204,176),.16); M.mix(M.noise(2.2,9,.4,.7),srgb(96,72,54),.28); fy=M.math('ABSOLUTE',M.math('SUBTRACT',M.math('FRACT',M.math('MULTIPLY',Y,1/.8)),.5)); M.mix(M.rng(fy,.494,.498),srgb(70,56,46),.5); M.mix(M.noise(1,8,.45,.72,M.scaled(2.6,1.1,1)),srgb(150,120,88),.35); M.mix(M.noise(7,8,.52,.72),srgb(120,94,70),.22); M.l.new(M.rng(M.noise(.9,7,.3,.75),0,1,.17,.38),M.b.inputs['Roughness']); M.bump(M.noise(1.0,3,0,1),.010,.3); D['runner']=M.done()
    M=M_('BlackMarble',.12).col(srgb(30,28,30)); vn=M.N.new('ShaderNodeTexNoise'); vn.inputs['Scale'].default_value=1.7; vn.inputs['Detail'].default_value=9; vn.inputs['Distortion'].default_value=.9; M.l.new(M.pos,vn.inputs[0]); M.mix(M.rng(M.math('ABSOLUTE',M.math('SUBTRACT',vn.outputs[0],.5)),0,.010,1,0),srgb(150,142,130),.45); D['bmarb']=M.done()
    # 梁与天花
    M=M_('Beam',.7).col(srgb(182,156,126)); d,r=M.tex('brown_planks_09',1.7); M.mix(M.noise(1,6,.4,.7,M.scaled(1.2,1.2,9)),srgb(142,112,84),.5); M.tint(d,.25,.35); M.mix(M.noise(1.1,5,.5,.75),srgb(124,92,64),.35); D['beam']=M.done()
    M=M_('Coffer',.9).col(srgb(150,130,104)); X,Y,Z=sep(M,M.pos); f=lambda v,s: M.math('ABSOLUTE',M.math('SUBTRACT',M.math('FRACT',M.math('MULTIPLY',v,1/s)),.5)); a,b=f(X,1.02),f(Y,1.075); mx=M.math('MAXIMUM',a,b); M.mix(M.rng(mx,.36,.37),srgb(112,56,38),.8); M.mix(M.rng(mx,.40,.41),srgb(196,160,104),.9); M.mix(M.rng(mx,.43,.44),srgb(62,82,84),.8); M.mix(M.rng(mx,.465,.47),srgb(104,72,48),1.); q=M.math('ADD',a,b); M.mix(M.rng(q,.17,.16),srgb(188,146,84),.85); M.mix(M.rng(q,.09,.08),srgb(120,54,36),.9); M.mix(M.noise(70,3,.45,.75),srgb(92,66,44),.35); D['coffer']=M.done()
    M=M_('Amber',.75).col(srgb(216,168,80)); M.mix(M.noise(.30,3,.3,.75),srgb(202,148,62),.35); M.mix(M.noise(9,8,.45,.75),srgb(228,184,104),.22); d,_=M.tex('plastered_wall_04',3.4); M.tint(d,.26,.9); M.mix(M.noise(24,5,.5,.7),srgb(188,136,58),.28); M.bump(M.noise(22,5,0,1),.012,.8); D['amber']=M.done()
    M=M_('PlasterW',.75).col(srgb(226,218,202)); d,r=M.tex('painted_plaster_wall',2.4); M.tint(d,.40,.7); M.bump(M.grey(d),.006,.4); D['plw']=M.done()
    M=M_('Walnut',.32).col(srgb(92,54,32)); M.mix(M.noise(1,8,.35,.7,M.scaled(3,3,38)),srgb(52,28,17),.75); M.b.inputs['Coat Weight'].default_value=.35; M.b.inputs['Coat Roughness'].default_value=.18; D['walnut']=M.done()
    M=M_('SeatLeather',.42); d,r=M.tex('brown_leather',.8); M.col(srgb(172,118,64)); M.tint(d,.065,.6); M.mix(M.noise(5,6,.5,.75),srgb(118,74,40),.45); oi=M.N.new('ShaderNodeObjectInfo'); M.mix(M.rng(oi.outputs['Random'],.35,1),srgb(112,68,38),.45); M.bump(M.grey(d),.0025,.6); M.bump(M.noise(5,4,0,1),.018,.8); D['leather']=M.done()
    a=np.zeros((120,170,3)); a[:]=(16,34,72); a[104:]=(214,220,228); q=np.random.default_rng(5)
    for r in range(9):
        y=8+r*10.5
        for x0,x1 in((6,30),(38,38+int(q.integers(30,58))),(108,126),(134,134+int(q.integers(12,28)))): m=q.random((5,x1-x0))>.28; a[int(y):int(y)+5,x0:x1][m]=(232,226,190) if r%2 else (190,214,240)
    M=M_('Timetable',.3); t=M.N.new('ShaderNodeTexImage'); t.image=img('tt',a); t.interpolation='Cubic'; X,Y,Z=sep(M,M.pos); c2=M.N.new('ShaderNodeCombineXYZ'); M.l.new(M.math('MULTIPLY',M.math('SUBTRACT',X,8.6-1.9),1/1.29),c2.inputs[0]); M.l.new(M.math('MULTIPLY',M.math('SUBTRACT',Z,3.4),1/.85),c2.inputs[1]); M.l.new(c2.outputs[0],t.inputs[0]); M.l.new(t.outputs[0],M.b.inputs['Emission Color']); M.b.inputs['Emission Strength'].default_value=1.0; M.cur=t.outputs[0]; D['tt']=M.done()
    def em(n,c,s): M=M_(n,.5).col(c); M.b.inputs['Emission Color'].default_value=c; M.b.inputs['Emission Strength'].default_value=s; D[n]=M.done()
    for i,c in enumerate(((168,52,40),(210,170,70),(60,96,80),(226,216,196),(70,90,130),(150,96,54))): D['g%d'%i]=M_('Goods%d'%i,.4).col(srgb(*c)).done()
    M=M_('far',.5); X,Y,Z=sep(M,M.pos); M.col(srgb(226,234,244)); M.mix(M.math('MULTIPLY',M.rng(Z,1.9,1.4),M.noise(1.1,4,.42,.6)),srgb(92,96,92),.8); M.mix(M.rng(Z,.75,.6),srgb(170,150,124),.9); M.l.new(M.cur,M.b.inputs['Emission Color']); M.b.inputs['Emission Strength'].default_value=.55; D['far']=M.done(); 
    for nm,ro,st,pn in(('gard',PG,1.0,'bloem_olive_house'),('far',PF,1.3,'pergola_walkway')):
        M=M_(nm,.5); e_=M.N.new('ShaderNodeTexEnvironment'); e_.image=bpy.data.images.load(os.path.join(TEX,'pano_'+pn+'.jpg'),check_existing=True); mp=M.N.new('ShaderNodeMapping'); mp.vector_type='POINT'; mp.inputs['Rotation'].default_value=(0,0,ro); iv=M.scaled(-1,-1,-1,M.geo.outputs['Incoming']); M.l.new(iv,mp.inputs[0]); M.l.new(mp.outputs[0],e_.inputs[0]); em_=M.N.new('ShaderNodeEmission'); em_.inputs[1].default_value=st; M.l.new(e_.outputs[0],em_.inputs[0]); M.l.new(em_.outputs[0],M.N['Material Output'].inputs[0]); D[nm]=M.m
    em('shopt',srgb(232,196,140),.35); G=M_('dglass',.05,0,.7).col(srgb(24,20,17)); G.b.inputs['Emission Color'].default_value=srgb(150,104,62); G.l.new(G.rng(G.noise(1.5,3,.3,.75),0,1,.0,.09),G.b.inputs['Emission Strength']); D['dglass']=G.done(); em('shop',srgb(196,150,100),.20); em('shade',srgb(255,222,180),2.3); mm=D['shade']; lw=mm.node_tree.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; mr=mm.node_tree.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=2.7; mr.inputs[4].default_value=.55; ns=mm.node_tree.nodes.new('ShaderNodeTexNoise'); ns.inputs[2].default_value=2.2; ml=mm.node_tree.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; m2=mm.node_tree.nodes.new('ShaderNodeMapRange'); m2.inputs[1].default_value=.3; m2.inputs[2].default_value=.7; m2.inputs[3].default_value=.55; m2.inputs[4].default_value=1.25; g_=mm.node_tree.nodes.new('ShaderNodeNewGeometry'); k_=mm.node_tree.links; k_.new(lw.outputs['Facing'],mr.inputs[0]); k_.new(g_.outputs['Position'],ns.inputs[0]); k_.new(ns.outputs[0],m2.inputs[0]); k_.new(mr.outputs[0],ml.inputs[0]); k_.new(m2.outputs[0],ml.inputs[1]); k_.new(ml.outputs[0],mm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']); em('daywin',srgb(222,234,250),.85); em('screen',srgb(60,104,168),1.1); em('lit',srgb(255,226,180),1.3); em('txt',srgb(255,250,235),1.6)
def cat(n,parts,mats_,bev=0):
    """把若干方块/网格合成一个可实例化的网格"""
    v=[];f=[];mi=[]
    for p,m in parts:
        if len(p)==6: x0,x1,y0,y1,z0,z1=p; pv=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; pf=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        else: pv,pf=p
        k=len(v); v+=pv; f+=[tuple(i+k for i in q) for q in pf]; mi+=[m]*len(pf)
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); [me.materials.append(m) for m in mats_]; me.polygons.foreach_set('material_index',mi); me.update()
    if bev:
        import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.bevel(b,geom=[e for e in b.edges],offset=bev,segments=3,affect='EDGES',profile=.6); b.to_mesh(me); b.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.7)
    return me
def cyl(r0,r1,z0,z1,n=24,cx=0,cy=0,cap=False,a0=0,a1=2*math.pi):
    a=np.linspace(a0,a1,n+1); v=[(cx+r*math.cos(t),cy+r*math.sin(t),z) for r,z in((r0,z0),(r1,z1)) for t in a]; f=[(i,i+1,n+2+i,n+1+i) for i in range(n)]
    if cap: f+=[tuple(range(n))[::-1],tuple(range(n+1,2*n+1))]
    return v,f
def bar(p,q,r,n=6):
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); x=d.cross(Vector((.3,.9,.1))).normalized(); y=d.cross(x); v=[tuple(c+(x*math.cos(t)+y*math.sin(t))*r) for c in(p,q) for t in np.linspace(0,2*math.pi,n,endpoint=False)]; return v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
def side(n,outer,holes,x,th,m):
    """平行于 Y 轴的墙：轮廓 (y,z)，厚度朝外"""
    s=1 if x>0 else -1; o=wall(n,outer,holes,0,th,m); o.matrix_world=(Matrix.Translation((x,0,0))@Matrix.Rotation(math.pi/2,4,'Z')@(Matrix.Scale(-1,4,(0,1,0)) if s>0 else Matrix.Identity(4)))@o.matrix_world; return o
def chandelier(D):
    P=[]; ng=20
    for i in range(ng):
        a=2*math.pi*i/ng; b=2*math.pi*(i+1)/ng; g=.018
        P.append((cyl(1.50,1.38,.0,.42,2,a0=a+g,a1=b-g),0)); P.append((cyl(1.36,.86,-.03,-.30,2,a0=a+g,a1=b-g),0))
        c,s=math.cos(a),math.sin(a); P.append((bar((1.52*c,1.52*s,-.04),(1.40*c,1.40*s,.52),.020),1)); P.append((bar((1.50*c,1.50*s,-.04),(.84*c,.84*s,-.33),.018),1))
        if i%2==0: P.append((bar((1.40*c,1.40*s,.50),(.30*c,.30*s,2.1),.012),1))
    for r,z,h in((1.54,-.07,.07),(1.43,.42,.10),(.86,-.36,.07),(.30,2.05,.22)): P.append((cyl(r,r,z,z+h,48),1)); P.append((cyl(r-.06,r-.06,z,z+h,48),1)); v,f=cyl(r-.06,r,z,z,48); P.append(((v,f),1)); v,f=cyl(r-.06,r,z+h,z+h,48); P.append(((v,f),1))
    P.append((cyl(.80,.10,-.34,-.50,32),0)); P.append((cyl(.10,.02,-.50,-.66,16),1)); P.append((cyl(.03,.03,2.2,4.6,10),1))
    P.append((cyl(.62,.62,-.02,.5,24),0)); me=cat('Chand',P,[D['shade'],D['bronze']]); me.shade_smooth(); me.set_sharp_from_angle(angle=.5); return me
def lantern(D):
    P=[(cyl(.17,.17,0,.95,20),0),(cyl(.23,.23,-.10,.0,24,cap=True),1),(cyl(.23,.20,.95,1.08,24,cap=True),1),(cyl(.12,.05,1.08,1.30,20,cap=True),1),(cyl(.012,.012,1.3,5.2,8),1)]+[(bar((.20*math.cos(t),.20*math.sin(t),0),(.20*math.cos(t),.20*math.sin(t),.95),.011),1) for t in np.linspace(0,2*math.pi,8,endpoint=False)]; me=cat('Lantern',P,[D['shade'],D['bronze']]); me.shade_smooth(); me.set_sharp_from_angle(angle=.5); return me
def seat(D):
    """单座：木框扶手椅，面向 +X"""
    w=.78; A=cat('SeatWood',[((-.05,.70,-w/2,-w/2+.055,.0,.66),0),((-.05,.70,w/2-.055,w/2,.0,.66),0),((-.09,-.03,-w/2,w/2,.0,1.10),0),((-.03,.62,-w/2+.05,w/2-.05,.10,.26),0),((-.11,.0,-w/2-.005,w/2+.005,1.08,1.15),0),((.0,.74,-w/2-.012,-w/2+.067,.655,.70),0),((.0,.74,w/2-.067,w/2+.012,.655,.70),0)],[D['walnut']],.012)
    B=cat('SeatPad',[((.06,.64,-w/2+.062,w/2-.062,.26,.45),0),((-.03,.10,-w/2+.062,w/2-.062,.44,.76),0),((-.03,.085,-w/2+.062,w/2-.062,.77,1.07),0)],[D['leather']],.045); return A,B
def build(D):
    mats(D); W=D['iw']; ic=newcol('Inner')
    # —— 地面 ——
    box('FloorT',-VX,VX,.62,AY1,-.12,.012,D['terra']); box('FloorW',-WX,WX,AY1,WY1+16,-.12,.012,D['terra']); box('RunnerF',-1.7,1.7,1.2,WY1+8,-.05,.016,D['runner'])
    for s in(-1,1):
        box('FBand',min(s*1.7,s*1.86),max(s*1.7,s*1.86),1.2,WY1+8,-.05,.0155,D['bmarb']); box('FBord',min(s*(WX-1.1),s*(WX-.7)),max(s*(WX-1.1),s*(WX-.7)),AY1+1,WY1-1,-.05,.014,D['bmarb'])
    for y in(6.2,16.2):
        for s in(-1,1): box('FBand2',min(s*1.86,s*8.2),max(s*1.86,s*8.2),y,y+.42,-.05,.014,D['bmarb'])
    for s in(-1,1): box('FBand3',min(s*7.8,s*8.2),max(s*7.8,s*8.2),6.62,16.2,-.05,.014,D['bmarb'])
    # —— 低门厅（1.2~4.45m，进门先压低） ——
    box('VestCeil',-VX,VX,1.2,VY0+.25,3.62,3.95,D['plw']); [box('VestS',min(s*7,s*7.2),max(s*7,s*7.2),1.2,VY0,.0,3.7,W) for s in(-1,1)]
    for x in(-4.6,0,4.6): box('VestL',x-.9,x+.9,2.2,2.6,3.595,3.63,D['shade'])
    wall('VFrontU',[(-VX,3.62),(VX,3.62),(VX,VH),(-VX,VH)],[],VY0,VY0+.25,W); [box('VFrontL',min(s*7,s*VX),max(s*7,s*VX),VY0,VY0+.25,0,3.62,W) for s in(-1,1)]
    # —— 入口厅 ——
    for s in(-1,1):
        hole=arch(11.4,3.1,10.6,.02,40); side('VSide',[(VY0,0),(VY1,0),(VY1,VH),(VY0,VH)],[hole],s*(VX-.62),.45,W)
        A=arch(11.4,3.1,10.6,0,40); B=arch(11.4,3.42,10.92,0,40); mk=lambda P,x:[(x,y,z) for y,z in P]; k=len(A); x0=s*(VX-.65); x1=s*(VX-.13)
        mesh('VRim',mk(B,x0)+mk(A,x0),[(i,i+1,k+i+1,k+i) for i in range(k-1)],D['plw']); mesh('VRimE',mk(B,x0)+mk(B,x0+s*.05),[(i,i+1,k+i+1,k+i) for i in range(k-1)],D['plw']); mesh('VRev',mk(arch(11.4,3.07,10.57,0,40),x0)+mk(arch(11.4,3.07,10.57,0,40),x1),[(i,i+1,k+i+1,k+i) for i in range(k-1)],D['plw'])
        mesh('VGlass',mk(A,x1),[tuple(range(k))],D['gard'])
        for q in np.linspace(-3.1,3.1,9)[1:-1]: h=7.5+math.sqrt(max(0,3.1**2-q*q)); t=.05 if abs(abs(q)-.775)<.1 else .025; box('VM',min(x1,x1-s*.12),max(x1,x1-s*.12),11.4+q-t,11.4+q+t,0,h,D['bronze'])
        for z in(1.0,2.7,3.0,4.1,5.2,6.3,7.5,8.6,9.6): hw=3.1 if z<=7.5 else math.sqrt(max(0,3.1**2-(z-7.5)**2)); t=.09 if z in(2.7,7.5) else .025; box('VMh',min(x1,x1-s*.12),max(x1,x1-s*.12),11.4-hw,11.4+hw,z-t,z+t,D['bronze'])
    box('VCeil',-VX,VX,VY0,VY1,VH,VH+.2,D['coffer'])
    for y in np.linspace(VY0+1.0,VY1-1.0,5): box('VBeam',-VX,VX,y-.24,y+.24,VH-.62,VH,D['beam'],.03); [box('VCorb',min(s*(VX-.62),s*(VX-1.6)),max(s*(VX-.62),s*(VX-1.6)),y-.18,y+.18,VH-1.05,VH-.6,D['beam'],.03) for s in(-1,1)]
    for x in np.linspace(-6.5,6.5,5): box('VBeam2',x-.12,x+.12,VY0,VY1,VH-.32,VH,D['beam'])
    L=lantern(D); instance(L,[(s*5.0,y,7.4) for s in(-1,1) for y in(7.4,15.4)],col=ic,n='Lantern'); C=chandelier(D); instance(C,[(0,11.4,9.4)],col=ic,n='Chand')
    # —— 琥珀色深拱 ——
    A=arch(0,6.9,12.2,.0,60); B=arch(0,5.0,10.5,.0,60); wall('ArchN',[(-VX,.0),(VX,.0),(VX,VH),(-VX,VH)],[arch(0,6.9,12.2,.001,60)],VY1,VY1+.3,W)
    A3=arch(0,7.3,12.6,0,60); loft('ArRim',A3,VY1-.05,A,VY1-.05,D['plw'],False); loft('ArRimE',A3,VY1-.05,A3,VY1+.02,D['plw'])
    up=lambda P,z0:[(x,max(z,z0)) for x,z in P]; dn=lambda P,z1:[(x,min(z,z1)) for x,z in P]; loft('ArAmb',up(A,3.9),VY1+.3,up(B,3.9),AY1-.5,D['amber']); An=arch(0,6.87,12.17,0,60); Bn=arch(0,4.97,10.47,0,60); loft('ArRimN',An,VY1-.06,An,VY1+.32,D['plw'],False); loft('ArRimF',Bn,AY1-.52,Bn,AY1+.36,D['plw'],False)
    for s in(-1,1):                                            # 拱脚两侧的店面
        v=[(s*6.9,VY1+.3,0),(s*5.0,AY1-.5,0),(s*5.0,AY1-.5,3.9),(s*6.9,VY1+.3,3.9)]; mesh('ShopWall',v,[(0,1,2,3)],W); d=np.array([-1.9*s,5.2]); Lh=np.hypot(*d); an=math.atan2(5.2,-1.9*s)
        T=Matrix.Translation((s*6.9,VY1+.3,0))@Matrix.Rotation(an,4,'Z'); sg=s
        bx=lambda n,a,b,e0,e1,z0,z1,m,bv=.006: setattr(box(n,a,b,min(sg*e0,sg*e1),max(sg*e0,sg*e1),z0,z1,D[m],bv),'matrix_world',T)
        a0,b0=.62,Lh-.62; bx('Shop',a0,b0,.0,.03,.0,2.95,'walnut'); bx('ShopT',a0-.14,b0+.14,.0,.22,2.95,3.22,'walnut',.015); bx('ShopT2',a0-.18,b0+.18,.0,.27,3.22,3.29,'bronze',.01)
        for a in(a0-.09,b0-.09): bx('ShopP',a,a+.18,.0,.16,.0,2.95,'walnut',.012)
        ws=(b0-a0-.18)/4
        for i in range(4):
            q=a0+.09+i*ws; bx('SGl',q+.13,q+ws-.13,.035,.045,.62,2.38,'dglass',0)
            for a,b in((q+.015,q+.13),(q+ws-.13,q+ws-.015)): bx('SSt',a,b,.03,.085,.02,2.50,'walnut')
            for z0,z1 in((.02,.24),(.50,.62),(2.38,2.50)): bx('SRl',q+.13,q+ws-.13,.03,.085,z0,z1,'walnut')
            bx('SPn',q+.17,q+ws-.17,.03,.065,.28,.46,'walnut',.02); bx('STr',q+.06,q+ws-.06,.035,.045,2.60,2.86,'shopt',0); bx('SMu',q+ws/2-.012,q+ws/2+.012,.04,.07,.62,2.38,'bronze',0)
            if i in(1,2): h=q+ws-.075 if i==1 else q+.075; bx('SHd',h-.012,h+.012,.12,.145,.95,1.40,'bronze'); [bx('SHb',h-.010,h+.010,.08,.13,z,z+.03,'bronze',0) for z in(1.0,1.32)]
    wall('ArchF',[(-WX-.5,.0),(WX+.5,.0),(WX+.5,EH),(0,RH+.1),(-WX-.5,EH)],[arch(0,5.0,10.5,.001,60)],AY1,AY1+.3,W); B2=arch(0,5.4,10.9,0,60); loft('ArRimB',B2,AY1+.34,B,AY1+.34,D['plw'],False)
    # —— 候车大厅 ——
    yc=[AY1+4.3+8.6*i for i in range(5)]; gap=[AY1+8.6*i for i in range(6)]
    for s in(-1,1):
        hs=[[(c-1.25,4.0),(c+1.25,4.0),(c+1.25,9.1),(c-1.25,9.1)] for c in [y+q for y in yc for q in(-1.95,1.95)]]; side('WSide',[(AY1,0),(WY1,0),(WY1,EH),(AY1,EH)],hs,s*WX,.75,W)
        for c in [y+q for y in yc for q in(-1.95,1.95)]:
            xa,xb=s*(WX-.03),s*(WX+.75)
            for q in((c-1.40,c-1.25,3.97,9.10),(c+1.25,c+1.40,3.97,9.10),(c-1.40,c+1.40,9.1,9.25)): box('WRim',min(xa,s*WX+s*.1),max(xa,s*WX+s*.1),*q,D['plw'])
            for q in((c-1.26,c-1.235),(c+1.235,c+1.26)): box('WRev',min(xa,xb),max(xa,xb),*q,4.0,9.1,D['plw'])
            box('WSill',min(xa-s*.08,xb),max(xa-s*.08,xb),c-1.35,c+1.35,3.94,4.02,D['plw']); xm=s*(WX+.5)
            for q in(-.62,0,.62): box('WM',xm-.03,xm+.03,c+q-.022,c+q+.022,4.0,9.1,D['bronze'])
            for z in np.linspace(4,9.1,7)[1:-1]: box('WMh',xm-.03,xm+.03,c-1.25,c+1.25,z-.022,z+.022,D['bronze'])
            l=bpy.data.lights.new('Portal','AREA'); l.shape='RECTANGLE'; l.size=2.4; l.size_y=5.0; l.cycles.is_portal=True; o=link(bpy.data.objects.new('Portal',l),ic); o.location=(s*(WX+.70),c,6.55); o.rotation_euler=(math.pi/2,0,s*math.pi/2)
    k=(RH-EH)/WX; an=math.atan(k); sl=math.hypot(WX,RH-EH)
    for s in(-1,1):
        mesh('WCeil',[(s*(WX+.8),AY1,EH-.8*k),(s*(WX+.8),WY1,EH-.8*k),(0,WY1,RH),(0,AY1,RH)],[(0,1,2,3)],D['coffer']); mesh('WRoof',[(s*(WX+1.3),AY1-2,EH+.1),(s*(WX+1.3),WY1+17,EH+.1),(0,WY1+17,RH+.6),(0,AY1-2,RH+.6)],[(0,1,2,3)],D['roof'])
        def rb(y0,y1,x0,x1,h,dn_):   # 沿坡构件（局部 x 沿坡面由檐向脊）
            o=box('Raft',x0,x1,y0,y1,-h-dn_,-dn_,D['beam'],.02); o.matrix_world=Matrix.Translation((s*WX,0,EH))@(Matrix.Rotation(math.pi,4,'Z') if s>0 else Matrix.Identity(4))@Matrix.Rotation(-an,4,'Y'); return o
        for y in gap+yc:
            m=y in gap; hw=.30 if m else .17; f=(lambda a:-a) if s>0 else (lambda a:a); a,b=sorted((f(y-hw),f(y+hw))); rb(a,b,-.2,sl,.62 if m else .36,0)
        for q in np.arange(1.25,sl,1.42): a,b=sorted((f(AY1),f(WY1))); rb(a,b,q-.10,q+.10,.24,0)
        for y in gap:
            for i,(o_,z0,z1) in enumerate(((1.35,EH-.75,EH-.42),(.95,EH-1.10,EH-.74),(.55,EH-1.5,EH-1.09))): box('Corb',min(s*WX,s*(WX-o_)),max(s*WX,s*(WX-o_)),y-.25,y+.25,z0,z1,D['beam'],.03)
        box('Plate',min(s*WX,s*(WX-.30)),max(s*WX,s*(WX-.30)),AY1,WY1,EH-.46,EH-.12,D['beam'],.02)
    box('RidgeB',-.22,.22,AY1,WY1,RH-.62,RH-.05,D['beam'],.02)
    instance(C,[(s*5.6,y,7.6) for s in(-1,1) for y in yc],col=ic,n='Chand')
    # 尽头：通往站台
    wall('EndW',[(-WX-.5,0),(WX+.5,0),(WX+.5,EH),(0,RH+.1),(-WX-.5,EH)],[[(-5.6,.001),(5.6,.001),(5.6,4.3),(-5.6,4.3)]],WY1,WY1+.4,W)
    for s in(-1,1): box('EndP',min(s*5.6,s*5.95),max(s*5.6,s*5.95),WY1-.08,WY1+.1,0,4.65,D['bmarb']); box('EndSide',min(s*5.6,s*5.8),max(s*5.6,s*5.8),WY1+.4,WY1+16,0,4.4,D['plw']); box('Scr',min(s*6.6,s*10.6),max(s*6.6,s*10.6),WY1-.25,WY1-.05,3.3,4.35,D['walnut']); [box('ScrL',(6.7 if s>0 else -10.07)+i*1.29,(6.7 if s>0 else -10.07)+i*1.29+1.25,WY1-.27,WY1-.24,3.4,4.25,D['tt']) for i in range(3)]
    box('EndT',-5.95,5.95,WY1-.08,WY1+.1,4.3,4.65,D['bmarb']); box('EndC',-5.6,5.6,WY1+.4,WY1+16,4.4,4.5,D['plw']); box('EndB',-5.6,5.6,WY1+15.8,WY1+16,0,4.4,D['plw']); [box('EndG',x-1.2,x+1.2,WY1+15.7,WY1+15.79,.1,3.2,D['far']) for x in(-3.8,0,3.8)]; [box('EndM',x+q-.05,x+q+.05,WY1+15.55,WY1+15.7,.0,3.3,D['bronze']) for x in(-3.8,0,3.8) for q in(-1.2,0,1.2)]; [box('EndMh',x-1.2,x+1.2,WY1+15.55,WY1+15.7,z-.06,z+.06,D['bronze']) for x in(-3.8,0,3.8) for z in(.2,1.05,2.5,3.25)]; [box('EndBn',x-.5,x+.5,WY1+5+i*3,WY1+5.05+i*3,3.3,3.9,D['tt']) for i,x in enumerate((-3.4,3.4))]; [box('EndL',-4,4,y,y+.35,4.37,4.41,D['lit']) for y in np.arange(WY1+2,WY1+15,3)]
    import bld; ft=FONT('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf','/System/Library/Fonts/Supplemental/Georgia.ttf'); bld.text('TO TRAINS',(0,WY1-.12,5.15),.62,D['txt'],.03,sp=1.35,font=ft)
    # 座椅：成组背靠背，顺着大厅纵向
    SW,SP=seat(D); P=[];R=[]
    for s in(-1,1):
        for x in(4.7,8.3):
            for g in range(5):
                y0=AY1+2.3+8.0*g; gx_,gy_,gr_=rng.normal(0,.05),rng.normal(0,.12),0.
                for i in range(6):
                    y=y0+.45+i*.79; P+=[(s*x+.10+gx_,y+gy_,.012),(s*x-.10+gx_,y+gy_,.012)]; R+=[gr_,math.pi+gr_]
    instance(SW,P,R,col=ic,n='SeatW'); instance(SP,P,R,col=ic,n='SeatP')
    for s in(-1,1):
        for g in range(4): y=AY1+2.3+8.0*g+6.2; box('Bin',s*4.7-.24,s*4.7+.24,y-.24,y+.24,.012,.95,D['bronze'],.03)
    # 补光：模拟看不见的天花漫反射灯
    for y,e in((11.5,210),(34,60),(56,60)): l=bpy.data.lights.new('Fill','AREA'); l.shape='RECTANGLE'; l.size=9; l.size_y=9 if y<20 else 18; l.energy=e; l.color=(1,.97,.93); o=link(bpy.data.objects.new('Fill',l),ic); o.location=(0,y,8.9 if y>20 else 9.0); o.visible_camera=False; o.visible_glossy=False
    for s_,e in((1,430),(-1,300)):
        for y in(33,46,59): l=bpy.data.lights.new('Day','AREA'); l.shape='RECTANGLE'; l.size=11; l.size_y=4.6; l.energy=e; l.color=(.80,.90,1); o=link(bpy.data.objects.new('Day',l),ic); o.location=(s_*(WX-.12),y,6.6); o.rotation_euler=(math.pi/2-.45,0,s_*math.pi/2); o.visible_camera=False; o.visible_glossy=False
    for s_ in(-1,1):                                           # 拱脚下段：石材护角
        for x,ya,yb in((6.85,VY1-.075,VY1+.335),(4.95,AY1-.535,AY1+.375)): box('LegW',min(s_*x,s_*(x+.49)),max(s_*x,s_*(x+.49)),ya,yb,0,3.55,W); box('LegC',min(s_*(x-.03),s_*(x+.52)),max(s_*(x-.03),s_*(x+.52)),ya-.03,yb+.03,3.55,3.72,D['plw'],.02)
