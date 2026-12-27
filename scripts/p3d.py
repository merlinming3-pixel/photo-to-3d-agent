#!/usr/bin/env python3
"""项目状态和关卡。智能体靠它决定“过、重做、还是取最好的一版继续”，不靠自觉。

  p3d.py new 名字 --tracks person,motion --main 照片路径 [--real-person] [--desc 说明] [--until S1]
                                 --until：人只要做到某一步时用，做完那步就停
  p3d.py extend [--until 步骤]   人看完说继续时，接上后面的步骤
  p3d.py status [名字]           看进度和下一步
  p3d.py begin [名字]            开始当前这一步（记一次尝试）
  p3d.py score 分数 --by critic --file 成果.png [--must 必须修的问题 ...] [--note 说明]
  p3d.py feedback "人的意见" [--step P1]      记下人的意见；带 --step 就退回那一步
  p3d.py resolve 编号 --evidence "哪几帧、量到多少"   一条意见修好了
  p3d.py brief [名字]            给评审的核对清单（主参考、过关线、人提过的意见）
  p3d.py use 名字                切换当前项目
"""
import argparse,json,os,shutil,sys,time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ=os.environ.get('P3D_PROJECTS',os.path.join(ROOT,'projects')); CUR=os.path.join(PROJ,'.current')
CFG=json.load(open(os.path.join(ROOT,'config','steps.json'),encoding='utf-8'))
now=lambda:time.strftime('%Y-%m-%d %H:%M')

def fail(m): print('✗ '+m); sys.exit(1)
def cur(name=None):
    if name: return name
    if not os.path.exists(CUR): fail('还没有项目，先运行 p3d.py new')
    return open(CUR,encoding='utf-8').read().strip()
def load(name):
    p=os.path.join(PROJ,name,'state.json')
    if not os.path.exists(p): fail(f'找不到项目：{name}')
    return json.load(open(p,encoding='utf-8'))
def save(s):
    p=os.path.join(PROJ,s['name'],'state.json'); t=p+'.tmp'; json.dump(s,open(t,'w',encoding='utf-8'),ensure_ascii=False,indent=1); os.replace(t,p)
def step(s): return s['steps'][s['at']] if s['at']<len(s['steps']) else None

def cut(st,until):
    if not until: return st
    k=[i for i,x in enumerate(st) if x['id']==until]
    if not k: fail(f'没有这一步：{until}，可选 '+' '.join(x['id'] for x in st))
    return st[:k[0]+1]

def build_steps(tracks):
    out=[]; seen=set()
    for t in tracks:
        if t not in CFG['tracks']: fail(f'没有这条线：{t}，可选 {",".join(CFG["tracks"])}')
        for x in CFG['tracks'][t]['steps']:
            if x['id'] in ('R0','R1','Z') and x['id'] in seen: continue
            if x['id']=='Z': continue
            seen.add(x['id']); out.append(dict(x,track=t,attempts=[],status='todo'))
    z=[x for x in CFG['tracks'][tracks[-1]]['steps'] if x['id']=='Z'][0]
    return out+[dict(z,track='all',attempts=[],status='todo')]

def cmd_new(a):
    if not a.name or os.sep in a.name or a.name.startswith('.'): fail('名字不能含路径')
    steps=cut(build_steps(a.tracks.split(',')),a.until); d=os.path.join(PROJ,a.name)
    if os.path.exists(os.path.join(d,'state.json')): fail('同名项目已存在')
    if a.main and not os.path.exists(a.main): fail(f'主参考不存在：{a.main}')
    for k in ('refs','work','archive','out'): os.makedirs(os.path.join(d,k),exist_ok=True)
    main=''
    if a.main: main=os.path.join('refs','main'+os.path.splitext(a.main)[1].lower()); shutil.copy2(a.main,os.path.join(d,main))
    s=dict(name=a.name,desc=a.desc,created=now(),real_person=a.real_person,main_ref=main,tracks=a.tracks.split(','),at=0,feedback=[],log=[],until=a.until,steps=steps)
    save(s); open(CUR,'w',encoding='utf-8').write(a.name); print(f'✓ 建好项目：{a.name}'); show(s)

