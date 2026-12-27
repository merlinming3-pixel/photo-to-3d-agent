"""场景工具箱（在带 bpy 的 Python 里 import）。单位米，z 向上，正面朝 -y。
做法来自联合车站项目：先按实测尺寸搭白模 → 扫描材质按真实尺寸铺 → 太阳按日期时刻算 → 再加细节。"""
import bpy,json,math,os,sys,time,numpy as np
from mathutils import Matrix,Vector
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from sun import sun,direction; from clock import log
ASSETS=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'assets')
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.sample_clamp_indirect=6; s.view_settings.view_transform='AgX'; gpu(s); return s
def gpu(s):
    """Mac 有 Metal 就用显卡，没有或失败就用处理器。P3D_CPU=1 强制用处理器"""
    if sys.platform!='darwin' or os.environ.get('P3D_CPU'): return
    try:
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
        for d in p.devices: d.use=True
        if any(d.type=='METAL' for d in p.devices): s.cycles.device='GPU'
    except Exception as e: print('显卡没用上，改用处理器：',e)
COL=None      # 分工时，新东西都放进自己那一块的集合
def link(o): (COL or bpy.context.scene.collection).objects.link(o); return o
def part(name,base):
    """分工：打开共用的底稿（相机、大体块、光），之后建的东西都放进名为 name 的集合。只加自己的，不改底稿里的。
    做完 save('work/parts/name/name.blend')，由 merge.py 合并"""
    global COL
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(base))
    if name in bpy.data.collections: raise ValueError(f'底稿里已经有“{name}”这个集合，换个名字')
    COL=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(COL); gpu(bpy.context.scene); return COL
def srgb(r,g,b): return tuple(((c/255+.055)/1.055)**2.4 if c>10 else c/3294 for c in (r,g,b))+(1,)
def clay(name='白模',c=(170,165,158),rough=.8):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=srgb(*c); p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=.25; return m
def scanned(name,size_m,bump=.6,folder=None):
    """Poly Haven 扫描材质，盒式投影，size_m=一张贴图对应的真实宽度（米），见 fetch_assets 打印的尺寸"""
    d=folder or os.path.join(ASSETS,'polyhaven'); m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links.new; p=N['Principled BSDF']; g=N.new('ShaderNodeNewGeometry'); v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs['Scale'].default_value=1/size_m; L(g.outputs['Position'],v.inputs[0])
    def tx(k,data):
        f=os.path.join(d,f'{name}_{k}.jpg')
        if not os.path.exists(f): return None
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f,check_existing=True); t.projection='BOX'; t.projection_blend=.2; L(v.outputs[0],t.inputs[0])
        if data: t.image.colorspace_settings.name='Non-Color'
        return t
    c,r,n=tx('diff',0),tx('rough',1),tx('nor',1)
    if c is None: raise FileNotFoundError(f'没有材质 {name}，先运行 fetch_assets.py polyhaven {name}')
    L(c.outputs[0],p.inputs['Base Color']); r and L(r.outputs[0],p.inputs['Roughness'])
    if n: b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump*.4; b.inputs['Distance'].default_value=.01; bw=N.new('ShaderNodeRGBToBW'); L(c.outputs[0],bw.inputs[0]); L(bw.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal'])
    return m
def mesh(n,v,f,m=None,smooth=False):
    me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(v,float).tolist(),[],[tuple(map(int,q)) for q in f]); me.update(); m and me.materials.append(m); smooth and me.shade_smooth(); return link(bpy.data.objects.new(n,me))
