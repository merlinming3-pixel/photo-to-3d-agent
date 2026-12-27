import bpy,math,os,numpy as np
TEX=os.environ.get('US_TEX',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','assets','polyhaven')); FONT=lambda *p:next((bpy.data.fonts.load(q,check_existing=True) for q in p if os.path.exists(q)),None)
from mathutils import Vector,Matrix
rng=np.random.default_rng(3)
def srgb(r,g,b): return tuple(((c/255+.055)/1.055)**2.4 if c>10 else c/3294 for c in(r,g,b))+(1,)
def link(o,c=None): (c or bpy.context.scene.collection).objects.link(o); return o
def mesh(n,v,f,m=None,smooth=False,col=None):
    me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(v,float).tolist(),[],[tuple(map(int,q)) for q in f]); me.update()
    if m: me.materials.append(m)
    if smooth: me.shade_smooth()
    return link(bpy.data.objects.new(n,me),col)
def box(n,x0,x1,y0,y1,z0,z1,m,bev=.0):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(n,v,f,m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; b.limit_method='ANGLE'
    return o
def arch(cx,w,apex,zb,n=40):
    """拱形轮廓点(x,z)：从左下逆时针到右下"""
    zs=apex-w; a=np.linspace(math.pi,0,n); return np.vstack([[cx-w,zb],np.stack([cx+w*np.cos(a),zs+w*np.sin(a)],1),[cx+w,zb]])
def wall(n,outer,holes,y0,y1,m):
    """带洞墙体：XZ 平面轮廓，沿 y 挤出"""
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=(y1-y0)/2
    for P in [outer]+holes:
        s=cu.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for i,(x,z) in enumerate(P): s.points[i].co=(x,z,0,1)
    o=bpy.data.objects.new(n+'_c',cu); link(o); me=bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(m)
    o=link(bpy.data.objects.new(n,me)); o.matrix_world=Matrix.Translation((0,(y0+y1)/2,0))@Matrix.Rotation(math.pi/2,4,'X'); return o
def loft(n,A,yA,B,yB,m,smooth=True,uvrep=None):
    k=len(A); v=[(x,yA,z) for x,z in A]+[(x,yB,z) for x,z in B]; f=[(i,i+1,k+i+1,k+i) for i in range(k-1)]; o=mesh(n,v,f,m)
    if uvrep:
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.asarray(A)*.5+np.asarray(B)*.5,axis=0),axis=1))]/uvrep; uv=o.data.uv_layers.new(name='UVMap'); d=[]
        for i in range(k-1): d+=[(L[i],0),(L[i+1],0),(L[i+1],1),(L[i],1)]
        uv.data.foreach_set('uv',np.array(d).ravel())
    if smooth:
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(35))
    return o
def instance(me,P,rz=None,sc=None,col=None,n='i'):
    for i,p in enumerate(P):
        o=bpy.data.objects.new(n,me); link(o,col); o.location=tuple(map(float,p)); 
        if rz is not None: o.rotation_euler=(0,0,float(rz[i]))
        if sc is not None: s=sc[i]; o.scale=(s,s,s) if np.isscalar(s) else tuple(s)
