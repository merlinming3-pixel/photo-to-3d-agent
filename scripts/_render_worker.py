import bpy,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'scene'))
from kit import gpu
b,out,sc,sp,fs=sys.argv[1:6]; bpy.ops.wm.open_mainfile(filepath=b); s=bpy.context.scene; gpu(s); s.render.resolution_percentage=int(sc); s.cycles.samples=int(sp); s.render.image_settings.file_format='PNG'
for f in map(int,fs.split(',')):
    s.frame_set(f); t=os.path.join(out,f'.tmp_{f:04d}.png'); s.render.filepath=t; bpy.ops.render.render(write_still=True); os.replace(t,os.path.join(out,f'{f:04d}.png'))