def box(n,x0,x1,y0,y1,z0,z1,m,bevel=0.):
    o=mesh(n,[(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
    if bevel: b=o.modifiers.new('倒角','BEVEL'); b.width=bevel; b.segments=2; b.limit_method='ANGLE'
    return o
def arch(cx,half,apex,base,n=40):
    """半圆拱轮廓 (x,z)，从左下到右下"""
    a=np.linspace(math.pi,0,n); return [(cx-half,base)]+[(cx+half*math.cos(t),apex-half+half*math.sin(t)) for t in a]+[(cx+half,base)]
def wall(n,outer,holes,y0,y1,m):
    """带洞的墙：轮廓在 xz 平面，沿 y 从 y0 挤到 y1"""
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=(y1-y0)/2
    for P in [outer]+list(holes):
        s=cu.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for i,(x,z) in enumerate(P): s.points[i].co=(x,z,0,1)
    t=link(bpy.data.objects.new(n+'_c',cu)); me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); me.materials.clear(); me.materials.append(m); o=link(bpy.data.objects.new(n,me)); o.matrix_world=Matrix.Translation((0,(y0+y1)/2,0))@Matrix.Rotation(math.pi/2,4,'X'); return o
def hip_roof(n,x0,x1,y0,y1,z,rise,m,eave=.5):
    x0,x1,y0,y1=x0-eave,x1+eave,y0-eave,y1+eave; k=min(x1-x0,y1-y0)/2; yc=(y0+y1)/2; return mesh(n,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),(x0+k,yc,z+rise),(x1-k,yc,z+rise)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],m)
def daylight(lat,lon,date,hour,tz,north=(0,1),strength=4.,sky=.6):
    """按真实日期时刻打光。north=正北在 xy 平面的方向"""
    import datetime as D
    e,a=sun(lat,lon,D.date.fromisoformat(date),hour,tz)
    if e<=0: raise ValueError(f'这个时刻太阳在地平线下（{e:.1f}°）')
    l=bpy.data.lights.new('太阳','SUN'); warm=min(1,e/35); l.energy=strength; l.angle=math.radians(.53); l.color=(1,.72+.24*warm,.45+.47*warm); o=link(bpy.data.objects.new('太阳',l)); o.rotation_euler=Vector(direction(e,a,north)).to_track_quat('Z','Y').to_euler()
    w=bpy.data.worlds.new('天空'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.45,.60,.85,1); b.inputs[1].default_value=sky; print(f'太阳高度 {e:.1f}°，方位 {a:.1f}°'); return e,a
def camera(loc=None,target=None,lens=35,from_json=None,size=(1920,1080)):
    s=bpy.context.scene; c=bpy.data.cameras.new('相机'); o=link(bpy.data.objects.new('相机',c)); s.camera=o; c.sensor_width=36; c.clip_end=5000; s.render.resolution_x,s.render.resolution_y=size
    if from_json:
        J=json.load(open(from_json)); c.lens=J['lens_mm']; s.render.resolution_x,s.render.resolution_y=J['size']; M=Matrix(J['matrix']).to_4x4(); M.translation=J['location']; o.matrix_world=M
    else: o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens
    return o
def shoot(path,scale=100,samples=32):
    s=bpy.context.scene; s.render.resolution_percentage=scale; s.cycles.samples=samples; s.render.filepath=os.path.abspath(path); t=time.time(); bpy.ops.render.render(write_still=True); log(path,time.time()-t)
def draft(path,long=800,samples=16):
    """低清草稿：返工时用，长边 800 像素，比正式草图快好几倍。看比例、位置、颜色够用；看材质细节要出高清"""
    r=bpy.context.scene.render; shoot(path,max(1,min(100,round(100*long/max(r.resolution_x,r.resolution_y)))),samples)
def mask(path,ground=()):
    """主体轮廓遮罩（白=主体，黑=其他），给 compare.py --mask-b 用。ground：地面、背景等不算主体但会遮挡的物体"""
    s=bpy.context.scene; im=s.render.image_settings; old=(s.render.film_transparent,im.color_mode,s.cycles.samples,s.cycles.use_denoising,s.render.resolution_percentage)
    for o in ground: o.is_holdout=True
    s.render.film_transparent=True; im.file_format='PNG'; im.color_mode='RGBA'; s.cycles.use_denoising=False; shoot(path,100,8)
    for o in ground: o.is_holdout=False
    s.render.film_transparent,im.color_mode,s.cycles.samples,s.cycles.use_denoising,s.render.resolution_percentage=old
    i=bpy.data.images.load(os.path.abspath(path)); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(-1,4); a[:,:3]=(a[:,3:]>.5); a[:,3]=1; i.pixels.foreach_set(a.ravel()); i.save(); bpy.data.images.remove(i)
def save(path): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path),compress=True)
