#!/usr/bin/env python3
"""Stop 钩子：刚打完分、还有下一步、又没人喊停时，不让主智能体停下来等人。
只在“上一步刚出结论、下一步还没开始”时拦一次；同一处连拦 2 次就放行，避免死循环。
想让它停：在项目根目录建一个空文件 PAUSE，或直接告诉智能体暂停。"""
import json,os,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PROJ=os.environ.get('P3D_PROJECTS',os.path.join(ROOT,'projects'))
try: json.load(sys.stdin)
except Exception: pass
try:
    if os.path.exists(os.path.join(ROOT,'PAUSE')): sys.exit(0)
    n=open(os.path.join(PROJ,'.current'),encoding='utf-8').read().strip(); s=json.load(open(os.path.join(PROJ,n,'state.json'),encoding='utf-8'))
except Exception: sys.exit(0)
if s['at']>=len(s['steps']) or not s['log']: sys.exit(0)
x=s['steps'][s['at']]
if x['status'] not in ('todo','retry'): sys.exit(0)      # 正在做（可能在等子智能体），不拦
key=f"{n}|{s['at']}|{len(s['log'])}|{len(s['feedback'])}"; f=os.path.join(PROJ,'.keep'); k,c='',0
if os.path.exists(f):
    try: k,c=open(f,encoding='utf-8').read().rsplit('#',1); c=int(c)
    except Exception: k,c='',0
c=c+1 if k==key else 1
if c>2: sys.exit(0)
open(f,'w',encoding='utf-8').write(f'{key}#{c}')
print(f"项目“{n}”还没做完，下一步是 {x['id']} {x['name']}。按规则不用等人回复：运行 python3 scripts/p3d.py begin，然后继续。如果人刚才明确说了暂停或在问别的事，就正常结束。",file=sys.stderr); sys.exit(2)
