#!/usr/bin/env python3
"""把一串帧拼成联系表，并查逐帧突变。
  sheet.py 帧目录 --out 联系表.png [--every 4] [--cols 10] [--range 1:311] [--crop x0,y0,x1,y1] [--cuts 86,204]
突变 = 这一帧的变化量是附近十来帧中位数的 3 倍以上（切镜头用 --cuts 排除）。报出来的帧要打开看，快动作和眨眼也可能被报。"""
import argparse,glob,os,re,sys,cv2,numpy as np
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('dir'); p.add_argument('--out',required=True); p.add_argument('--every',type=int,default=4); p.add_argument('--cols',type=int,default=10); p.add_argument('--range'); p.add_argument('--crop'); p.add_argument('--cuts',default=''); a=p.parse_args()
F={int(re.findall(r'\d+',os.path.basename(f))[-1]):f for f in glob.glob(os.path.join(a.dir,'*.png'))+glob.glob(os.path.join(a.dir,'*.jpg')) if re.search(r'\d',os.path.basename(f))}
if a.range: lo,hi=map(int,a.range.split(':')); F={k:v for k,v in F.items() if lo<=k<=hi}
if not F: sys.exit('✗ 目录里没有带编号的帧')
K=sorted(F); miss=sorted(set(range(K[0],K[-1]+1))-set(K)); print(f'{len(K)} 帧（{K[0]}–{K[-1]}）'+(f'，缺 {len(miss)} 帧：{miss[:12]}' if miss else '，没有缺帧')); I=[]; d={}; pv=None
for k in K:
    x=cv2.imread(F[k])
    if x is None: print('✗ 坏帧',k); continue
    y=cv2.resize(x,(320,int(320*x.shape[0]/x.shape[1])),interpolation=cv2.INTER_AREA)
    if pv is not None and k-1 in F: d[k]=cv2.absdiff(y,pv).mean()
    pv=y
    if (k-K[0])%a.every==0:
        if a.crop: c=[int(v) for v in a.crop.split(',')]; x=x[c[1]:c[3],c[0]:c[2]]
        s=256/x.shape[1]; z=cv2.resize(x,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); cv2.putText(z,str(k),(5,18),0,.55,(0,0,220),2,cv2.LINE_AA); I.append(z)
while len(I)%a.cols: I.append(np.zeros_like(I[0]))
cv2.imwrite(a.out,np.vstack([np.hstack(I[i:i+a.cols]) for i in range(0,len(I),a.cols)])); cuts={int(c) for c in a.cuts.split(',') if c}
near=lambda k:[d[q] for q in range(k-6,k+7) if q in d and abs(q-k)>1 and q not in cuts and not any(min(k,q)<c<=max(k,q) for c in cuts)]; J=[(k,d[k]/max(np.median(near(k)),.05)) for k in d if k not in cuts and len(near(k))>3]; J=[(k,r) for k,r in J if r>3]
print('✗ 疑似突变帧：'+'，'.join(f'{k}（{r:.1f} 倍）' for k,r in J) if J else '✓ 没有突变帧'); print('✓ 联系表 →',a.out)
