#!/usr/bin/env python3
"""给评审出多角度图：绕主体四个斜角，加一张俯视，拼成一张。专门找主照片那个角度看不到的问题。
  views.py 场景.blend --out 多角度.png [--focus 集合或物体名 ...] [--inside] [--clay] [--long 640] [--frame 20]
自动忽略地面和远处的背景；取景不对就用 --focus 指定主体。
--inside：室内，从中间往四面看。--clay：全部换成灰色白模，只看形状。不改原文件。"""
import argparse,math,os,shutil,sys,tempfile,time
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('blend'); p.add_argument('--out',required=True); p.add_argument('--focus',nargs='*'); p.add_argument('--inside',action='store_true'); p.add_argument('--clay',action='store_true'); p.add_argument('--long',type=int,default=640); p.add_argument('--samples',type=int,default=12); p.add_argument('--frame',type=int); a=p.parse_args()
import bpy,cv2,numpy as np
from mathutils import Vector
R=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[R,os.path.join(R,'scene')]
from clock import log
from kit import clay,gpu
if not os.path.exists(a.blend): sys.exit('✗ 找不到 '+a.blend)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend)); s=bpy.context.scene; gpu(s)
if a.frame is not None: s.frame_set(a.frame)
bpy.context.view_layer.update(); O=[o for o in s.objects if o.type in ('MESH','CURVE','SURFACE','FONT','META') and not o.hide_render]
if a.focus:
    F=set()
    for n in a.focus:
        c,o=bpy.data.collections.get(n),bpy.data.objects.get(n)
        if not c and not o: sys.exit(f'✗ 没有这个集合或物体：{n}')
        F|=set(c.all_objects) if c else {o}|set(o.children_recursive)
    O=[o for o in O if o in F]
B=[]
for o in O:
    q=np.array([o.matrix_world@Vector(v) for v in o.bound_box]); B.append((q.min(0),q.max(0),o.name))
if not B: sys.exit('✗ 没有可看的物体')
skip=[]
if len(B)>1 and not a.focus:      # 以大多数物体的中心为准，伸到 3 倍远以外的当作地面、远山、背景
    m=np.median([(b[0]+b[1])/2 for b in B],0); far=[float(np.linalg.norm(np.maximum(abs(b[0]-m),abs(b[1]-m)))) for b in B]; cut=3*sorted(far)[(len(far)-1)//2]
    skip=[b[2] for b,e in zip(B,far) if e>cut]; B=[b for b,e in zip(B,far) if e<=cut]
lo,hi=np.min([b[0] for b in B],0),np.max([b[1] for b in B],0); C=(lo+hi)/2; rad=float(np.linalg.norm(hi-lo))/2; print(f'主体大小 {(hi-lo).round(1).tolist()} 米'+(f'，忽略 {len(skip)} 个背景物体：'+'、'.join(skip[:6]) if skip else ''))
if a.clay: bpy.context.view_layer.material_override=clay('检查白模')
cd=bpy.data.cameras.new('检查相机'); cam=bpy.data.objects.new('检查相机',cd); s.collection.objects.link(cam); s.camera=cam; cd.sensor_width=36; cd.clip_start=max(.001,rad*.002); cd.clip_end=rad*200
s.render.engine='CYCLES'; s.cycles.samples=a.samples; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=a.long,a.long*3//4; s.render.resolution_percentage=100; s.render.use_border=False; s.render.film_transparent=False; s.render.image_settings.file_format='PNG'; s.render.use_compositing=False; s.render.use_sequencer=False
V=[]
if a.inside:
    cd.lens=18; eye=Vector((C[0],C[1],lo[2]+min(1.6,(hi[2]-lo[2])*.5)))
    for k,n in enumerate(('+y','+x','-y','-x')): t=math.pi/2-k*math.pi/2; V.append((f'inside {n}',eye,Vector((math.cos(t),math.sin(t),0))))
else:
    cd.lens=40; dist=rad/math.sin(math.atan(13.5/40))*1.02
    for n,az,el in (('front-left',-135,18),('front-right',-45,18),('back-right',45,18),('back-left',135,18),('top',-90,80)):
        az,el=math.radians(az),math.radians(el); u=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))); V.append((n,Vector(C)+u*dist,-u))
T=tempfile.mkdtemp(prefix='views_'); I=[]; t=time.time()
for n,l,d in V:
    cam.location=l; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); f=os.path.join(T,'v.png'); s.render.filepath=f; bpy.ops.render.render(write_still=True); x=cv2.imread(f); cv2.putText(x,n,(10,26),0,.8,(0,0,0),4,cv2.LINE_AA); cv2.putText(x,n,(10,26),0,.8,(255,255,255),2,cv2.LINE_AA); I.append(x)
shutil.rmtree(T); c=2 if a.inside else 3; I+=[np.zeros_like(I[0])]*(-len(I)%c); os.makedirs(os.path.dirname(os.path.abspath(a.out)),exist_ok=True); cv2.imwrite(a.out,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)])); log(a.out,time.time()-t); print(f'✓ {len(V)} 个角度，{time.time()-t:.0f} 秒 →',a.out)
