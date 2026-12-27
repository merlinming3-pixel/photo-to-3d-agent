import bpy,math,numpy as np,os; from lib import *
def mats():
    D={}
    def stucco(n,c,dirt=.5):
        M=M_(n,.88,spec=.3).col(c); X,Y,Z=sep(M,M.pos)
        M.mix(M.noise(.35,6,.35,.7),srgb(214,202,182),.38); M.mix(M.noise(1,6,.56,.78,M.scaled(2.2,2.2,.09)),srgb(150,132,110),.10*dirt).mix(M.noise(.22,3,.60,.62),srgb(218,206,186),.42).mix(M.noise(.5,8,.60,.70),srgb(176,160,138),.35*dirt).mix(M.math('MULTIPLY',M.rng(Z,.9,3.2,1,0),M.noise(1.6,7,.42,.66)),srgb(134,112,90),.55*dirt)      # 雨痕
        M.mix(M.noise(7,5,.55,.8),srgb(200,188,168),.30); M.mix(M.rng(Z,0,5,1,0),srgb(190,172,148),.25*dirt)
        fz=M.math('FRACT',M.math('MULTIPLY',Z,1/.62)); ln=M.rng(M.math('ABSOLUTE',M.math('SUBTRACT',fz,.5)),.480,.5); M.mix(ln,srgb(196,184,164),.07)       # 模板横缝
        
        for zt,dp in((29.2,3.2),(17.0,2.6),(7.3,1.2),(3.6,1.4)):               # 只在檐口/雨篷下方有水渍
            bnd=M.math('MULTIPLY',M.rng(Z,zt-dp,zt,0,1),M.rng(Z,zt,zt+.05,1,0)); M.mix(M.math('MULTIPLY',bnd,M.noise(1,6,.50,.72,M.scaled(3.2,3.2,.10))),srgb(140,120,98),.42*dirt)
        dv=M.N.new('ShaderNodeTexNoise'); dv.inputs['Scale'].default_value=1.3; dv.inputs['Detail'].default_value=6; M.l.new(M.pos,dv.inputs[0]); av=M.N.new('ShaderNodeVectorMath'); av.operation='MULTIPLY_ADD'; M.l.new(dv.outputs['Color'],av.inputs[0]); av.inputs[1].default_value=(1.3,1.3,1.3); M.l.new(M.pos,av.inputs[2]); vc_=M.N.new('ShaderNodeTexVoronoi'); vc_.feature='DISTANCE_TO_EDGE'; vc_.inputs['Scale'].default_value=.26; M.l.new(av.outputs[0],vc_.inputs[0]); ck=M.math('MULTIPLY',M.rng(vc_.outputs[0],.0006,.0022,1,0),M.noise(.35,3,.50,.60)); M.mix(ck,srgb(150,134,114),.55)
        tx,_=M.tex('plastered_wall_04',4.1); t2,_=M.tex('white_stucco_02',1.9); M.tint(tx,.27,.75); M.tint(t2,.45,.45); M.ao(1.0,srgb(150,128,104),.45*dirt); M.bump(M.grey(t2),.010,.6); M.bump(ln,.003,-.25); M.bump(M.noise(48,6,0,1),.010,.8); M.bump(M.noise(9,5,0,1),.022,.7); M.bump(M.noise(1.3,3,0,1),.09,.5); M.l.new(M.rng(M.noise(1.1,6),0,1,.76,.96),M.b.inputs['Roughness']); return M.done()
    D['stucco']=stucco('Stucco',srgb(230,222,206)); D['tan']=(lambda M:(M.mix(M.noise(1.2,6),srgb(146,94,60),.55),M.mix(M.noise(9,5,.5,.75),srgb(196,140,92),.25),M.ao(.7,srgb(84,44,24),.5),M.bump(M.noise(26,6,0,1),.008,.5),M.done())[-1])(M_('Tan',.85).col(srgb(178,122,82)))
    D['brown']=(lambda M:(M.mix(M.noise(2,6),srgb(92,52,36),.5),M.bump(M.noise(30,5,0,1),.006,.5),M.done())[-1])(M_('Brown',.6).col(srgb(122,72,50)))
    # 屋瓦：每片随机色
    M=M_('RoofTile',.82).col(srgb(176,92,62)); oi=M.N.new('ShaderNodeObjectInfo'); vc=M.N.new('ShaderNodeVertexColor'); vc.layer_name='R'; r=sep(M,vc.outputs[0])
    M.mix(r[0],srgb(196,120,84),.8); M.mix(M.rng(r[1],.55,1),srgb(126,62,46),.8); M.mix(M.rng(r[2],.8,1),srgb(206,158,124),.7); M.mix(M.noise(3,6,.45,.75),srgb(104,72,58),.45); M.bump(M.noise(40,5,0,1),.006,.5); D['roof']=M.done()
    # 横纹石材门柱（深浅相间）
    M=M_('Strip',.5).col(srgb(176,124,90)); X,Y,Z=sep(M,M.pos); w=M.rng(M.math('FRACT',M.math('MULTIPLY',Z,1/.62)),.495,.505); M.mix(w,srgb(116,64,48),.92); M.mix(M.noise(3.5,8,.42,.68),srgb(206,166,130),.30); M.mix(M.noise(26,4,.55,.75),srgb(84,50,38),.35); vj=M.rng(M.math('ABSOLUTE',M.math('SUBTRACT',M.math('FRACT',M.math('MULTIPLY',X,1/.65)),.5)),.488,.496); M.mix(vj,srgb(70,40,28),.7); M.mix(M.rng(M.math('FRACT',M.math('MULTIPLY',Z,1/.31)),.965,.985),srgb(70,40,28),.8); D['strip']=M.done()
    # 踢脚瓷砖
    M=M_('Dado',.38).col(srgb(126,66,42)); br=M.N.new('ShaderNodeTexBrick'); X,Y,Z=sep(M,M.pos); cb=M.N.new('ShaderNodeCombineXYZ'); M.l.new(M.math('ADD',X,Y),cb.inputs[0]); M.l.new(Z,cb.inputs[1]); M.l.new(cb.outputs[0],br.inputs[0]); br.offset=0; br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=.3; br.inputs['Row Height'].default_value=.3; br.inputs['Mortar Size'].default_value=.006; br.inputs['Color1'].default_value=srgb(136,72,46); br.inputs['Color2'].default_value=srgb(110,56,38); br.inputs['Mortar'].default_value=srgb(74,52,42); M.cur=br.outputs[0]; M.mix(M.noise(3,5),srgb(90,48,34),.35); M.bump(br.outputs['Fac'],.004,-1); D['dado']=M.done()
    # 蓝白花砖：程序画的几何图案
    n=512; g=(np.arange(n)+.5)/n*2-1; U,V=np.meshgrid(g,g); rr=np.hypot(U,V); th=np.arctan2(V,U); im=np.ones((n,n,3))*np.array([184,192,192.]); blue=np.array([34,66,116.]); teal=np.array([78,108,126.]); dark=np.array([30,46,84.]); ochre=np.array([140,116,84.])
    star=np.minimum(np.maximum(abs(U),abs(V)),(abs(U)+abs(V))/2**.5); im[star<.86]=blue; im[star<.74]=[188,196,196]; pet=abs(np.cos(2*th))**.7*.66; im[(rr<pet)]=blue; im[rr<abs(np.cos(2*th))**.9*.46]=teal; im[rr<.17]=ochre; im[rr<.09]=dark
    cr=np.hypot(abs(U)-1,abs(V)-1); im[cr<.42]=teal; im[cr<.30]=[188,196,196]; im[cr<.18]=dark; im[(abs(U)>.985)|(abs(V)>.985)]=[96,94,90]
    ig=bpy.data.images.new('tile',n,n); ig.pixels.foreach_set(np.concatenate([im/255,np.ones((n,n,1))],2).astype(np.float32).ravel()); ig.pack()
    M=M_('Azulejo',.22); t=M.N.new('ShaderNodeTexImage'); t.image=ig; M.l.new(M.tc.outputs['UV'],t.inputs[0]); M.cur=t.outputs[0]; M.mix(M.noise(2.5,5,.45,.75),srgb(96,92,84),.40); M.bump(M.noise(18,4,0,1),.003,.4); M.bump(t.outputs[0],.006,.6); D['tile']=M.done()
    D['bronze']=(lambda M:(M.mix(M.noise(4,6),srgb(104,80,56),.28),M.bump(M.noise(1,3,0,1,M.scaled(220,220,3)),.0006,.5),M.l.new(M.rng(M.noise(6,6,.35,.7),0,1,.26,.46),M.b.inputs['Roughness']),M.done())[-1])(M_('Bronze',.34,.85).col(srgb(146,116,82)))
    L_=M_('LampIn',.5).col(srgb(255,236,205)); L_.b.inputs['Emission Color'].default_value=srgb(255,214,160); L_.b.inputs['Emission Strength'].default_value=11; D['lampin']=L_.done()
    G_=M_('Clear',.04); tr_=G_.N.new('ShaderNodeBsdfTransparent'); gs_=G_.N.new('ShaderNodeBsdfGlossy'); gs_.inputs['Roughness'].default_value=.03; fr_=G_.N.new('ShaderNodeFresnel'); fr_.inputs[0].default_value=1.52; mm_=G_.N.new('ShaderNodeMixShader'); G_.l.new(fr_.outputs[0],mm_.inputs[0]); G_.l.new(tr_.outputs[0],mm_.inputs[1]); G_.l.new(gs_.outputs[0],mm_.inputs[2]); G_.l.new(mm_.outputs[0],G_.N['Material Output'].inputs[0]); D['clear']=G_.m
    D['lat']=M_('Lattice',.5).col(srgb(158,96,66)).done(); D['steel']=M_('DarkSteel',.5,.4).col(srgb(40,38,36)).done(); D['letters']=(lambda M:(M.b.inputs['Emission Color'].__setattr__('default_value',srgb(255,222,160)),M.b.inputs['Emission Strength'].__setattr__('default_value',.22),M.done())[-1])(M_('Letters',.38,.35).col(srgb(250,222,164)))
    M=M_('Glass',.06,0,.8).col(srgb(18,22,26)); M.bump(M.noise(.9,2,0,1),.02,.25); M.b.inputs['Coat Weight'].default_value=.6; D['glass']=M.done()
    M=M_('GlassWarm',.08,0,.8).col(srgb(20,22,24)); M.b.inputs['Coat Weight'].default_value=.7; M.b.inputs['Emission Color'].default_value=srgb(226,190,150); X,Y,Z=sep(M,M.pos); M.l.new(M.math('MULTIPLY',M.rng(Z,0,13,.42,.06),M.noise(.18,2,.2,.8)),M.b.inputs['Emission Strength']); wn=M.N.new('ShaderNodeTexWhiteNoise'); fl=M.N.new('ShaderNodeVectorMath'); fl.operation='FLOOR'; M.l.new(M.scaled(1/.97,0,1/.82),fl.inputs[0]); M.l.new(fl.outputs[0],wn.inputs[0]); sb=M.N.new('ShaderNodeVectorMath'); sb.operation='MULTIPLY_ADD'; M.l.new(wn.outputs['Color'],sb.inputs[0]); sb.inputs[1].default_value=(.022,.0,.022); sb.inputs[2].default_value=(-.011,0,-.011); ad=M.N.new('ShaderNodeVectorMath'); M.l.new(M.geo.outputs['Normal'],ad.inputs[0]); M.l.new(sb.outputs[0],ad.inputs[1]); nn=M.N.new('ShaderNodeVectorMath'); nn.operation='NORMALIZE'; M.l.new(ad.outputs[0],nn.inputs[0]); M.l.new(nn.outputs[0],M.b.inputs['Normal']); M.l.new(nn.outputs[0],M.b.inputs['Coat Normal']); D['glassw']=M.done()
    D['dark']=(lambda M:(M.mix(M.noise(1.5,5),srgb(48,24,19),.6),M.tint(M.tex('painted_plaster_wall',2.)[0],.40,.8),M.ao(1.4,srgb(30,14,11),.6),M.done())[-1])(M_('Niche',.85).col(srgb(78,38,29)))
    D['white']=M_('WhiteTrim',.7).col(srgb(226,220,208)).done(); D['black']=M_('Black',.6).col(srgb(20,18,17)).done()
    M=M_('Lamp',.5).col(srgb(255,240,214)); M.b.inputs['Emission Color'].default_value=srgb(255,196,120); M.b.inputs['Emission Strength'].default_value=2.2; D['lamp']=M.done()
    return D
