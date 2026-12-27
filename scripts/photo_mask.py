#!/usr/bin/env python3
"""从照片抠主体轮廓，给 compare.py --mask-a 用。先沿主体粗略描一圈，程序在描线附近找真正的边。
  photo_mask.py 照片 --poly "x,y x,y x,y ..." --out 遮罩.png [--band 12] [--hole "x,y x,y ..."]
描线偏差要小于 band 像素。出图后一定要看叠加预览（*_看.png），边缘和背景颜色接近的地方容易错，改描线再跑。"""
import argparse,os,sys,cv2,numpy as np
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('photo'); p.add_argument('--poly',required=True,action='append'); p.add_argument('--hole',action='append',default=[]); p.add_argument('--out',required=True); p.add_argument('--band',type=int,default=12); a=p.parse_args()
A=cv2.imread(a.photo)
if A is None: sys.exit(f'✗ 读不到图片：{a.photo}')
P=lambda s:np.array([[float(v) for v in q.split(',')] for q in s.split()]).round().astype(np.int32)
z=np.zeros(A.shape[:2],np.uint8); cv2.fillPoly(z,[P(s) for s in a.poly],1)
for s in a.hole: cv2.fillPoly(z,[P(s)],0)
k=np.ones((3,3),np.uint8); zi=cv2.erode(z,k,iterations=a.band,borderValue=1); zo=cv2.dilate(z,k,iterations=a.band)
if not zi.any(): sys.exit('✗ 描的范围太小，把 --band 调小')
g=np.where(zi>0,cv2.GC_FGD,np.where(zo==0,cv2.GC_BGD,np.where(z>0,cv2.GC_PR_FGD,cv2.GC_PR_BGD))).astype(np.uint8)
cv2.grabCut(A,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); m=((g==1)|(g==3)).astype(np.uint8)
n,L,S,_=cv2.connectedComponentsWithStats(m)
for i in range(1,n):
    if S[i,4]<.002*m.sum(): m[L==i]=0      # 去掉杂点
cv2.imwrite(a.out,m*255); V=A.copy(); c,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); cv2.drawContours(V,c,-1,(0,255,255),max(1,A.shape[1]//900)); f=os.path.splitext(a.out)[0]+'_看.png'; cv2.imwrite(f,V); print('✓ 遮罩 →',a.out,'  预览 →',f)
