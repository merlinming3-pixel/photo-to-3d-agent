#!/usr/bin/env python3
"""照片和渲染图对比（同一机位、同一画幅）。
  compare.py 照片 渲染 --out 对比.png [--crop x0,y0,x1,y1] [--mask-a 照片遮罩 --mask-b 渲染遮罩]
左右并排 + 半透明叠加 + 差异图。给了遮罩（白=主体）就量轮廓误差：中位、90%、最大，单位像素，并标出偏得最多的位置。"""
import argparse,sys,cv2,numpy as np
from scipy.ndimage import distance_transform_edt as edt
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('a'); p.add_argument('b'); p.add_argument('--out',required=True); p.add_argument('--crop'); p.add_argument('--mask-a'); p.add_argument('--mask-b'); q=p.parse_args()
def rd(f,fl=cv2.IMREAD_COLOR):
    x=cv2.imread(f,fl)
    if x is None: sys.exit(f'✗ 读不到图片：{f}')
    return x
A,B=rd(q.a),rd(q.b); h,w=A.shape[:2]
if B.shape[:2]!=(h,w):
    if abs(B.shape[1]/B.shape[0]-w/h)>.01: sys.exit(f'✗ 画幅比例不同：照片 {w}x{h}，渲染 {B.shape[1]}x{B.shape[0]}。先把相机对好再比')
    B=cv2.resize(B,(w,h),interpolation=cv2.INTER_AREA)
c=[int(v) for v in q.crop.split(',')] if q.crop else [0,0,w,h]; cut=lambda x:x[c[1]:c[3],c[0]:c[2]]
O=cv2.addWeighted(A,.5,B,.5,0); D=cv2.convertScaleAbs(cv2.absdiff(cv2.GaussianBlur(A,(0,0),2),cv2.GaussianBlur(B,(0,0),2)),alpha=2)
if q.mask_a and q.mask_b:
    m=[cv2.resize(rd(f,0),(w,h),interpolation=cv2.INTER_NEAREST)>127 for f in (q.mask_a,q.mask_b)]
    def edge(k):
        z=k.astype(np.uint8); e=(z-cv2.erode(z,np.ones((3,3),np.uint8)))>0; e[[0,-1]]=0; e[:,[0,-1]]=0; return e      # 画面边上的截断不算轮廓
    ea,eb=map(edge,m); I=np.zeros((h,w),bool); I[c[1]:c[3],c[0]:c[2]]=1; ea&=I; eb&=I
    if not ea.any() or not eb.any(): sys.exit('✗ 遮罩里没有轮廓')
    d=np.r_[edt(~eb)[ea],edt(~ea)[eb]]; k=np.argwhere(ea)[edt(~eb)[ea].argmax()]
    print(f'轮廓误差（像素，画幅 {w}x{h}）：中位 {np.median(d):.1f}，90% {np.percentile(d,90):.1f}，最大 {d.max():.1f}；偏得最多在 x={k[1]}, y={k[0]}')
    if d.max()>8*max(1,np.percentile(d,90)): print('提醒：最大值远高于 90% 值，先看那个位置是不是遮罩上的杂点')
    for e,col in ((ea,(0,255,255)),(eb,(80,80,255))): O[cv2.dilate(e.astype(np.uint8),np.ones((3,3)))>0]=col
    print('叠加图里：黄=照片轮廓，红=渲染轮廓')
R=np.hstack([cut(A),cut(B),cut(O),cut(D)]); s=min(1,3600/R.shape[1]); R=cv2.resize(R,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else R; cv2.imwrite(q.out,R); print('✓ 照片 | 渲染 | 叠加 | 差异 →',q.out)
