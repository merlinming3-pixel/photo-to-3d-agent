"""渲染计时：成果写在哪个项目目录里，就记到那个项目的 timing.jsonl。不在项目里就不记。p3d.py time 会汇总。"""
import json,os,time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PROJ=os.environ.get('P3D_PROJECTS',os.path.join(ROOT,'projects'))
def log(path,sec,kind='渲染'):
    r=os.path.relpath(os.path.realpath(path),os.path.realpath(PROJ)); n=r.split(os.sep)[0]; d=os.path.join(PROJ,n)
    if n=='..' or not os.path.exists(os.path.join(d,'state.json')): return
    with open(os.path.join(d,'timing.jsonl'),'a',encoding='utf-8') as f: f.write(json.dumps(dict(t=time.time(),kind=kind,sec=round(sec,2),file=r),ensure_ascii=False)+'\n')
