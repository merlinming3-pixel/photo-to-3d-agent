"""真人动捕（CMU BVH）→ MakeHuman game_engine 骨架。
原则：每根骨头按解剖坐标系对接（骨长方向 + 关节轴或手心朝向），不靠猜角度；动作幅度原样保留，不压小。
用法见 examples/demo_walk.py。坐标 y 向上，面朝 +z。"""
import math,os,sys,numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d as g1
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bvh
from anatomy import unit,palm
SRC={'pelvis':'Hips','spine_01':'LowerBack','spine_02':'Spine','spine_03':'Spine1','neck_01':'Neck1','head':'Head'}
for _s,_S in (('l','Left'),('r','Right')): SRC.update({a+'_'+_s:_S+b for a,b in (('thigh','UpLeg'),('calf','Leg'),('foot','Foot'),('clavicle','Shoulder'),('upperarm','Arm'),('lowerarm','ForeArm'),('hand','Hand'))})
sstep=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def frame(d,s): x=unit(d); z=unit(np.cross(x,s)); return R.from_matrix(np.stack([x,np.cross(z,x),z],-1))
def minrot(a,b): a,b=unit(a),unit(b); v=np.cross(a,b); s=np.linalg.norm(v); return R.from_rotvec(v/(s+1e-12)*np.arctan2(s,a@b))
class Motion:
    def __init__(m,human): m.h=human; m.n=human['names']; m.H,m.T,m.par=human['H'],human['T'],human['par']; m.i=m.n.index; m.G=[None]*len(m.n); m.root=None; m.P0={k:m.H[j] for j,k in enumerate(m.n)}; m.F0=m._rest(); b=np.unique(human['F'][human['G']=='body']); V=human['V'][b]; m.sole={s:(lambda q:q[np.r_[q[:,2].argsort()[:10],q[:,2].argsort()[-14:]]])(V[(V[:,1]<.02)&(V[:,0]*(1 if s=='l' else -1)>0)]*[1,0,1]) for s in 'lr'}
    def _rest(m):
        P,o=m.P0,{}
        for s in 'lr':
            u=P['lowerarm_'+s]-P['upperarm_'+s]; f=P['hand_'+s]-P['lowerarm_'+s]; h,a,n=palm(P,s); hg=np.cross(unit(u),unit(f)); hg=hg if np.linalg.norm(hg)>.12 else np.cross(f,[0,0,1.])*-1      # 手臂几乎伸直时：肘向前弯
            o.update({'upperarm_'+s:frame(u,hg),'lowerarm_'+s:frame(f,hg),'hand_'+s:frame(h,a),'thigh_'+s:frame(P['calf_'+s]-P['thigh_'+s],[1,0,0]),'calf_'+s:frame(P['foot_'+s]-P['calf_'+s],[1,0,0]),'foot_'+s:frame((P['ball_'+s]-P['foot_'+s])*[1,0,1],[0,1,0]),'clavicle_'+s:frame(P['upperarm_'+s]-P['clavicle_'+s],[0,1,0])})
        return o
    def from_bvh(m,path,true_fps=None,start=6,end=None,fps=24):
        """true_fps：文件里帧率标错时填真实值（先用 bvh.py 查）"""
        b=bvh.load(path); G,P,rd=b['G'],b['P'],b['rest']; sf=true_fps or b['fps']; t=np.arange(start,(end or len(P['Hips']))-1,sf/fps); i0=t.astype(int); w=t-i0
        G={k:v[i0]*R.from_rotvec((v[i0].inv()*v[i0+1]).as_rotvec()*w[:,None]) for k,v in G.items()}; P={k:v[i0]*(1-w[:,None])+v[i0+1]*w[:,None] for k,v in P.items()}; n=len(t); leg=lambda a:np.linalg.norm(rd['LeftLeg'])+np.linalg.norm(rd['LeftUpLeg'])
        v=P['Hips'][-1]-P['Hips'][0]; fw=v if np.linalg.norm(v*[1,0,1])>leg(0) else G['Hips'].apply([0,0,1.]).mean(0); Y=R.from_euler('y',-math.atan2(fw[0],fw[2])); G={k:Y*q for k,q in G.items()}; P={k:Y.apply(q) for k,q in P.items()}
        sc=(np.linalg.norm(m.P0['calf_l']-m.P0['thigh_l'])+np.linalg.norm(m.P0['foot_l']-m.P0['calf_l']))/leg(0); m.root=P['Hips']*sc; F={}
        for s,S in (('l','Left'),('r','Right')):
            x=1. if s=='l' else -1.; hg=np.cross(unit(P[S+'ForeArm']-P[S+'Arm']),unit(P[S+'Hand']-P[S+'ForeArm'])); k=np.linalg.norm(hg,axis=1)>.25; k=k if k.any() else slice(None); ax=lambda j:unit(G[S+j][k].inv().apply(hg[k]).mean(0))
            F.update({'upperarm_'+s:frame(rd[S+'Arm'],ax('Arm')),'lowerarm_'+s:frame(rd[S+'ForeArm'],ax('ForeArm')),'hand_'+s:frame([x,0,0],[0,0,1.]),'thigh_'+s:frame(rd[S+'UpLeg'],[1,0,0]),'calf_'+s:frame(rd[S+'Leg'],[1,0,0]),'clavicle_'+s:frame([x,0,0],[0,1.,0])})
        for j,k in enumerate(m.n):
            if k in SRC and not k.startswith('foot'): m.G[j]=G[SRC[k]]*F[k]*m.F0[k].inv() if k in F else G[SRC[k]]
        for s,S in (('l','Left'),('r','Right')):       # 脚：踩平的那几帧定为脚底水平
            g=G[S+'Foot']; an,to=P[S+'Foot'],P[S+'ToeBase']; q=np.linalg.norm(np.gradient(an,axis=0),axis=1)+np.linalg.norm(np.gradient(to,axis=0),axis=1)+.6*(an[:,1]-an[:,1].min()); st=np.argsort(q)[:max(4,n//8)]; up=unit(g[st].inv().apply(np.tile([0,1.,0],(len(st),1))).mean(0)); fd=g[st].inv().apply(unit(to-an)[st]).mean(0); fd-=(fd@up)*up; m.G[m.i('foot_'+s)]=g*frame(fd,up)*m.F0['foot_'+s].inv()
        return m
    def torso(m,ref=None,lean=3.):
        """躯干、颈、头：只取相对变化，平均姿势用我们模型的站姿加一点前倾。ref=演员自然站立或走路的帧"""
        ref=slice(None) if ref is None else ref; old=list(m.G); mean=lambda r:r[ref].mean(); q=mean(old[0]); m.G[0]=old[0]*q.inv()*R.from_euler('x',lean*.35,degrees=True); i=m.i
        for k,a in (('spine_01',.25),('spine_02',.25),('spine_03',.15),('neck_01',-.45),('head',-.55),('clavicle_l',0),('clavicle_r',0)): j=i(k); p=m.par[j]; l=old[p].inv()*old[j]; m.G[j]=m.G[p]*l*mean(l).inv()*R.from_euler('x',a*lean,degrees=True)
        c=i('spine_03'); fix=m.G[c]*(old[c]*mean(old[c]).inv()).inv()
        for s in 'lr':
            for k in ('upperarm_','lowerarm_','hand_'): m.G[i(k+s)]=fix*old[i(k+s)]
        return m
    def _arm(m,s): return [j for j,k in enumerate(m.n) if k.endswith('_'+s) and k.split('_')[0] in ('upperarm','lowerarm','hand','twist','thumb','index','middle','ring','pinky') and m.G[j] is not None]
    def spread(m,l=0.,r=0.):
        """上臂整体外展（度），给衣服和背包留位置"""
        for s,g,d in (('l',1,l),('r',-1,r)):
            q=R.from_rotvec(m.G[m.i('spine_03')].apply([0,0,1.])*math.radians(d)*g)
            for j in m._arm(s): m.G[j]=q*m.G[j]
        return m
    def gain(m,s,k):
        """摆臂幅度围绕平均姿势乘 k。只用来把偏离实测正常值的幅度拉回去，别用来压小"""
        a=m.i('upperarm_'+s); c=m.G[m.i('spine_03')]; l=c.inv()*m.G[a]; q0=l.mean(); q=c*q0*R.from_rotvec((q0.inv()*l).as_rotvec()*k)*m.G[a].inv()
        for j in m._arm(s): m.G[j]=q*m.G[j]
        return m
    def wrist(m,s,rom=8.5,side=5.,mean=-6.,w0=9.,z=.35,fps=24):
        """CMU 数据的手腕是锁死的：用阻尼弹簧补上跟随，幅度标定到实测值"""
        f,a,b=palm(m.P0,s); fa=m.G[m.i('lowerarm_'+s)]; h=m.i('hand_'+s); n=len(fa); om=(fa[1:]*fa[:-1].inv()).as_rotvec()*fps; om=g1(np.r_[om[:1],om],1.,axis=0,mode='nearest'); Y=[]
        for ax,amp in ((a,rom),(b,side)):
            al=np.gradient((om*m.G[h].apply(ax)).sum(1))*fps; th=v=0.; y=np.zeros(n)
            for i in np.r_[np.arange(n)[::-1],np.arange(n)]:       # 先倒着预热一遍，开头不突兀
                for _ in range(8): v+=(-w0**2*th-2*z*w0*v-al[i])/(fps*8); th+=v/(fps*8)
                y[i]=th
            y=y-y.mean(); Y.append(y*np.radians(amp)/max(np.ptp(y),1e-6))
        m.G[h]=m.G[h]*R.from_rotvec(np.outer(Y[0]+math.radians(mean)*(1 if s=='r' else -1),a))*R.from_rotvec(np.outer(Y[1],b)); return m
    def fingers(m,s,curl=(14,16,10)):
        """放松微曲（度，从掌根到指尖）；张开用 (0,0,0)"""
        a=palm(m.P0,s)[1]*(1 if s=='r' else -1); h=m.G[m.i('hand_'+s)]
        for f in ('thumb','index','middle','ring','pinky'):
            c=0
            for k in (1,2,3): c+=curl[k-1]*(.4 if f=='thumb' else 1); m.G[m.i(f'{f}_0{k}_{s}')]=h*R.from_rotvec(a*math.radians(c))
        return m
    def finish(m):
        for s in 'lr':
            f,h=m.i('lowerarm_'+s),m.i('hand_'+s); d=m.H[h]-m.H[f]; a=palm(m.P0,s)[1]; m.G[m.i('twist_'+s)]=frame(m.G[f].apply(unit(d)),m.G[h].apply(a))*frame(d,a).inv(); m.G[m.i('ball_'+s)]=m.G[m.i('foot_'+s)]
        miss=[k for j,k in enumerate(m.n) if m.G[j] is None]; assert not miss,f'没有动作的骨头：{miss}'; return m
    def fk(m):
        X=np.zeros((len(m.root),len(m.n),3)); X[:,0]=m.root
        for j in range(1,len(m.n)): p=m.par[j]; X[:,j]=X[:,p]+m.G[p].apply(m.H[j]-m.H[p])
        return X
    def P(m): X=m.fk(); return {k:X[:,j] for j,k in enumerate(m.n)}
    def _soles(m,s,X): j=m.i('foot_'+s); return np.stack([X[:,j]+m.G[j].apply(v-m.H[j]) for v in m.sole[s]],1)
    def _pole(m,X,u,k,v):    # 膝盖朝向：腿快伸直时算不准，用前后帧平滑，否则会跳一帧
        kn=X[:,k]-X[:,u]; pp=kn-(kn*v).sum(1,keepdims=True)*v; l=np.linalg.norm(pp,axis=1,keepdims=True); pp=np.where(l>.03,pp,0); fw=m.G[0].apply([0,0,1.]); q=g1(pp,2.5,axis=0,mode='nearest')+.012*(fw-(fw*v).sum(1,keepdims=True)*v); q=unit(q-(q*v).sum(1,keepdims=True)*v); a=sstep(.05,.12,l); return unit(unit(pp)*a+q*(1-a))
    def _reach(m,s,tg,X):
        u,k,f=[m.i(x+'_'+s) for x in ('thigh','calf','foot')]; a=X[:,u]; l1,l2=np.linalg.norm(m.H[k]-m.H[u]),np.linalg.norm(m.H[f]-m.H[k]); v=tg-a; D=np.minimum(np.linalg.norm(v,axis=1),(l1+l2)*.999); v=unit(v); pl=m._pole(X,u,k,v); c=(l1**2+D**2-l2**2)/(2*l1*D); K=a+v*(l1*c)[:,None]+pl*(l1*np.sqrt(np.maximum(1-c**2,0)))[:,None]; F=a+v*D[:,None]
        q1=R.concatenate([minrot(x,y) for x,y in zip(X[:,k]-a,K-a)]); q2=R.concatenate([minrot(x,y) for x,y in zip(X[:,f]-X[:,k],F-K)]); m.G[u]=q1*m.G[u]; m.G[k]=q2*m.G[k]
    def ground(m,smooth=1.6):
        """贴地。站着换重心时 smooth 用 8，否则身体会被脚顶得一跳"""
        X=m.fk(); lo=np.minimum(*[m._soles(s,X)[...,1].min(1) for s in 'lr']); m.root[:,1]-=g1(lo,smooth,mode='nearest'); return m
    def lock(m,rep=2):
        """锁脚：抵消着地时的滑动和穿地"""
        for _ in range(rep):
            for s in 'lr':
                X=m.fk(); q=m._soles(s,X); h=q[...,1]; N=len(X); ct=(h[1:]<.018)&(h[:-1]<.018); dd=np.diff(q[...,[0,2]],axis=0); st=ct.any(1); d=(dd*ct[...,None]).sum(1)/np.maximum(ct.sum(1),1)[:,None]; sp=np.linalg.norm(d,axis=1); on=np.r_[st[0],st]&(np.r_[sp[:1],sp]<.03); off=np.full((N,2),np.nan); i=0
                while i<N:
                    j=i
                    if on[i]:
                        while j+1<N and on[j+1]: j+=1
                        if j-i>=3: r=np.r_[[[0,0]],np.cumsum(d[i:j],axis=0)]; off[i:j+1]=r.mean(0)-r
                    i=j+1
                ok=np.where(~np.isnan(off[:,0]))[0]; off=np.stack([np.interp(np.arange(N),ok,off[ok,c]) if len(ok) else np.zeros(N) for c in (0,1)],1); off=g1(off,.8,axis=0,mode='nearest'); up=g1(np.maximum(-h.min(1),0),.7,mode='nearest'); m._reach(s,X[:,m.i('foot_'+s)]+np.c_[off[:,0],up,off[:,1]],X)
        for s in 'lr': m.G[m.i('ball_'+s)]=m.G[m.i('foot_'+s)]
        return m
    def slide(m):
        """着地时每帧滑动（米）：中位、90%"""
        r=[]
        for s in 'lr': q=m._soles(s,m.fk()); h=q[...,1]; k=(h[1:]<.008)&(h[:-1]<.008); d=np.linalg.norm(np.diff(q[...,[0,2]],axis=0),axis=2); L=d[k]; L=L[L<.03]; r+=list(L)
        return (float(np.median(r)),float(np.percentile(r,90))) if r else (0.,0.)
    def skin(m,V,W):
        X=m.fk(); return np.stack([sum(W[:,j:j+1]*(X[t,j]+(V-m.H[j])@m.G[j][t].as_matrix().T) for j in range(len(m.n))) for t in range(len(X))])
