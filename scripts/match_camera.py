#!/usr/bin/env python3
"""从照片反推相机：给出至少 6 个点的真实坐标（米，z 向上）和照片像素位置，算出焦距、位置、朝向。
  match_camera.py 点.json --size 4032x3024 --out camera.json
点.json：[{"name":"门左下角","xyz":[-1,0,0],"px":[1203,2210]}, ...]   点要分布在不同深度，不要都在一个平面上。
选棱角，不要选拱顶、圆顶的最高点：画面里看着最高的那点不是真正的顶点，会带偏几像素。
有不知道的尺寸：xyz 里可以写式子，并给出初值，和相机一起解。例："xyz":["-6-檐挑",0,5.2]，再加 --solve 檐挑=0.5,台基深=1
资料说法含糊时（例如高度从地面还是台基算），两种都解一遍，取误差小的。"""
import argparse,ast,json,sys,cv2,numpy as np
def solve(P,U,w,h):
    P,U=np.asarray(P,float),np.asarray(U,float); best=None
    def fit(f):
        K=np.array([[f,0,w/2],[0,f,h/2],[0,0,1.]]); ok,r,t=cv2.solvePnP(P,U,K,None,flags=cv2.SOLVEPNP_SQPNP)
        if not ok: return None
        r,t=cv2.solvePnPRefineLM(P,U,K,None,r,t); e=np.linalg.norm(cv2.projectPoints(P,r,t,K,None)[0][:,0]-U,axis=1); R=cv2.Rodrigues(r)[0]
        if ((P@R.T+t.T)[:,2]<=0).any(): return None
        return np.sqrt((e**2).mean()),f,R,t[:,0],e
    F=np.geomspace(.4,6,60)*max(w,h)
    for _ in range(4):
        L=[x for x in map(fit,F) if x]
        if not L: return None
        best=min(L+([best] if best else []),key=lambda x:x[0]); F=np.linspace(best[1]*.93,best[1]*1.07,40) if _==0 else np.linspace(best[1]*(1-.02/4**_),best[1]*(1+.02/4**_),40)
    return best
def val(e,U):
    """只认数字、未知量名字和 + - * / 括号"""
    if isinstance(e,(int,float)): return float(e)
    def go(n):
        if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)): return float(n.value)
        if isinstance(n,ast.Name):
            if n.id not in U: sys.exit(f'✗ 式子里的“{n.id}”没有写进 --solve')
            return U[n.id]
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd)): return -go(n.operand) if isinstance(n.op,ast.USub) else go(n.operand)
        if isinstance(n,ast.BinOp):
            a,b=go(n.left),go(n.right)
            if isinstance(n.op,ast.Add): return a+b
            if isinstance(n.op,ast.Sub): return a-b
            if isinstance(n.op,ast.Mult): return a*b
            if isinstance(n.op,ast.Div): return a/b
        sys.exit(f'✗ 看不懂的式子：{e}')
    return go(ast.parse(str(e),mode='eval').body)
def solve_unknown(J,U0,w,h):
    """先只用尺寸全知道的点解相机，再把未知尺寸和相机一起解"""
    from scipy.optimize import least_squares
    ks=list(U0); hard=[j for j in J if not any(isinstance(v,str) and any(k in v for k in ks) for v in j['xyz'])]
    if len(hard)<6: sys.exit(f'✗ 尺寸全知道的点只有 {len(hard)} 个，至少要 6 个')
    if 2*len(J)<7+len(ks)+4: sys.exit('✗ 点太少，解不了这么多未知尺寸')
    b=solve([[val(v,{}) for v in j['xyz']] for j in hard],[j['px'] for j in hard],w,h)
    if b is None: return None,None
    px=np.array([j['px'] for j in J],float); X=lambda u:np.array([[val(v,dict(zip(ks,u))) for v in j['xyz']] for j in J])
    def pr(q): K=np.array([[q[0],0,w/2],[0,q[0],h/2],[0,0,1.]]); return cv2.projectPoints(X(q[7:]),q[1:4],q[4:7],K,None)[0][:,0]
    s=least_squares(lambda q:(pr(q)-px).ravel(),np.r_[b[1],cv2.Rodrigues(b[2])[0][:,0],b[3],[U0[k] for k in ks]],x_scale='jac',loss='soft_l1'); q=s.x; e=np.linalg.norm(pr(q)-px,axis=1)
    sg=np.sqrt(np.clip(np.diag(np.linalg.pinv(s.jac.T@s.jac)),0,None)*max(1e-9,(e**2).sum()/max(1,2*len(J)-len(q))))[7:]
    return (np.sqrt((e**2).mean()),q[0],cv2.Rodrigues(q[1:4])[0],q[4:7],e),{k:(v,d) for k,v,d in zip(ks,q[7:],sg)}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('pts'); p.add_argument('--size',required=True); p.add_argument('--out',required=True); p.add_argument('--solve',help='未知尺寸=初值，逗号分开'); a=p.parse_args(); w,h=map(int,a.size.lower().split('x')); J=json.load(open(a.pts,encoding='utf-8'))
    if len(J)<6: sys.exit('✗ 至少要 6 个点')
    U0={k.strip():float(v) for k,v in (z.split('=') for z in a.solve.split(','))} if a.solve else {}; un=None
    if U0: b,un=solve_unknown(J,U0,w,h)
    else: b=solve([[val(v,{}) for v in j['xyz']] for j in J],[j['px'] for j in J],w,h)
    if b is None: sys.exit('✗ 解不出来，检查点的坐标和对应关系')
    e,f,R,t,err=b; loc=-R.T@t; M=R.T@np.diag([1,-1,-1.]); k=int(np.argmax(err)); json.dump(dict(size=[w,h],location=loc.tolist(),matrix=M.tolist(),lens_mm=36*f/max(w,h),sensor_mm=36,rms_px=float(e),solved={k:v[0] for k,v in (un or {}).items()}),open(a.out,'w'),indent=1)
    print(f'焦距（等效 36mm 画幅）{36*f/max(w,h):.1f} mm，位置 {loc.round(3).tolist()}，平均误差 {e:.1f} 像素；偏得最多的点：{J[k]["name"]}（{err[k]:.1f} 像素）'+('\n提醒：误差超过画幅的 0.3%，先查坐标再用' if e>.003*max(w,h) else ''))
    for k,(v,d) in (un or {}).items(): print(f'  {k} = {v:.3f} ± {d:.3f} 米'+('  （不可靠，多给几个相关的点）' if d>max(.05,.15*abs(v)) else ''))
