#!/usr/bin/env python3
"""项目状态和关卡。智能体靠它决定“过、重做、还是取最好的一版继续”，不靠自觉。

  p3d.py new 名字 --tracks person,motion --main 照片路径 [--real-person] [--desc 说明] [--until S1]
                                 --until：人只要做到某一步时用，做完那步就停
  p3d.py extend [--until 步骤]   人看完说继续时，接上后面的步骤
  p3d.py status [名字]           看进度和下一步
  p3d.py begin [名字]            开始当前这一步（记一次尝试）
  p3d.py split 主楼 植物 道具    把这一步拆成几块，分给几个子智能体同时做；返工时只写要重做的块
  p3d.py part 主楼 start|done [--file 成果.blend]   一块开始、做完。全部做完才能打分
  p3d.py score 分数 --by critic --file 成果.png [--views 多角度.png] [--draft] [--must 必须修的问题 ...] [--note 说明]
                                 --draft：这是低清草稿。草稿够分不算过关，要再出高清复核一次
  p3d.py time [名字]             每一步用了多久：制作、评审、渲染、分工省了多少
  p3d.py feedback "人的意见" [--step P1]      记下人的意见；带 --step 就退回那一步
  p3d.py resolve 编号 --evidence "哪几帧、量到多少"   一条意见修好了
  p3d.py brief [名字]            给评审的核对清单（主参考、过关线、人提过的意见）
  p3d.py use 名字                切换当前项目
"""
import argparse,contextlib,fcntl,json,os,shutil,sys,time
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
@contextlib.contextmanager
def lock():
    """几个子智能体会同时改状态，排队写，免得互相盖掉"""
    os.makedirs(PROJ,exist_ok=True)
    with open(os.path.join(PROJ,'.lock'),'w') as f: fcntl.flock(f,fcntl.LOCK_EX); yield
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
    x['attempts'].append(dict(n=len(x['attempts'])+1,start=now(),t0=time.time(),score=None,file='',must=[],note='')); x['status']='doing'; save(s)
    print(f"▶ {x['id']} {x['name']}：第 {len(x['attempts'])} 次尝试，过关线 {x['pass']}，交给 {x['agent']}")
    prev=[q for q in x['attempts'][:-1] if q['must']]
    if prev: print('上次评审要求必须修：'); [print('  - '+m) for m in prev[-1]['must']]

def cmd_split(a):
    s=load(cur(a.name)); x=step(s)
    if x is None or x['status']!='doing': fail('这一步还没开始，先运行 begin')
    if len(set(a.parts))<len(a.parts) or any(not k or k.startswith('.') or '/' in k or os.sep in k for k in a.parts): fail('块的名字不能重复，也不能含路径')
    P=x.setdefault('parts',{})
    for k in a.parts: os.makedirs(os.path.join(PROJ,s['name'],'work','parts',k),exist_ok=True); P[k]=dict(status='todo',file='',t0=None,t1=None,n=x['attempts'][-1]['n'])
    save(s); print('✓ 这次要做：'+'、'.join(a.parts)+'。同时派出去，各自只写 work/parts/自己的名字/')
    keep=[k for k in P if k not in a.parts]
    if keep: print('  沿用上次的：'+'、'.join(keep))

def cmd_part(a):
    s=load(cur(a.name)); x=step(s); P=(x or {}).get('parts',{})
    if a.part not in P: fail(f'这一步没有这一块：{a.part}，可选 {"、".join(P) or "（还没 split）"}')
    if x['status']!='doing': fail('这一步还没开始，先运行 begin')
    q=P[a.part]
    if a.do=='start': q.update(status='doing',t0=time.time(),t1=None)
    else:
        if not a.file or not os.path.exists(a.file): fail('做完要带上成果文件 --file，而且文件要存在')
        if q['t0'] is None: fail('这一块还没 start')
        q.update(status='done',t1=time.time(),file=os.path.abspath(a.file))
    save(s); left=[k for k in P if P[k]['status']!='done']; print(f'✓ {a.part} '+('开始' if a.do=='start' else '做完')+('，还差：'+'、'.join(left) if left else '。全部做完，可以合并：scripts/scene/merge.py'))

