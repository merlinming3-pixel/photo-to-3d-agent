"""手持行走镜头。时间 t（秒）→ 位置、视线、曝光。规则：
- 前进速度：大道段约 4.7 m/s（用户认可），到门口和室内放慢
- 步频 1.9 Hz：每步身体上下起伏一次，左右摆动为其一半频率；手机防抖只留一部分
- 视线由关键帧给出（看路、看树冠/天空、看钟楼、看天花），再叠加多频率的手抖
"""
import numpy as np,math
T=32.; FPS=24; N=int(T*FPS); HZ=240; ts=np.arange(int(T*HZ)+HZ)/HZ
def sm(a,s): k=np.exp(-.5*(np.arange(-4*s*HZ,4*s*HZ+1)/(s*HZ))**2); k/=k.sum(); n=len(k)//2; return np.convolve(np.pad(a,n,'edge'),k,'valid')[:len(a)]
def key(K,s): K=np.array(K,float); return sm(np.interp(ts,K[:,0],K[:,1]),s)
V=key([(0,1.6),(1.2,4.4),(13.5,4.9),(16.5,3.9),(18.5,2.9),(21,2.3),(26,2.7),(30,2.3),(32,1.2)],.35)
Y=-84+np.cumsum(V)/HZ
Xk=np.interp(Y,[-84,-60,-35,-14,-5,3,10,22,45],[-1.0,-2.0,-2.6,-1.6,-.72,-.70,-.3,.35,.1]); X=sm(Xk,.6)
rs=np.random.default_rng(11)
def wob(fs,amps,seed):
    r=np.random.default_rng(seed); o=np.zeros(len(ts))
    for f,a in zip(fs,amps):
        for q in(.83,1.,1.21): o+=a/1.7*np.sin(2*np.pi*(f*q*ts+r.random())+.8*np.sin(2*np.pi*.11*ts*q+r.random()*6))
    return o
ph=2*np.pi*np.cumsum(1.9*(1+.04*np.sin(ts*.7)))/HZ; act=np.clip(V/2.,0,1)
Zb=act*(.020*np.cos(ph)+.006*np.cos(2*ph+.6)); Xb=act*.022*np.sin(ph/2)+wob((.23,.5),(.02,.01),1)
base=np.interp(Y,[-84,-11.9,-11.1,-4.9,-4.1,80],[0,0,-.16,-.16,0,0]); Z=1.60+sm(base,.12)+Zb+wob((.17,),(.02,),2)
# 视线关键帧：俯仰（+上）、偏航（+右）
P=key([(0,-17),(1.0,-15),(2.6,5),(4.6,7),(6.0,25),(7.4,27),(8.8,8),(10.6,5),(12.0,19),(13.8,21),(15.2,3),(16.4,-13),(17.4,-9),(18.4,3),(20.4,2),(21.4,6),(22.8,25),(24.0,22),(25.2,-13),(26.2,-15),(27.6,7),(29.2,14),(30.6,5),(32,4)],.34)
A=key([(0,3),(2.6,2),(4.6,-3),(6.0,-13),(7.4,-7),(8.8,4),(10.6,6),(12.0,18),(13.8,23),(15.2,6),(16.4,1),(18.4,0),(20.4,-1),(21.6,-6),(22.8,-4),(24.0,3),(25.2,1),(26.6,0),(28.0,13),(29.4,10),(30.8,-3),(32,-1)],.38)
P=P+act*(.45*np.cos(ph+.9))+wob((.19,.55,1.3),(1.0,.5,.22),3)+wob((4.3,7.1),(.07,.04),4); A=A+act*(.55*np.sin(ph/2+.5))+wob((.16,.45,1.1),(1.3,.6,.25),5)+wob((4.9,8.),(.07,.04),6); R=act*.45*np.sin(ph/2+1.4)+wob((.21,.6),(.8,.35),7)
# 自动曝光：进门后滞后提亮
E=key([(0,-.05),(5.0,-.05),(6.4,-.2),(9,-.05),(100,-.05)],.3); LIFT=1.72
E=E+LIFT*np.clip(sm(np.interp(Y,[-7.,-2.2,1.5,6.5],[0,.52,.8,1.]),.30),0,1)
def at(t): i=min(len(ts)-1,int(round(t*HZ))); return dict(x=X[i]+Xb[i],y=Y[i],z=Z[i],p=P[i],a=A[i],r=R[i],e=E[i])
def place(c,t,s=None):
    from mathutils import Matrix; q=at(t); r=math.radians
    c.matrix_world=Matrix.Translation((q['x'],q['y'],q['z']))@Matrix.Rotation(-r(q['a']),4,'Z')@Matrix.Rotation(math.pi/2+r(q['p']),4,'X')@Matrix.Rotation(r(q['r']),4,'Z'); c.data.lens=24; c.data.shift_y=0; c.data.shift_x=0; c.data.clip_start=.05
    if s: s.view_settings.exposure=q['e']
if __name__=='__main__':
    for t in(0,5,10,15,17,18.5,19,20,21,22,25,28,31.9): print(t,{k:round(float(v),2) for k,v in at(t).items()})
    d=lambda a:np.abs(np.diff(a)*HZ); print('最大转速 度/秒 俯仰%.0f 偏航%.0f 横滚%.0f'%(d(P).max(),d(A).max(),d(R).max()),'进门时刻',ts[np.argmax(Y>1)])
