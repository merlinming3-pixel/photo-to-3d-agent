#!/usr/bin/env python3
"""交付前检查：把整个文件夹复制到临时目录再打开，看有没有丢贴图、丢缓存、写死的路径，并渲一帧。
  verify_blend.py 交付文件夹/场景.blend [--frame 20] [--out 检查.png]"""
import argparse,os,shutil,sys,tempfile
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('blend'); p.add_argument('--frame',type=int); p.add_argument('--out'); a=p.parse_args()
import bpy
src=os.path.dirname(os.path.abspath(a.blend)); tmp=tempfile.mkdtemp(prefix='verify_'); dst=os.path.join(tmp,'moved'); shutil.copytree(src,dst); bpy.ops.wm.open_mainfile(filepath=os.path.join(dst,os.path.basename(a.blend))); bad=[]
def chk(kind,name,path):
    if not path: return
    f=bpy.path.abspath(path)
    if not os.path.exists(f): bad.append(f'{kind}“{name}”找不到：{path}')
    elif not os.path.realpath(f).startswith(os.path.realpath(dst)): bad.append(f'{kind}“{name}”指到了文件夹外面，换电脑会丢：{path}')
for i in bpy.data.images:
    if i.source in ('FILE','SEQUENCE','MOVIE') and not i.packed_file: chk('贴图',i.name,i.filepath)
for l in bpy.data.libraries: chk('引用文件',l.name,l.filepath)
for f in bpy.data.fonts:
    if f.filepath and f.filepath!='<builtin>' and not f.packed_file: chk('字体',f.name,f.filepath)
for c in bpy.data.cache_files: chk('缓存',c.name,c.filepath)
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type=='MESH_CACHE': chk('衣服缓存',o.name,m.filepath)
s=bpy.context.scene
if a.frame is not None: s.frame_set(a.frame)
if a.out: s.render.resolution_percentage=50; s.cycles.samples=8; s.render.filepath=os.path.abspath(a.out); bpy.ops.render.render(write_still=True)
shutil.rmtree(tmp); print('\n'.join('✗ '+b for b in bad) if bad else f'✓ 换目录打开正常：{len(bpy.data.objects)} 个物体，帧 {s.frame_start}–{s.frame_end}'); sys.exit(1 if bad else 0)
