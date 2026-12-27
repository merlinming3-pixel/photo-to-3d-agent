"""MakeHuman 底模（CC0）+ 自带的 game_engine 骨架和权重。输出 y 向上、米、面朝 +z。"""
import gzip,json,os,numpy as np
D=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'assets','mpfb2','src','mpfb','data')
def _obj():
    V,F,G,g=[],[],[],''
    for l in open(os.path.join(D,'3dobjs','base.obj')):
        if l[:2]=='v ': V.append([float(x) for x in l.split()[1:4]])
        elif l[:2]=='g ': g=l.split()[1]
        elif l[:2]=='f ': q=[int(x.split('/')[0])-1 for x in l.split()[1:]]; F.append(q if len(q)==4 else q+[q[-1]]); G.append(g)
    return np.array(V),np.array(F),np.array(G)
def _target(p):
    d=[l.split() for l in gzip.open(os.path.join(D,'targets',p+'.target.gz'),'rt') if l.strip() and l[0]!='#']; return np.array([int(x[0]) for x in d],int),np.array([[float(y) for y in x[1:4]] for x in d]).reshape(-1,3)
def build(gender='female',ethnic='caucasian',age='young',muscle='average',weight='average',height=1.68):
    if not os.path.exists(D): raise FileNotFoundError('先运行 python3 scripts/fetch_assets.py mpfb2')
    V,F,G=_obj()
    for p in (f'macrodetails/{ethnic}-{gender}-{age}',f'macrodetails/universal-{gender}-{age}-{muscle}muscle-{weight}weight'): i,d=_target(p); V[i]+=d
    b=np.unique(F[G=='body']); V*=height/np.ptp(V[b,1]); V[:,1]-=V[b,1].min(); rd=lambda n:(lambda j:j)(json.load(open(os.path.join(D,'rigs','standard',n)))); rg=rd('rig.game_engine.json'); rg=rg.get('bones',rg); wt=rd('weights.game_engine.json'); wt=wt.get('weights',wt); jc=lambda n:V[np.unique(F[G==n])].mean(0); names=[]
    def add(n): names.append(n); [add(k) for k,v in rg.items() if v.get('parent')==n]
    add('pelvis'); pt=lambda s:jc(s['cube_name']) if s.get('strategy')=='CUBE' else V[s['vertex_indices']].mean(0); H=np.array([pt(rg[n]['head']) for n in names]); T=np.array([pt(rg[n]['tail']) for n in names]); par=[names.index(rg[n]['parent']) if rg[n].get('parent') in names else -1 for n in names]; W=np.zeros((len(V),len(names)))
    for i,n in enumerate(names):
        if n in wt: q=np.array(wt[n]); W[q[:,0].astype(int),i]=q[:,1]
    for s in 'lr':      # 前臂扭转骨：手掌翻转沿前臂过渡，手腕不拧麻花
        i,h=names.index('lowerarm_'+s),names.index('hand_'+s); d=H[h]-H[i]; t=np.clip((V-H[i])@d/(d@d),0,1); u=np.clip((t-.1)/.85,0,1); f=.95*u*u*(3-2*u); w=W[:,i].copy(); W=np.c_[W,w*f]; W[:,i]=w*(1-f); names.append('twist_'+s); par.append(i); H=np.r_[H,[H[i]+d*.5]]; T=np.r_[T,[H[h]]]
    W/=np.maximum(W.sum(1,keepdims=True),1e-9); return dict(V=V,F=F,G=G,names=names,H=H,T=T,par=par,W=W,ground=0.)
