"""衣服跟着动作模拟，再写成缓存（在带 bpy 的 Python 里 import）。参数是白模走路、招手实测能用的一组。
步骤：1 动作前加约 34 帧过渡（站姿 → 起始姿势，走路要先助跑到同样速度） 2 setup 3 bake 4 attach
踩过的坑：
- 碰撞用光滑替身：鞋带、鞋舌会勾住裤脚；胸肌会透出衣服
- 裤脚周长要大于鞋口；两腿别贴太近，不然布会夹进去
- 平滑缓存前先减掉人的位移，否则镜头首尾的布会落后
- 缓存路径必须是相对路径（attach 已处理），交付前用 verify_blend.py 查"""
import bpy,os,struct,numpy as np
KIND={'上衣':dict(quality=9,mass=.18,tension_stiffness=22,compression_stiffness=22,shear_stiffness=6,bending_stiffness=1.1),'裤子':dict(quality=8,mass=.42,tension_stiffness=22,compression_stiffness=22,shear_stiffness=6,bending_stiffness=6.)}
def collider(o,gap=.003,friction=.5):
    o.modifiers.new('碰撞','COLLISION'); c=o.collision; c.thickness_outer=gap; c.thickness_inner=.02; c.cloth_friction=friction; c.damping=.6
def setup(o,kind,pin=None,shrink=None,shrink_max=0.,start=1,end=100):
    """pin：每个顶点 0–1，固定程度（肩带下、领口、裤腰=1；裤腿给 0.05–0.15，防止甩飞）。shrink：收身程度 0–1"""
    for n,w in (('固定',pin),('收缩',shrink)):
        if w is None: continue
        g=o.vertex_groups.new(name=n); r=np.round(np.asarray(w),2)
        for v in np.unique(r): v>0 and g.add(np.where(r==v)[0].tolist(),float(v),'REPLACE')
    m=o.modifiers.new('布料','CLOTH'); c=m.settings; [setattr(c,k,v) for k,v in KIND[kind].items()]; c.bending_model='ANGULAR'; c.air_damping=1.; c.tension_damping=c.compression_damping=8; c.shear_damping=6; c.bending_damping=.8
    if pin is not None: c.vertex_group_mass='固定'; c.pin_stiffness=8.
    if shrink is not None: c.vertex_group_shrink='收缩'; c.shrink_max=shrink_max
    k=m.collision_settings; k.use_collision=True; k.collision_quality=4; k.distance_min=.003; m.point_cache.frame_start=start; m.point_cache.frame_end=end; return m
def bake(o,start,end,skip=0):
    """逐帧算，返回 (帧,点,3)；skip=去掉前面的过渡帧"""
    s=bpy.context.scene; out=[]
    for f in range(start,end+1): s.frame_set(f); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; x=np.empty(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',x); out.append(x.reshape(-1,3))
    return np.array(out[skip:])
def attach(o,X,name,root=None,smooth=.7,frame_start=1):
    """把结果写成 名字.pc2，放在 .blend 同一目录，相对路径挂上。先保存过 .blend 才能调用。root：(帧,3) 人的位移"""
    from scipy.ndimage import gaussian_filter1d as g1
    d=bpy.path.abspath('//')
    if not d: raise RuntimeError('先保存 .blend，再挂缓存')
    r=np.zeros((len(X),1,3),np.float32) if root is None else np.asarray(root,np.float32)[:,None]; Y=(g1(X-r,smooth,axis=0,mode='nearest') if smooth else X-r)+r
    with open(os.path.join(d,name+'.pc2'),'wb') as h: h.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,Y.shape[1],1.,1.,len(Y))); h.write(Y.astype(np.float32).tobytes())
    for m in [m for m in o.modifiers if m.type in ('CLOTH','ARMATURE')]: o.modifiers.remove(m)
    m=o.modifiers.new('布料缓存','MESH_CACHE'); m.cache_format='PC2'; m.filepath='//'+name+'.pc2'; m.frame_start=frame_start; m.play_mode='SCENE'; m.deform_mode='OVERWRITE'; o.modifiers.move(len(o.modifiers)-1,0); return m