def cmd_time(a):
    s=load(cur(a.name)); f=os.path.join(PROJ,s['name'],'timing.jsonl'); R=[json.loads(l) for l in open(f,encoding='utf-8')] if os.path.exists(f) else []
    m=lambda v:f'{v/60:.1f} 分'; tot=dict(做=0,评=0,渲=0); print(f"项目：{s['name']}（渲染时间包含在制作和评审里，不要再加一遍）")
    for x in s['steps']:
        for q in x['attempts']:
            if 't0' not in q: continue
            e=q.get('t1') or time.time(); r=q.get('t_review') or e; z=[k['sec'] for k in R if q['t0']<=k['t']<=e]; tot['做']+=r-q['t0']; tot['评']+=e-r; tot['渲']+=sum(z)
            print(f"  {x['id']:<3}第 {q['n']} 次  制作 {m(r-q['t0'])}  评审 {m(e-r)}  其中渲染 {m(sum(z))}（{len(z)} 次）"+('' if q.get('t1') else '  还在做'))
            for w in q.get('parts_time',[]): print(f"       分工：{w['names']}  各块合计 {m(w['sum'])}，实际 {m(w['wall'])}，省 {m(w['sum']-w['wall'])}")
    print(f"合计  制作 {m(tot['做'])}  评审 {m(tot['评'])}  其中渲染 {m(tot['渲'])}")