def tilestrip(L,D,cover=.245,row=.36):
    """一列筒瓦：沿坡长 L，底瓦凹、盖瓦凸"""
    n=int(math.ceil(L/row)); res=[]
    for var in range(5):
        v=[];f=[];c=[]
        for up,(r0,r1,x0) in enumerate(((.105,.085,0),(.092,.108,cover/2))):
            for i in range(n):
                a=np.linspace(0,math.pi,7); s=len(v); y0,y1=i*row-.03,(i+1)*row+.05; jz,jx=rng.normal(0,.006),rng.normal(0,.005); col=rng.random(3)
                for y,r,lift in((y0,r1 if up else r0,.030),(y1,r0*.95 if up else r1*.95,.0)):
                    for rr in(r,r-.014):
                        for q in a: v.append((x0+jx+rr*math.cos(q),y,(rr*math.sin(q)*.85+.035 if up else .06-rr*math.sin(q)*.6)+lift+jz)); c.append(col)
                for k in range(6): f+=[(s+k,s+k+1,s+14+k+1,s+14+k),(s+k,s+7+k,s+7+k+1,s+k+1)]
        me=bpy.data.meshes.new('TS'); me.from_pydata(v,[],f); me.materials.append(D['roof']); me.shade_smooth(); me.set_sharp_from_angle(angle=.8); me.color_attributes.new('R','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.array(c),np.ones(len(c))].astype(np.float32).ravel()); res.append(me)
    return res
RC=None
def slope(P0,along,W,down,L,D,cover=.245):
    """坡面：P0 檐口起点，along 檐口方向单位向量，down 由屋脊指向檐口的坡向；铺瓦+底板"""
    global RC
    if RC is None or RC.name not in bpy.data.collections: RC=newcol('RoofTiles')
    P0,al,up=Vector(P0),Vector(along).normalized(),-Vector(down).normalized(); nz=al.cross(up).normalized()
    if nz.z<0: nz=-nz
    X=al if al.cross(up).dot(nz)>0 else -al; st=P0 if X==al else P0+al*W; R=Matrix((X,up,nz)).transposed().to_4x4(); T=tilestrip(L,D,cover); k=int(W/cover)
    for i in range(k): o=bpy.data.objects.new('ts',T[rng.integers(5)]); RC.objects.link(o); o.matrix_world=Matrix.Translation(st+X*((i+.25)*W/k))@R
    a,b=P0,P0+al*W; q=[a,b,b+up*L,a+up*L]; mesh('RoofDeck',[tuple(p-nz*.01) for p in q]+[tuple(p-nz*.16) for p in q],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],D['brown'])