def show(s):
    print(f"\n项目：{s['name']}  主参考：{s['main_ref'] or '（未设）'}"+('  真人：不进开源仓库，动作只出灰色白模' if s['real_person'] else ''))
    for i,x in enumerate(s['steps']):
        b=max([q['score'] for q in x['attempts'] if q['score'] is not None],default=None)
        m={'pass':'✓','best':'△','todo':' ','doing':'…','retry':'↻'}[x['status']]
        print(f" {'→' if i==s['at'] else ' '} [{m}] {x['id']:<3}{x['name']}  过关线 {x['pass']}"+(f'  最好 {b:g}' if b is not None else '')+('  实验' if x.get('experimental') else ''))
    o=[f for f in s['feedback'] if not f['done']]
    if o: print('还没解决的意见：'); [print(f"  #{f['id']} {f['text']}") for f in o]
    x=step(s); print(('说好做到 '+s['until']+'，已经完成。给人看，等人说继续再 extend' if s.get('until') else '下一步：全部完成，可以交付') if x is None else f"下一步：{x['id']} {x['name']}（{x['agent']}）")

def cmd_extend(a):
    s=load(cur(a.name)); full=build_steps(s['tracks']); n=len(s['steps'])
    if n>=len(full): fail('后面没有更多步骤了')
    new=cut(full,a.until)
    if len(new)<=n: fail(f'{a.until} 已经在计划里')
    s['steps']+=new[n:]; s['until']=a.until; save(s); show(s)

def cmd_begin(a):
    s=load(cur(a.name)); x=step(s)
    if x is None: fail('已经全部完成')
    if x['status']=='doing': print('这一步已经开始，继续做'); return
    x['attempts'].append(dict(n=len(x['attempts'])+1,start=now(),score=None,file='',must=[],note='')); x['status']='doing'; save(s)
    print(f"▶ {x['id']} {x['name']}：第 {len(x['attempts'])} 次尝试，过关线 {x['pass']}，交给 {x['agent']}")
    prev=[q for q in x['attempts'][:-1] if q['must']]
    if prev: print('上次评审要求必须修：'); [print('  - '+m) for m in prev[-1]['must']]

def cmd_score(a):
    s=load(cur(a.name)); x=step(s)
    if x is None: fail('已经全部完成')
    if x['status']!='doing': fail('这一步还没开始，先运行 begin')
    if not 0<=a.score<=10: fail('分数要在 0 到 10 之间')
    if a.by=='self': fail('做的人不能给自己打分，请让 critic 评，或由人打分（--by human）')
    d=os.path.join(PROJ,s['name']); q=x['attempts'][-1]; f=''
    if a.file:
        if not os.path.exists(a.file): fail(f'成果文件不存在：{a.file}')
        f=os.path.join('archive',f"{s['at']:02d}_{x['id']}_{x['name']}",f"第{q['n']}次_{a.score:g}分_{os.path.basename(a.file)}"); os.makedirs(os.path.dirname(os.path.join(d,f)),exist_ok=True); shutil.copy2(a.file,os.path.join(d,f))
    elif a.by!='human': fail('要带上成果文件 --file，才能存档和对比')
    q.update(score=a.score,by=a.by,file=f,must=a.must or [],note=a.note,end=now())
    openfb=[k for k in s['feedback'] if not k['done'] and k['step'] in (None,x['id'])]
    ok=a.score>=x['pass'] and not q['must'] and not (openfb and a.by!='human')
    if a.by=='human' and a.score>=x['pass']:
        ok=True
        for k in openfb: k.update(done=True,evidence='人工确认')
    q['round']=s.get('round',0); n=len([k for k in x['attempts'] if k['score'] is not None and k.get('round')==s.get('round',0)])
    if ok: x['status']='pass'; x['chosen']=q['n']; s['at']+=1; v=f"PASS {x['id']} {a.score:g} 分，过关"
    elif n>=CFG['max_attempts']:
        b=max([k for k in x['attempts'] if k['score'] is not None],key=lambda k:(k['score'],k['n'])); x['status']='best'; x['chosen']=b['n']; s['at']+=1; v=f"BEST {x['id']} 试了 {n} 次没过，取第 {b['n']} 次（{b['score']:g} 分）继续，已记入问题清单"
        s.setdefault('issues',[]).append(dict(step=x['id'],score=b['score'],must=b['must'],note=b['note']))
    else:
        x['status']='retry'; why=[]
        if a.score<x['pass']: why.append(f"低于过关线 {x['pass']}")
        if q['must']: why.append(f"有 {len(q['must'])} 处必须修")
        if openfb: why.append('人的意见还没逐条确认：'+'、'.join('#%d'%k['id'] for k in openfb))
        v=f"RETRY {x['id']} {a.score:g} 分："+'；'.join(why)+f"（还可再试 {CFG['max_attempts']-n} 次）"
    s['log'].append(dict(t=now(),step=x['id'],verdict=v)); save(s); print(v); y=step(s)
    print(('说好做到 '+s['until']+'，已经完成。给人看，等人说继续再 extend' if s.get('until') else '全部完成，去做交付说明') if y is None else f"接着做：{y['id']} {y['name']}（{y['agent']}）。不用等人回复。")

