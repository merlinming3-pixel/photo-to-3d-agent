#!/usr/bin/env python3
"""读 BVH 动捕，并反查真实速度。
  bvh.py 走路.bvh [更多.bvh]
为什么要查：CMU 库的文件都写成每秒 120 帧，但有的受试者（如 141 号）实际是 60 帧，直接用会快一倍。
办法：人正常走路约每分钟 85–130 步。超出就说明帧率标错了。查挥手等动作时，用同一受试者的走路文件来验。"""
import sys,numpy as np
from scipy.spatial.transform import Rotation as R
def load(path):
    L=open(path).read().split('\n'); st=[];J={};order=[];ch=[];i=0
    while 'MOTION' not in L[i]:
        w=L[i].split()
        if w and w[0] in ('ROOT','JOINT'): J[w[1]]=dict(p=st[-1] if st else None); order.append(w[1]); st.append(w[1])
        elif w and w[0]=='End': J['E_'+st[-1]]=dict(p=st[-1]); st.append('E_'+st[-1])
        elif w and w[0]=='OFFSET': J[st[-1]]['o']=np.array([float(x) for x in w[1:4]])
        elif w and w[0]=='CHANNELS': ch+=[(st[-1],c) for c in w[2:]]
        elif w and w[0]=='}': st.pop()
        i+=1
    ft=float(L[i+2].split(':')[1]); D=np.array([[float(x) for x in l.split()] for l in L[i+3:] if l.strip()]); G={};P={}
    for n in order:
        k=[j for j,(a,c) in enumerate(ch) if a==n and 'rot' in c.lower()]; r=R.from_euler(''.join(ch[j][1][0].upper() for j in k),D[:,k],degrees=True); p=J[n]['p']
        if p is None: G[n]=r; P[n]=D[:,[j for j,(a,c) in enumerate(ch) if a==n and 'pos' in c.lower()]]+J[n]['o']
        else: G[n]=G[p]*r; P[n]=P[p]+G[p].apply(J[n]['o'])
    child={n:next((J[m]['o'] for m in J if J[m]['p']==n),np.zeros(3)) for n in order}
    return dict(G=G,P=P,rest=child,fps=1/ft,order=order)
def cadence(m):
    """步/分钟（按文件里写的帧率算）；不是走路则返回 None"""
    P,f=m['P'],m['fps']; h=P['Hips'][5:]; d=(h[-1]-h[0])*[1,0,1]; L=np.linalg.norm(d); leg=np.linalg.norm(m['rest']['LeftUpLeg'])+np.linalg.norm(m['rest']['LeftLeg'])
    if L<leg*1.2 or len(h)<60: return None
    w=(P['LeftFoot']-P['RightFoot'])[5:]@(d/L); w=w-w.mean(); F=np.abs(np.fft.rfft(w*np.hanning(len(w)),8192)); q=np.fft.rfftfreq(8192,1/f); k=(q>.3)&(q<5); return float(q[k][F[k].argmax()]*120)
if __name__=='__main__':
    if len(sys.argv)<2 or sys.argv[1] in ('-h','--help'): print(__doc__); sys.exit()
    for p in sys.argv[1:]:
        m=load(p); c=cadence(m); n=len(m['P']['Hips']); s=f"{p.split('/')[-1]}：{n} 帧，文件写的是每秒 {m['fps']:.0f} 帧"
        if c is None: print(s+'；不是直线走路，验不了，请拿同一受试者的走路文件来验')
        elif 80<=c<=135: print(s+f'；步频 {c:.0f} 步/分，正常')
        else: g=min((2,.5,4,.25),key=lambda k:abs(np.log(c/k/105))); print(s+f'；步频 {c:.0f} 步/分，不可能 → 真实帧率应是每秒 {m["fps"]/g:.0f} 帧')
