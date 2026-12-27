"""python3 tests/test_blender.py   需要 bpy。真的走一遍：底稿 → 两块同时做 → 合并 → 低清草稿 → 多角度图"""
import json,os,subprocess,sys,tempfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=tempfile.mkdtemp(); PJ=os.path.join(T,'p'); D=os.path.join(PJ,'试'); os.makedirs(D); json.dump({},open(os.path.join(D,'state.json'),'w')); E=dict(os.environ,P3D_PROJECTS=PJ); f=lambda n:os.path.join(D,n)
PY=os.path.expanduser(os.environ.get('BPY_PYTHON',sys.executable)); H=f"import sys; sys.path.insert(0,{os.path.join(R,'scripts','scene')!r}); from kit import *\n"
def go(*a): return subprocess.Popen([PY,*a],env=E,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
def end(q,code=0): o=q.communicate()[0]; assert q.returncode==code,o; return o
end(go('-c',H+f"reset(); box('地面',-60,60,-60,60,-.2,0,clay()); daylight(34,-118,'2026-06-21',10,-7); camera((-9,-14,4),(0,0,1),35); save({f('base.blend')!r})"))
Q=[go('-c',H+f"part('楼',{f('base.blend')!r}); box('墙',-3,3,-2,2,0,4,clay('红',(160,60,50))); save({f('楼.blend')!r})"),
   go('-c',H+f"part('树',{f('base.blend')!r}); [box('墙',x,x+.5,-4,-3.5,0,2,clay('绿',(60,120,60))) for x in (-3,2)]; draft({f('树.png')!r},400,4); save({f('树.blend')!r})"),
   go('-c',H+f"part('漏',{f('base.blend')!r}); box('在里面',0,1,0,1,0,1,clay()); import kit; kit.COL=None; box('在外面',0,1,0,1,0,1,clay()); save({f('漏.blend')!r})")]
[end(q) for q in Q]; print('✓ 三块同时做')
M=os.path.join(R,'scripts','scene','merge.py'); a=go(M,f('base.blend'),'楼='+f('楼.blend'),'树='+f('树.blend'),'--out',f('合.blend')); b=go(M,f('base.blend'),'漏='+f('漏.blend'),'--out',f('漏合.blend')); end(a); assert '1 个新物体放在集合外面' in end(b,1)
o=end(go('-c',f"import bpy; bpy.ops.wm.open_mainfile(filepath={f('合.blend')!r}); print('N',len(bpy.data.collections['楼'].objects),len(bpy.data.collections['树'].objects),sum(o.type=='CAMERA' for o in bpy.context.scene.objects),len(bpy.context.scene.objects))")); assert 'N 1 2 1 6' in o,o; print('✓ 合并：重名不丢，底稿不重复，漏在外面的会报')
v=os.path.join(R,'scripts','views.py'); o=end(go(v,f('合.blend'),'--out',f('多角度.png'),'--long','200','--samples','2')); assert '地面' in o and '主体大小 [6' in o,o; end(go(v,f('合.blend'),'--focus','没有','--out',f('x.png')),1)
L=[json.loads(l) for l in open(f('timing.jsonl'),encoding='utf-8')]; assert len(L)==2 and all(k['sec']>0 for k in L),L; print('✓ 多角度图、草稿、计时\n全部通过')
