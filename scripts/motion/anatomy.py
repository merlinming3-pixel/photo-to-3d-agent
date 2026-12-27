"""解剖学角度。坐标：y 向上，人面朝 +z，左侧 +x。P 是 {关节名: (帧,3)}，关节名用 game_engine 骨架的叫法。
正常值来自 36 名健康成人步行实测（PMC6935151，Table 2）：幅度均值、标准差，平均角均值、标准差。"""
import numpy as np
NORM={'肩前后摆':(24.5,8.5,4.3,3.3),'肩外展':(5.8,1.8,6.4,3.1),'肘屈':(28.1,9.1,11.9,6.0),'前臂旋前':(12.9,3.9,17.4,13.7),'腕屈':(8.5,3.2,-5.6,6.4)}
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def palm(P,s):
    """返回 手指方向, 小指→食指方向, 手背法线。手心方向 = -手背法线"""
    f=unit(P['middle_01_'+s]-P['hand_'+s]); a=unit(P['index_01_'+s]-P['pinky_01_'+s]); return f,a,unit(np.cross(f,a) if s=='r' else np.cross(a,f))
def angles(P):
    up=unit(P['neck_01']-P['pelvis']); lat=unit(P['upperarm_l']-P['upperarm_r']); fw=unit(np.cross(lat,up)); lat=np.cross(up,fw); d=lambda a,b:(a*b).sum(-1); o={}
    for s,g in (('l',1),('r',-1)):
        u=unit(P['lowerarm_'+s]-P['upperarm_'+s]); f=unit(P['hand_'+s]-P['lowerarm_'+s]); h,a,n=palm(P,s); ff=unit(fw-d(fw,f)[...,None]*f); aa=unit(a-d(a,f)[...,None]*f); D=np.degrees
        o['肩前后摆'+s]=D(np.arctan2(d(u,fw),-d(u,up))); o['肩外展'+s]=D(np.arctan2(g*d(u,lat),-d(u,up))); o['肘屈'+s]=D(np.arccos(np.clip(d(u,f),-1,1))); o['腕屈'+s]=D(np.arcsin(np.clip(d(f,n),-1,1))); o['前臂旋前'+s]=D(np.arctan2(-g*d(aa,np.cross(ff,f)),d(aa,ff)))
    return o
def walk_report(P):
    o=angles(P); bad=[]
    for k,(r,rs,m,ms) in NORM.items():
        t=[]
        for s,n in (('l','左'),('r','右')):
            a=np.ptp(o[k+s]); far=abs(a-r)>2*rs; t.append(f'{n} {a:.0f}°'+('（偏离）' if far else '')); far and bad.append(f'{n}{k} 幅度 {a:.0f}°，正常约 {r:.0f}±{rs:.0f}°')
        print(f'  {k:<5} 幅度 '+'  '.join(t)+f'   正常 {r:.0f}±{rs:.0f}°')
    return bad
FLOOR={'calf':.06,'foot':.10,'hand':.06,'head':.03}     # 米/帧²（24 帧/秒）。脚跟着地本来就有约 0.07 的冲击；出过错的膝盖跳帧是 0.18–0.30
def pops(P,names=('calf_l','calf_r','foot_l','foot_r','hand_l','hand_r','head'),k=3.):
    """逐帧突变：某一帧的加速度超过该部位的正常上限，而且比前后几帧高出 k 倍"""
    bad=[]
    for n in names:
        x=P[n]-P['pelvis']; j=np.linalg.norm(x[2:]-2*x[1:-1]+x[:-2],axis=1); N=len(j)
        for i in range(N):
            w=np.r_[j[max(0,i-5):max(0,i-1)],j[i+2:i+6]]
            if len(w)>3 and j[i]>FLOOR[n.split('_')[0]] and j[i]==j[max(0,i-1):i+2].max() and j[i]>k*max(np.percentile(w,75),.008): bad.append(f'{n} 第 {i+2} 帧跳了 {j[i]*1000:.0f} mm')
    return bad
def palm_to(P,s,cam,fr):
    """挥手时手心朝镜头的程度：1=正对，-1=手背对着镜头"""
    n=-palm(P,s)[2]; v=unit(np.asarray(cam)-P['hand_'+s]); return (n*v).sum(-1)[fr]