def ridge(a,b,D,r=.13):
    a,b=Vector(a),Vector(b); d=b-a; n=max(1,int(d.length/.38)); u=d.normalized(); sd=u.cross(Vector((0,0,1))).normalized(); zz=sd.cross(u); v=[];f=[];c=[]
    for i in range(n):
        s=len(v); col=rng.random(3)
        for t,rr in((i-.05,r*1.06),(i+1.05,r*.94)):
            p=a+d*(t/n)
            for q in np.linspace(-.15,math.pi+.15,9): v.append(tuple(p+sd*(rr*math.cos(q))+zz*(rr*math.sin(q)*.9))); c.append(col)
        f+=[(s+k,s+k+1,s+10+k,s+9+k) for k in range(8)]
    o=mesh('Ridge',v,f,D['roof'],True); o.data.color_attributes.new('R','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.array(c),np.ones(len(c))].astype(np.float32).ravel()); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.02
def text(s,loc,size,m,ext=.03,rot=(math.pi/2,0,0),sp=1.,font=None,off=0.):
    cu=bpy.data.curves.new('T','FONT'); cu.body=s; cu.size=size; cu.extrude=ext; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.space_character=sp; cu.offset=off
    if font: cu.font=font
    o=link(bpy.data.objects.new('Text_'+s,cu)); o.location=loc; o.rotation_euler=rot; cu.materials.append(m); return o
def bigarch(cx,y,w,apex,zb,D,deep,kind):
    """深拱：外缘细边 + 弧形内收(tan) + 内层"""
    A=arch(cx,w,apex,zb,48); st=[(0,0),(.10,.02),(.10,.14),(.22,.55),(.45,.95),(.72,1.22),(.90,1.32)] if kind=='main' else [(0,0),(.09,.02),(.09,.14),(.24,.45),(.46,.75),(.70,.92)]
    rim=arch(cx,w+.16,apex+.16,zb,48); loft('ArchRim',rim,y-.05,A,y-.05,D['tan']); loft('ArchRimS',rim,y+.02,rim,y-.05,D['tan'])
    prev,py=A,y-.05
    for a,b in st[1:]: B=arch(cx,w-a,apex-a,zb,48); loft('Reveal',prev,py,B,y+b,D['tan']); prev,py=B,y+b
    return w-st[-1][0],apex-st[-1][0],y+st[-1][1]
def grid(cx,w,apex,zb,y,nx,dz,D,th=.05,glass='glass'):
    A=arch(cx,w,apex,zb,48); mesh('Glazing',[(x,y+.08,z) for x,z in A],[tuple(range(len(A)))[::-1]],D[glass]); zs=apex-w
    for i in range(1,nx):
        x=cx-w+2*w*i/nx; h=zs+math.sqrt(max(0,w*w-(x-cx)**2)); t=th*(1.9 if i in(nx//3,nx-nx//3) else 1); box('Mull',x-t/2,x+t/2,y-.03,y+.07,zb,h,D['steel'])
    z=zb+dz; k=0
    while z<apex-.2:
        hw=w if z<zs else math.sqrt(max(0,w*w-(z-zs)**2)); k+=1; t=th*(1.9 if k%4==0 else 1); box('Mull',cx-hw,cx+hw,y-.03,y+.07,z-t/2,z+t/2,D['steel']); z+=dz
    loft('Frame',arch(cx,w,apex,zb,48),y-.05,arch(cx,w-.12,apex-.12,zb,48),y-.05,D['steel'])
def build():
    D=mats(); S=D['stucco']
    # ===== 主入口山墙体：宽21，檐19.2，脊21.9，正面 y=0，深 26 =====
    gw,ge,gr=9.95,17.7,20.3; wall('GableFront',[(-gw,0),(gw,0),(gw,ge),(0,gr),(-gw,ge)],[arch(0,4.45,15.5,4.1),[(-2.8,-.0+.001),(2.8,.001),(2.8,3.7),(-2.8,3.7)]],0,.6,S)
    box('GableL',-gw,-gw+.6,.6,26,0,ge,S); box('GableR',gw-.6,gw,.6,26,0,ge,S); wall('GableBack',[(-gw,14.2),(gw,14.2),(gw,ge),(0,gr),(-gw,ge)],[],25.4,26,S)
    sl=math.hypot(gw+.45,(gr-ge)*(gw+.28)/gw); k=(gr-ge)/gw
    for s in(-1,1): slope((s*(gw+.28),-.40,gr+.10-k*(gw+.28)),(0,1,0),26.6,(s,0,-k),sl,D)
    ridge((0,-.45,gr+.26),(0,26.2,gr+.26),D,.16)
    for s in(-1,1): ridge((s*(gw+.42),-.38,gr+.22-k*(gw+.42)),(0,-.38,gr+.24),D,.11); mesh('Verge',[(s*(gw+.02),-.14,ge-.30-k*.02),(0,-.14,gr-.22),(0,-.14,gr+.02),(s*(gw+.02),-.14,ge-.06-k*.02),(s*(gw+.02),.0,ge-.30-k*.02),(0,.0,gr-.22),(0,.0,gr+.02),(s*(gw+.02),.0,ge-.06-k*.02)],[(0,1,2,3),(0,4,5,1),(3,2,6,7)],S)
    # 主拱
    w,ap,y=bigarch(0,0,4.45,15.5,4.1,D,1,'main'); wi=w-.70; loft('TileBand',arch(0,w,ap,4.1,48),y,arch(0,wi,ap-.70,4.1,48),y,D['tile'],False,.70); loft('TileEdge',arch(0,wi+.06,ap-.64,4.1,48),y-.05,arch(0,wi,ap-.70,4.1,48),y-.05,D['tan'])
    loft('Vault',arch(0,wi,ap-.7,4.1,48),y-.05,arch(0,wi,ap-.7,4.1,48),y+2.6,D['dark']); yb=y+2.6
    for q in np.linspace(.45,2.2,4): loft('Rib',arch(0,wi,ap-.7,4.1,48),y+q,arch(0,wi-.12,ap-.82,4.1,48),y+q,D['tan']); loft('Rib',arch(0,wi-.12,ap-.82,4.1,48),y+q,arch(0,wi-.12,ap-.82,4.1,48),y+q+.14,D['tan'])
    a=np.linspace(0,2*math.pi,48,endpoint=False); cz=10.75; ci=lambda r,zc:[(r*math.cos(t),zc+r*math.sin(t)) for t in a]
    lun=np.vstack([np.stack([2.3*np.cos(np.linspace(math.pi,0,40)),5.55+2.3*np.sin(np.linspace(math.pi,0,40))],1)]); wall('Niche',arch(0,wi,ap-.7,4.1,48),[ci(.62,cz),np.vstack([[(-2.3,4.32)],lun,[(2.3,4.32)]])],yb,yb+.2,D['dark'])
    def ring(r0,r1,zc,y0,m,t0=0,t1=2*math.pi):
        t=np.linspace(t0,t1,64); A=[(r0*math.cos(q),zc+r0*math.sin(q)) for q in t]; B=[(r1*math.cos(q),zc+r1*math.sin(q)) for q in t]; loft('Ring',A,y0,B,y0,m); loft('Ring',A,y0+.14,A,y0,m); loft('Ring',B,y0,B,y0+.14,m)
    ring(1.05,.60,cz,yb-.13,D['white']); ring(2.42,2.22,5.55,yb-.13,D['white'],0,math.pi); mesh('Oculus',[(x,yb+.25,z) for x,z in ci(.7,cz)],[tuple(range(48))[::-1]],D['glassw'])
    for t in range(4): q=t*math.pi/4; o=box('OB',-.62,.62,-.03,.03,-.03,.03,D['bronze']); o.location=(0,yb+.12,cz); o.rotation_euler=(0,q,0)
    mesh('LunGlass',[(x,yb+.3,z) for x,z in np.vstack([[(-2.4,4.3)],lun*1.02-[0,.08],[(2.4,4.3)]])],[tuple(range(42))[::-1]],D['dark'])
    for i in range(-18,19):                                   # 菱形花格
        for sg in(-1,1):
            c0=i*.36; pts=[(c0+sg*t_,4.35+t_) for t_ in np.linspace(0,3.9,70) if (c0+sg*t_)**2+max(0,4.35+t_-5.55)**2<2.22**2 and abs(c0+sg*t_)<2.22]
            if len(pts)>2: (x0,z0),(x1,z1)=pts[0],pts[-1]; L=math.hypot(x1-x0,z1-z0); o=box('Lat',0,L,-.05,.05,-.034,.034,D['lat']); o.location=(x0,yb+.06,z0); o.rotation_euler=(0,-math.atan2(z1-z0,x1-x0),0)
    # 雨篷、门、门柱、字
    box('Canopy',-7.0,7.0,-3.0,.2,3.62,3.92,D['brown'],.03); box('CanopyLip',-7.06,7.06,-3.06,-2.9,3.80,3.98,D['bronze'],.02); box('CanopySoffit',-6.8,6.8,-2.85,0,3.58,3.63,D['white'])
    for x in np.linspace(-5.8,5.8,6): box('Down',x-.28,x+.28,-1.7,-1.14,3.54,3.585,D['lamp'])
    fnt=None; lf=FONT('/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf','/System/Library/Fonts/Supplemental/Futura.ttc')
    for p in('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        if os.path.exists(p): fnt=bpy.data.fonts.load(p); break
    text('UNION STATION',(0,-2.95,4.50),.98,D['letters'],.05,sp=1.62,font=lf)
    for x in np.arange(-4.6,4.7,.46): box('LetPost',x-.012,x+.012,-2.93,-2.90,3.92,4.2,D['steel'])
    for s in(-1,1): box('Pilaster',min(s*2.8,s*4.75),max(s*2.8,s*4.75),-.35,.1,0,3.60,D['strip'],.02); box('Lintel',min(0,s*2.8),max(0,s*2.8),.9,1.1,2.9,3.74,D['bronze'])
    for s_ in(-1,1): box('Jamb',min(s_*2.79,s_*3.1),max(s_*2.79,s_*3.1),.55,1.2,0,3.75,D['bronze'])
    for i in range(4):
        if i!=1: box('Pane',-2.8+i*1.4+.05,-2.8+i*1.4+1.35,.97,.985,.05,2.85,D['clear'])
    for i in range(5):
        x=-2.8+i*1.4
        for q in(x,): box('DJ',q-.05,q+.05,.92,1.04,0,2.9,D['bronze'])
        if i<4:
            if i==1: [box('DO',a_+.004,b_-.004,1.068,1.592,c_,d_,D['bronze']) for a_,b_ in((x+.06,x+.11),(x+1.29,x+1.34)) for c_,d_ in((.02,.18),(.95,1.05),(2.72,2.88))]; [box('DOs',a_,b_,y_,y_+.07,.02,2.88,D['bronze']) for a_,b_ in((x+.06,x+.11),(x+1.29,x+1.34)) for y_ in(1.0,1.59)]; [box('DOg',a_,a_+.012,1.05,1.6,.18,2.72,D['clear']) for a_ in(x+.08,x+1.31)]; continue
            for q in(x+.05,x+.655,x+.70): box('DR',q,q+.055,.93,1.02,0,2.9,D['bronze'],.01)
            for zz,h_ in((.02,.22),(2.72,.16)): box('DH',x+.056,x+1.344,.938,1.012,zz+.003,zz+h_-.003,D['bronze'],.01)
            for q in(x+.60,x+.80): (box('Pull',q-.013,q+.013,.855,.88,.9,1.4,D['bronze'],.01),[box('PullB',q-.012,q+.012,.87,.94,z_,z_+.025,D['bronze']) for z_ in(.96,1.31)])
    for s in(-1,1): box('DadoG',min(s*4.75,s*gw),max(s*4.75,s*gw),-.06,.0,0,.95,D['dado']); box('DadoCap',min(s*4.75,s*gw),max(s*4.75,s*gw),-.09,.0,.95,1.03,D['brown'])
    for x in(-6.5,-5.9,4.6,6.0): box('Flood',x,x+.5,-2.6,-2.2,3.92,4.25,D['black'],.04)
    # ===== 钟楼 =====
    tx0,tx1,ty0,ty1=9.2,18.1,1.4,10.3; tc=(tx0+tx1)/2; tyc=(ty0+ty1)/2; box('Tower',tx0,tx1,ty0,ty1,0,29.3,S,.04); box('TowerCap',tx0-.22,tx1+.22,ty0-.22,ty1+.22,29.34,29.62,S,.05); box('TowerCap2',tx0-.06,tx1+.06,ty0-.06,ty1+.06,29.16,29.34,S,.03); box('TowerDado',gw,tx1+.06,ty0-.06,ty1,0,.95,D['dado'])
    nfnt=FONT('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf','/System/Library/Fonts/Supplemental/Georgia.ttf')
    rn=['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']
    def clock(c,ang):
        R=Matrix.Translation(c)@Matrix.Rotation(ang,4,'Z'); 
        for i,r in enumerate(rn):
            q=math.pi/2-i*math.pi/6; o=text(r,(0,0,0),.70,D['black'],.03,font=nfnt,off=.006); o.matrix_world=R@Matrix.Translation((1.80*math.cos(q),-.10,1.80*math.sin(q)))@Matrix.Rotation(-(math.pi/2-q),4,'Y')@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Diagonal((.72,1,1,1))
        for L,w_,h in((1.25,.15,math.radians(-125)),(1.75,.10,math.radians(-60))):
            o=mesh('Hand',[(-w_/2,-.2,-.35),(w_/2,-.2,-.35),(w_*.75,-.2,L*.7),(0,-.2,L),(-w_*.75,-.2,L*.7)],[(0,1,2,3,4)],D['black']); o.modifiers.new('s','SOLIDIFY').thickness=.04; o.matrix_world=R@Matrix.Rotation(-h,4,'Y')
        bpy.ops.mesh.primitive_cylinder_add(radius=.16,depth=.3); o=bpy.context.object; o.data.materials.append(D['bronze']); o.matrix_world=R@Matrix.Translation((0,-.1,0))@Matrix.Rotation(math.pi/2,4,'X')
    clock((tc,ty0,24.9),0); clock((tx0,tyc,24.9),-math.pi/2); clock((tx1,tyc,24.9),math.pi/2)
    for fi,(c,ang) in enumerate((((tc,ty0,28.45),0),((tx0,tyc,28.45),-math.pi/2),((tx1,tyc,28.45),math.pi/2))):
        R=Matrix.Translation(c)@Matrix.Rotation(ang,4,'Z')
        for r in range(2):
            for i in range(6):
                a_=np.linspace(0,2*math.pi,4,endpoint=False); o=mesh('Vent',[(.17*math.cos(t)*1.25,-.012,.13*math.sin(t)*1.2) for t in a_],[(3,2,1,0)],D['black']); o.matrix_world=R@Matrix.Translation(((i-2.5)*.52,0,(r-.5)*.42))
    # 望楼：削角八边形，四面大洞
    hb,ch=3.75,1.05; z0,z1=29.62,35.5; oc=[(-hb+ch,-hb),(hb-ch,-hb),(hb,-hb+ch),(hb,hb-ch),(hb-ch,hb),(-hb+ch,hb),(-hb,hb-ch),(-hb,-hb+ch)]
    for i in range(8):
        (xa,ya),(xb,yb_)=oc[i],oc[(i+1)%8]; L=math.hypot(xb-xa,yb_-ya); ang=math.atan2(yb_-ya,xb-xa); T=Matrix.Translation((tc+xa,tyc+ya,0))@Matrix.Rotation(ang,4,'Z')
        if L>2: 
            h=[[(L/2-.95,z0+.55),(L/2+.95,z0+.55),(L/2+.95,z0+3.45),(L/2-.95,z0+3.45)]]; o=wall('Belv',[(0,z0),(L,z0),(L,z1),(0,z1)],h,0,.35,S); o.matrix_world=T@o.matrix_world
            for a0,a1,b0,b1 in((-1.55,-.95,.0,4.05),(.95,1.55,.0,4.05),(-.95,.95,3.45,4.05),(-.95,.95,.0,.55)):
                v=[(L/2+a0,-.05,z0+b0),(L/2+a1,-.05,z0+b0),(L/2+a1,-.05,z0+b1),(L/2+a0,-.05,z0+b1)]; o=mesh('BT',v,[(0,1,2,3)],D['tile']); o.data.uv_layers.new().data.foreach_set('uv',np.array([(p[0]/.6-(L/2)/.6+.42,(p[2]-z0)/.6) for p in v]).ravel()); o.matrix_world=T; o.modifiers.new('s','SOLIDIFY').thickness=-.05
            for q in np.linspace(-.95,.95,6)[1:-1]: o=box('BG',L/2+q-.02,L/2+q+.02,.2,.24,z0+.55,z0+3.45,D['steel']); o.matrix_world=T
            for q in np.linspace(.55,3.45,6)[1:-1]: o=box('BG',L/2-.95,L/2+.95,.2,.24,z0+q-.02,z0+q+.02,D['steel']); o.matrix_world=T
        else: o=box('BelvC',0,L,0,.35,z0,z1,S); o.matrix_world=T
    box('BelvIn',tc-2.6,tc+2.6,tyc-2.6,tyc+2.6,z0,z0+4.6,D['black'])
    for sx in(-1,1):                                          # 角部涡卷扶壁
        for sy in(-1,1):
            P=[(0,0),(1.62,0),(1.66,.7),(1.60,1.05),(1.42,1.28),(1.16,1.36),(.94,1.26),(.80,1.42),(.62,1.75),(.36,1.98),(0,2.05)]; v=[];n=len(P)
            for t_ in(-.42,.42): v+=[(x,t_,z) for x,z in P]
            o=mesh('Scroll',v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],S); o.matrix_world=Matrix.Translation((tc+sx*(hb-.75),tyc+sy*(hb-.75),z0))@Matrix.Rotation(math.atan2(sy,sx),4,'Z'); b=o.modifiers.new('b','BEVEL'); b.width=.04; b.segments=2
    for i in range(8):                                        # 挑檐线脚与瓦顶
        (xa,ya),(xb,yb_)=oc[i],oc[(i+1)%8]
        for k_,(e,za,zb_) in enumerate(((.12,z1-.35,z1-.18),(.26,z1-.18,z1),(.42,z1,z1+.12))):
            f_=lambda x,y: (tc+x*(1+e/hb),tyc+y*(1+e/hb)); A=f_(xa,ya); B=f_(xb,yb_); mesh('Cor',[(*A,za),(*B,za),(*B,zb_),(*A,zb_),(tc,tyc,za),(tc,tyc,zb_)],[(0,1,2,3),(1,0,4),(3,2,5)],S)
    he=hb+.62; apx=z1+2.35; E=[(x*(he/hb),y*(he/hb)) for x,y in oc]; vv=[];ff=[];cc=[]
    for i in range(8):
        A,B=np.array(E[i]),np.array(E[(i+1)%8]); W=np.linalg.norm(B-A); al=(B-A)/W; mid=(A+B)/2; R_=np.linalg.norm(mid); rows=int(math.hypot(R_,1.85)/.36)
        for r in range(rows):
            t0,t1=r/rows,(r+1.12)/rows; ww=W*(1-t0); nt=max(1,int(round(ww/.25)))
            for j in range(nt):
                col=rng.random(3); s=len(vv)
                for t_,rad,lf in((t0,.105,.05),(min(t1,.995),.085,.01)):
                    c_=mid*(1-t_)+al*((j+.5)/nt-.5)*ww*(1 if t_==t0 else (1-t_)/(1-t0)); zc=z1+.16+(apx-z1-.16)*t_
                    for q in np.linspace(0,math.pi,6): vv.append((tc+c_[0]+al[0]*rad*math.cos(q),tyc+c_[1]+al[1]*rad*math.cos(q),zc+lf+rad*math.sin(q)*.95)); cc.append(col)
                ff+=[(s+k,s+k+1,s+7+k,s+6+k) for k in range(5)]
        ridge((tc+E[i][0],tyc+E[i][1],z1+.24),(tc,tyc,apx+.12),D,.10); mesh('BelvDeck',[(tc+E[i][0],tyc+E[i][1],z1+.14),(tc+E[(i+1)%8][0],tyc+E[(i+1)%8][1],z1+.14),(tc,tyc,apx)],[(0,1,2)],D['brown'])
    o=mesh('BelvTiles',vv,ff,D['roof'],True); o.data.color_attributes.new('R','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.array(cc),np.ones(len(cc))].astype(np.float32).ravel()); o.modifiers.new('s','SOLIDIFY').thickness=.018
    pr=[(.42,0),(.40,.25),(.22,.4),(.16,.6),(.30,.75),(.30,.9),(.14,1.05),(.12,1.2),(.24,1.32),(.22,1.45),(.09,1.6),(.17,1.72),(.07,1.85),(.045,2.4),(.02,3.4)]; a=np.linspace(0,2*math.pi,14,endpoint=False); v=[(tc+r*math.cos(t),tyc+r*math.sin(t),apx-.1+z) for r,z in pr for t in a]; mesh('Finial',v,[(i*14+j,i*14+(j+1)%14,(i+1)*14+(j+1)%14,(i+1)*14+j) for i in range(len(pr)-1) for j in range(14)],D['steel'],True)
    # ===== 票务大厅（左）：y=3.4，三大拱窗 =====
    hx0,hx1,hy=-52.5,-10.5,3.6; he_=17.3; cx=[-18.4,-31.5,-44.6]; wall('Hall',[(hx0,0),(hx1+.3,0),(hx1+.3,he_),(hx0,he_)],[arch(c,3.45,13.5,4.3) for c in cx],hy,hy+.7,S); box('HallN',hx0,hx0+.6,hy,hy+25,0,he_,S); box('HallE',hx0,hx1,hy+24.4,hy+25,0,he_,S)
    for i,(o1,za,zb_) in enumerate(((.10,he_-.75,he_-.60),(.18,he_-.34,he_-.14),(.34,he_-.14,he_+.06))): box('HallCor',hx0-o1,hx1,hy-o1,hy+.3,za,zb_,S,.02)
    slope((hx0-.4,hy-.55,he_+.12),(1,0,0),hx1-hx0+.4,(0,-1,-.27),13.6,D); slope((hx0-.4,hy+25.6,he_+.12),(1,0,0),hx1-hx0+.4,(0,1,-.27),13.6,D); ridge((hx0-.4,hy+12.55,he_+3.78),(hx1,hy+12.55,he_+3.78),D)
    for s in(1,): mesh('HallGab',[(hx0,hy,he_),(hx0,hy+25,he_),(hx0,hy+12.5,he_+3.5)],[(0,1,2)],S)
    for c in cx: w,ap,y=bigarch(c,hy,3.45,13.5,4.3,D,1,'hall'); grid(c,w,ap,4.3,y,6,.82,D,glass='glassw'); box('Sill',c-3.5,c+3.5,hy-.1,hy+1.0,4.1,4.3,D['tan'])
    # 大厅底层外廊 + 门
    box('Low',hx0+3,hx1-.0,hy-2.2,hy,0,3.7,S,.03); box('LowCap',hx0+2.7,hx1,hy-2.7,hy+.1,3.7,4.0,D['brown'],.03); box('LowDado',hx0+2.95,hx1,hy-2.26,hy,0,.95,D['dado'])
    for c in cx:
        box('LowDoorF',c-3.3,c+3.3,hy-2.32,hy-2.1,0,3.0,D['strip']); box('LowGl',c-2.8,c+2.8,hy-2.36,hy-2.3,.05,2.6,D['glassw'])
        for q in np.linspace(-2.8,2.8,7): box('LD',c+q-.05,c+q+.05,hy-2.42,hy-2.34,0,2.6,D['bronze'])
        for zz in(.05,1.0,2.5): box('LD',c-2.8,c+2.8,hy-2.42,hy-2.35,zz,zz+.1,D['bronze'])
    # ===== 南侧连廊（右）与北翼 =====
    def arcade(x0,x1,y,n,h,D,hw=1.75,ap=5.4):
        W=(x1-x0)/n; cs=[x0+W*(i+.5) for i in range(n)]; wall('Arcade',[(x0,0),(x1,0),(x1,h),(x0,h)],[arch(c,hw,ap,.001) for c in cs],y,y+.6,S); box('ArcBack',x0,x1,y+5.0,y+5.4,0,h,S); box('ArcCor',x0-.1,x1+.12,y-.14,y+.1,h-.3,h,S,.03); box('ArcFloor',x0,x1,y,y+5,.0,.06,D['dado']); box('ArcCeil',x0,x1,y+.6,y+5,h-.6,h-.5,D['brown'])
        for c in cs: box('ArcDoor',c-1.0,c+1.0,y+4.86,y+5.02,.06,2.9,D['glassw']); box('ArcDF',c-1.14,c+1.14,y+4.92,y+5.01,.06,3.05,D['strip']); [box('ArcM',c+q-.04,c+q+.04,y+4.80,y+4.88,.06,2.9,D['bronze']) for q in(-1,-.5,0,.5,1)]; box('ArcLamp',c-.16,c+.16,y+2.6,y+2.92,h-1.5,h-1.0,D['lamp'],.03); box('ArcRod',c-.01,c+.01,y+2.75,y+2.77,h-1.0,h-.5,D['steel'])
        for c in cs: loft('ArcRim',arch(c,hw+.12,ap+.12,0,30),y-.03,arch(c,hw,ap,0,30),y-.03,D['tan']); loft('ArcSof',arch(c,hw-.015,ap-.015,.0,30),y-.03,arch(c,hw-.015,ap-.015,.0,30),y+.62,D['tan'],False)
        slope((x0-.3,y-.5,h+.1),(1,0,0),x1-x0+.6,(0,-1,-.32),6.4,D); slope((x0-.3,y+11.7,h+.1),(1,0,0),x1-x0+.6,(0,1,-.32),6.4,D); ridge((x0-.3,y+5.62,h+2.1),(x1+.3,y+5.62,h+2.1),D); mesh('ArcG',[(x1,y,h),(x1,y+11,h),(x1,y+5.6,h+1.9)],[(0,1,2)],S); box('ArcEnd',x1-.5,x1,y,y+11,0,h,S)
    arcade(18.1,58.1,7.5,8,7.6,D); arcade(-88.5,-52.5,8.0,6,7.0,D)
    box('Rest',58.1,84,10,24,0,9.5,S); slope((57.8,9.5,9.6),(1,0,0),26.5,(0,-1,-.32),7.9,D); slope((57.8,24.5,9.6),(1,0,0),26.5,(0,1,-.32),7.9,D); ridge((57.8,17,12.1),(84.3,17,12.1),D); mesh('RestG',[(84,10,9.5),(84,24,9.5),(84,17,11.9)],[(0,1,2)],S)
    return D