def newcol(n): c=bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c); return c
class M_:
    """材质小工具"""
    def __init__(s,n,rough=.8,metal=0,spec=.5):
        s.m=bpy.data.materials.new(n); s.m.use_nodes=True; s.N=s.m.node_tree.nodes; s.l=s.m.node_tree.links; s.b=s.N['Principled BSDF']; s.b.inputs['Roughness'].default_value=rough; s.b.inputs['Metallic'].default_value=metal; s.b.inputs['Specular IOR Level'].default_value=spec; s.tc=s.N.new('ShaderNodeTexCoord'); s.geo=s.N.new('ShaderNodeNewGeometry'); s.pos=s.geo.outputs['Position']; s.cur=None
    def scaled(s,sx,sy,sz,src=None):
        q=s.N.new('ShaderNodeVectorMath'); q.operation='MULTIPLY'; s.l.new(src or s.pos,q.inputs[0]); q.inputs[1].default_value=(sx,sy,sz); return q.outputs[0]
    def noise(s,sc,det=5,lo=.35,hi=.65,vec=None,rough=.55):
        n=s.N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rough; s.l.new(vec or s.pos,n.inputs[0]); return s.rng(n.outputs[0],lo,hi)
    def rng(s,v,lo,hi,a=0.,b=1.):
        r=s.N.new('ShaderNodeMapRange'); s.l.new(v,r.inputs[0]); r.inputs[1].default_value=lo; r.inputs[2].default_value=hi; r.inputs[3].default_value=a; r.inputs[4].default_value=b; return r.outputs[0]
    def math(s,op,a,b=None):
        q=s.N.new('ShaderNodeMath'); q.operation=op
        for i,x in enumerate((a,b)):
            if x is None: continue
            if isinstance(x,(int,float)): q.inputs[i].default_value=x
            else: s.l.new(x,q.inputs[i])
        return q.outputs[0]
    def col(s,c): r=s.N.new('ShaderNodeRGB'); r.outputs[0].default_value=c; s.cur=r.outputs[0]; return s
    def mix(s,f,c,amt=1.,mode='MIX'):
        x=s.N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode; fac=s.math('MULTIPLY',f,amt) if not isinstance(f,(int,float)) else None
        if fac is not None: s.l.new(fac,x.inputs[0])
        else: x.inputs[0].default_value=f*amt
        s.l.new(s.cur,x.inputs[6]); 
        if isinstance(c,tuple): x.inputs[7].default_value=c
        else: s.l.new(c,x.inputs[7])
        s.cur=x.outputs[2]; return s
    def bump(s,h,dist,st=1.):
        b=s.N.new('ShaderNodeBump'); b.inputs['Distance'].default_value=dist; b.inputs['Strength'].default_value=st; s.l.new(h,b.inputs['Height'])
        if getattr(s,'nrm',None): s.l.new(s.nrm,b.inputs['Normal'])
        s.nrm=b.outputs[0]; s.l.new(s.nrm,s.b.inputs['Normal']); return s
    def ao(s,d=.8,c=None,amt=.6):
        a=s.N.new('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value=d; a.samples=4; return s.mix(s.rng(a.outputs['AO'],.35,.95,1,0),c or srgb(120,104,86),amt)
    def tex(s,n,size,rot=0.,blend=.25):
        """实拍材质：世界坐标盒式投影，size=一张图覆盖的米数"""
        r=[]
        q=s.N.new('ShaderNodeMapping'); q.inputs['Scale'].default_value=(1/size,)*3; q.inputs['Rotation'].default_value=(0,0,rot); s.l.new(s.pos,q.inputs[0])
        for k in('diff','rough'):
            t=s.N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(TEX,f'{n}_{k}.jpg'),check_existing=True); t.projection='BOX'; t.projection_blend=blend; s.l.new(q.outputs[0],t.inputs[0])
            if k!='diff': t.image.colorspace_settings.name='Non-Color'
            r.append(t.outputs[0])
        return r
    def grey(s,c): b=s.N.new('ShaderNodeRGBToBW'); s.l.new(c,b.inputs[0]); return b.outputs[0]
    def tint(s,c,mean,amt=1.):
        """把实拍图的明暗细节乘到当前颜色上（除以平均亮度，不改变反照率）"""
        x=s.N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.clamp_result=False; x.inputs[0].default_value=amt; g=s.math('DIVIDE',s.grey(c),mean); cb=s.N.new('ShaderNodeCombineColor'); [s.l.new(g,cb.inputs[i]) for i in range(3)]; s.l.new(s.cur,x.inputs[6]); s.l.new(cb.outputs[0],x.inputs[7]); s.cur=x.outputs[2]; return s
    def done(s,trans=0):
        if s.cur is not None: s.l.new(s.cur,s.b.inputs['Base Color'])
        if trans:
            t=s.N.new('ShaderNodeBsdfTranslucent'); s.l.new(s.cur,t.inputs[0]); x=s.N.new('ShaderNodeMixShader'); x.inputs[0].default_value=trans; s.l.new(s.b.outputs[0],x.inputs[1]); s.l.new(t.outputs[0],x.inputs[2]); s.l.new(x.outputs[0],s.N['Material Output'].inputs[0])
        return s.m
def sep(M,v): q=M.N.new('ShaderNodeSeparateXYZ'); M.l.new(v,q.inputs[0]); return q.outputs
