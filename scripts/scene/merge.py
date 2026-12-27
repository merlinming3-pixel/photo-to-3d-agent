#!/usr/bin/env python3
"""把分工做好的几块合并到底稿上。每次都从底稿重新合，所以返工后直接重跑即可。
  merge.py 底稿.blend 主楼=work/parts/主楼/主楼.blend 植物=... --out 合并.blend
每块文件里要有同名集合（用 kit.part 建）。放在集合外面的东西不会被合并，会提醒。"""
import argparse,os,sys
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('base'); p.add_argument('parts',nargs='+'); p.add_argument('--out',required=True); a=p.parse_args()
import bpy
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.base)); base={o.name for o in bpy.data.objects}; bad=False
for z in a.parts:
    n,_,f=z.partition('=')
    if not os.path.exists(f): sys.exit(f'✗ 找不到“{n}”的文件：{f}')
    with bpy.data.libraries.load(os.path.abspath(f)) as (src,dst):
        if n not in src.collections: sys.exit(f'✗ {f} 里没有名为“{n}”的集合，先用 kit.part 建')
        dst.collections=[n]; names=set(src.objects)
    c=dst.collections[0]; bpy.context.scene.collection.children.link(c); k=len(c.all_objects)
    if not k: sys.exit(f'✗ “{n}”是空的')
    lost=len(names-base)-k      # 追加时重名会自动改名，所以按数量比
    if lost>0: bad=True; print(f'✗ “{n}”有 {lost} 个新物体放在集合外面，没有合并进来')
    gone=base-names
    if gone: bad=True; print(f'✗ “{n}”删掉或改名了底稿里的东西，合并后仍是底稿原样：'+'、'.join(sorted(gone)[:5]))
    print(f'✓ {n}：{k} 个物体')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out),compress=True); print('✓ 合并 →',a.out); sys.exit(1 if bad else 0)