def cmd_score(a):
    s=load(cur(a.name)); x=step(s)
    if x is None: fail('已经全部完成')
    if x['status']!='doing': fail('这一步还没开始，先运行 begin')
    if not 0<=a.score<=10: fail('分数要在 0 到 10 之间')
    if a.by=='self': fail('做的人不能给自己打分，请让 critic 评，或由人打分（--by human）')
    left=[k for k,w in x.get('parts',{}).items() if w['status']!='done']
    if left: fail('还有几块没做完，不能打分：'+'、'.join(left))
    if a.views and not os.path.exists(a.views): fail(f'多角度图不存在：{a.views}')
    if x.get('views') and a.by=='critic' and not a.views: fail('这一步要看多个角度，用 scripts/views.py 出图，再带上 --views')
    d=os.path.join(PROJ,s['name']); q=x['attempts'][-1]; f=''
    if a.file:
        if not os.path.exists(a.file): fail(f'成果文件不存在：{a.file}')
        f=os.path.join('archive',f"{s['at']:02d}_{x['id']}_{x['name']}",f"第{q['n']}次_{a.score:g}分_{os.path.basename(a.file)}"); os.makedirs(os.path.dirname(os.path.join(d,f)),exist_ok=True); shutil.copy2(a.file,os.path.join(d,f))
    elif a.by!='human': fail('要带上成果文件 --file，才能存档和对比')
    if a.views: v=os.path.join(os.path.dirname(f) or 'archive',f"第{q['n']}次_多角度_{os.path.basename(a.views)}"); os.makedirs(os.path.dirname(os.path.join(d,v)),exist_ok=True); shutil.copy2(a.views,os.path.join(d,v)); q['views']=v
    if a.draft and a.by=='critic' and a.score>=x['pass'] and not a.must and not [k for k in s['feedback'] if not k['done'] and k['step'] in (None,x['id'])]:
        q['draft']=a.score; s['log'].append(dict(t=now(),step=x['id'],verdict=f"DRAFT {x['id']} {a.score:g} 分")); save(s); print(f"DRAFT {x['id']} 草稿 {a.score:g} 分，够了。现在出高清图，再评一次（不带 --draft），才算过关"); return
    q.update(score=a.score,by=a.by,file=f,must=a.must or [],note=a.note,end=now(),t1=time.time())
    W=[(k,w) for k,w in x.get('parts',{}).items() if w['n']==q['n'] and w['t1']]
    if W: q['parts_time']=[dict(names='、'.join(k for k,_ in W),sum=sum(w['t1']-w['t0'] for _,w in W),wall=max(w['t1'] for _,w in W)-min(w['t0'] for _,w in W))]
    openfb=[k for k in s['feedback'] if not k['done'] and k['step'] in (None,x['id'])]
    ok=a.score>=x['pass'] and not q['must'] and not (openfb and a.by!='human')
    if a.by=='human' and a.score>=x['pass']:
        ok=True
        for k in openfb: k.update(done=True,evidence='人工确认')
    q['round']=s.get('round',0); n=len([k for k in x['attempts'] if k['score'] is not None and k.get('round')==s.get('round',0)])
    if ok: x['status']='pass'; x['chosen']=q['n']; s['at']+=1; v=f"PASS {x['id']} {a.score:g} 分，过关"
    elif n>=CFG['max_attempts']:
        b=max([k for k in x['attempts'] if k['score'] is not None and k.get('round')==s.get('round',0)],key=lambda k:(k['score'],k['n'])); x['status']='best'; x['chosen']=b['n']; s['at']+=1; v=f"BEST {x['id']} 试了 {n} 次没过，取第 {b['n']} 次（{b['score']:g} 分）继续，已记入问题清单"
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
    s=load(cur(a.name))
    if a.step and a.step not in [x['id'] for x in s['steps']]: fail(f'没有这一步：{a.step}，意见没有记下。可选 '+' '.join(x['id'] for x in s['steps']))
    i=len(s['feedback'])+1; s['feedback'].append(dict(id=i,text=a.text,step=a.step,done=False,evidence='',t=now()))
    print(f'✓ 记下意见 #{i}')
    if a.step:
        k=[n for n,x in enumerate(s['steps']) if x['id']==a.step]
        s['round']=s.get('round',0)+1
        for x in s['steps'][k[0]:]: x['status']='todo'; x.pop('chosen',None)
        for x in s['steps'][k[0]+1:]: x.pop('parts',None)      # 前面改了，后面各块都要重做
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
    if x['status']=='doing' and 't0' in x['attempts'][-1]: x['attempts'][-1].setdefault('t_review',time.time()); save(s)      # 开始评审的时间
    if x.get('views'): print('这一步要看多个角度：除了和主参考同机位的图，还要看 scripts/views.py 出的图')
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
    q=u.add_parser('score'); q.add_argument('score',type=float); q.add_argument('--by',choices=('critic','human','self'),required=True); q.add_argument('--file'); q.add_argument('--views'); q.add_argument('--draft',action='store_true'); q.add_argument('--must',nargs='*'); q.add_argument('--note',default=''); q.add_argument('--name'); q.set_defaults(f=cmd_score)
    q=u.add_parser('feedback'); q.add_argument('text'); q.add_argument('--step'); q.add_argument('--name'); q.set_defaults(f=cmd_feedback)
    q=u.add_parser('resolve'); q.add_argument('id',type=int); q.add_argument('--evidence',required=True); q.add_argument('--name'); q.set_defaults(f=cmd_resolve)
    q=u.add_parser('brief'); q.add_argument('name',nargs='?'); q.set_defaults(f=cmd_brief)
    q=u.add_parser('split'); q.add_argument('parts',nargs='+'); q.add_argument('--name'); q.set_defaults(f=cmd_split)
    q=u.add_parser('part'); q.add_argument('part'); q.add_argument('do',choices=('start','done')); q.add_argument('--file'); q.add_argument('--name'); q.set_defaults(f=cmd_part)
    q=u.add_parser('time'); q.add_argument('name',nargs='?'); q.set_defaults(f=cmd_time)
    q=u.add_parser('use'); q.add_argument('name'); q.set_defaults(f=lambda a:(load(a.name),open(CUR,'w',encoding='utf-8').write(a.name),print('当前项目：'+a.name)))
    a=p.parse_args()
    with lock(): a.f(a)
if __name__=='__main__': main()