def cmd_feedback(a):
    s=load(cur(a.name)); i=len(s['feedback'])+1; s['feedback'].append(dict(id=i,text=a.text,step=a.step,done=False,evidence='',t=now()))
    print(f'✓ 记下意见 #{i}')
    if a.step:
        k=[n for n,x in enumerate(s['steps']) if x['id']==a.step]
        if not k: fail(f'没有这一步：{a.step}')
        s['round']=s.get('round',0)+1
        for x in s['steps'][k[0]:]: x['status']='todo'; x.pop('chosen',None)
        s['at']=k[0]; print(f'↩ 退回 {a.step}，后面的步骤会重做；旧版本都还在 archive 里')
    save(s); show(s)

def cmd_resolve(a):
    s=load(cur(a.name)); k=[f for f in s['feedback'] if f['id']==a.id]
    if not k: fail('没有这条意见')
    if len(a.evidence.strip())<4: fail('要写清证据：哪几帧、量到多少')
    k[0].update(done=True,evidence=a.evidence); save(s); print(f'✓ 意见 #{a.id} 标为已解决：{a.evidence}')

def cmd_brief(a):
    s=load(cur(a.name)); x=step(s)
    if x is None: fail('已经全部完成')
    d=os.path.join(PROJ,s['name']); print(f"步骤：{x['id']} {x['name']}\n主参考：{os.path.join(d,s['main_ref']) if s['main_ref'] else '（无）'}\n过关线：{x['pass']}"+('（决定像不像，从严）' if x.get('like') else '')+('\n注意：这条线经验还不成熟，没有参考可比的部分要写明' if x.get('experimental') else ''))
    print('人提过的意见，逐条写 已修好 / 部分 / 没修好，并给出证据：'); [print(f"  #{f['id']} {f['text']}"+('（之前标为已解决，确认没有倒退）' if f['done'] else '')) for f in s['feedback']] or print('  （暂无）')
    l=[q for q in x['attempts'] if q['score'] is not None]
    if l: print('上次的必须修项：'); [print('  - '+m) for m in l[-1]['must']]

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); u=p.add_subparsers(dest='c',required=True)
    q=u.add_parser('new'); q.add_argument('name'); q.add_argument('--tracks',default='scene'); q.add_argument('--main'); q.add_argument('--real-person',action='store_true'); q.add_argument('--desc',default=''); q.add_argument('--until'); q.set_defaults(f=cmd_new)
    q=u.add_parser('extend'); q.add_argument('name',nargs='?'); q.add_argument('--until'); q.set_defaults(f=cmd_extend)
    q=u.add_parser('status'); q.add_argument('name',nargs='?'); q.set_defaults(f=lambda a:show(load(cur(a.name))))
    q=u.add_parser('begin'); q.add_argument('name',nargs='?'); q.set_defaults(f=cmd_begin)
    q=u.add_parser('score'); q.add_argument('score',type=float); q.add_argument('--by',choices=('critic','human','self'),required=True); q.add_argument('--file'); q.add_argument('--must',nargs='*'); q.add_argument('--note',default=''); q.add_argument('--name'); q.set_defaults(f=cmd_score)
    q=u.add_parser('feedback'); q.add_argument('text'); q.add_argument('--step'); q.add_argument('--name'); q.set_defaults(f=cmd_feedback)
    q=u.add_parser('resolve'); q.add_argument('id',type=int); q.add_argument('--evidence',required=True); q.add_argument('--name'); q.set_defaults(f=cmd_resolve)
    q=u.add_parser('brief'); q.add_argument('name',nargs='?'); q.set_defaults(f=cmd_brief)
    q=u.add_parser('use'); q.add_argument('name'); q.set_defaults(f=lambda a:(load(a.name),open(CUR,'w',encoding='utf-8').write(a.name),print('当前项目：'+a.name)))
    a=p.parse_args(); a.f(a)
if __name__=='__main__': main()
