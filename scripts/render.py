#!/usr/bin/env python3
"""断点续渲：分小段开新进程渲染，已完成的帧保留，内存不会越滚越大。
  render.py 场景.blend 输出目录 --frames 1:311 [--scale 75] [--samples 12] [--chunk 12] [--preview]
--preview：先隔帧渲，好早点评审，再补另一半。先估时间再渲全片：--frames 1:4 试一下。"""
import argparse,os,subprocess,sys,time
from clock import log
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'_render_worker.py')
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('blend'); p.add_argument('out'); p.add_argument('--frames',required=True); p.add_argument('--scale',type=int,default=75); p.add_argument('--samples',type=int,default=12); p.add_argument('--chunk',type=int,default=12); p.add_argument('--preview',action='store_true'); a=p.parse_args()
if not os.path.exists(a.blend): sys.exit('✗ 找不到 '+a.blend)
os.makedirs(a.out,exist_ok=True); lo,hi=map(int,a.frames.split(':')); al=list(range(lo,hi+1)); al=al[::2]+al[1::2] if a.preview else al
fp=lambda f:os.path.join(a.out,f'{f:04d}.png'); todo=[f for f in al if not (os.path.exists(fp(f)) and os.path.getsize(fp(f))>0)]; print(f'共 {len(al)} 帧，还要渲 {len(todo)} 帧'); t=time.time(); bad=0; done=0
for i in range(0,len(todo),a.chunk):
    c=todo[i:i+a.chunk]; t1=time.time(); r=subprocess.run([os.environ.get('BPY_PYTHON',sys.executable),W,os.path.abspath(a.blend),os.path.abspath(a.out),str(a.scale),str(a.samples),','.join(map(str,c))],capture_output=True,text=True); ok=[f for f in c if os.path.exists(fp(f))]; done+=len(ok); log(a.out,time.time()-t1)
    if len(ok)<len(c):
        bad+=1; print('✗ 这一段没渲完：',sorted(set(c)-set(ok)),(r.stderr or r.stdout)[-400:])
        if bad>=3: sys.exit('✗ 连续失败，停下来检查')
    else: bad=0
    print(f'{done}/{len(todo)}，每帧 {(time.time()-t)/max(done,1):.1f} 秒，还要约 {(time.time()-t)/max(done,1)*(len(todo)-done)/60:.0f} 分钟',flush=True)
sys.exit(0 if done==len(todo) else 1)
