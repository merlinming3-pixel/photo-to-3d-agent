"""重建洛杉矶联合车站（正面、前广场、入口厅、候车厅）。
  python examples/union_station/build.py 输出.blend
先下载材质，命令见同目录 说明.md"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,time,bld,site_,inner; from lib import *; bpy.ops.wm.read_factory_settings(use_empty=True); t=time.time(); D=bld.build(); site_.build(D); inner.build(D); s=bpy.context.scene; print('build',round(time.time()-t),len(bpy.data.objects))
cd=bpy.data.cameras.new('c'); c=link(bpy.data.objects.new('Cam',cd)); s.camera=c; cd.sensor_width=36; cd.clip_end=8000; cd.clip_start=.05
s.render.engine='CYCLES'; s.cycles.use_denoising=True; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.cycles.max_bounces=5; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False; s.cycles.sample_clamp_indirect=6; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=-.05; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else 'union_station.blend'))
