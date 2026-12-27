#!/usr/bin/env python3
"""下载开源素材到 assets/（不进仓库）。
  fetch_assets.py mpfb2 | gnm | garmentcode
  fetch_assets.py cmu [受试者编号 ...]     例：cmu 35 141   只下需要的人
  fetch_assets.py polyhaven 材质名 ...     例：polyhaven red_brick_03   （2K 颜色、粗糙度、法线）
  fetch_assets.py pano 环境名 ...          例：pano pergola_walkway     （全景照片，用作窗外背景）
每样素材的许可见 ATTRIBUTIONS.md。"""
import json,os,subprocess,sys,urllib.request as q
A=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets'); os.makedirs(A,exist_ok=True)
G=dict(mpfb2=('https://github.com/makehumancommunity/mpfb2.git','mpfb2'),gnm=('https://github.com/google/GNM.git','GNM'),garmentcode=('https://github.com/maria-korosteleva/GarmentCode.git','GarmentCode'))
def run(*c,cwd=None):
    if subprocess.run(c,cwd=cwd).returncode: sys.exit('✗ 命令失败：'+' '.join(c))
def main(v):
    if not v or v[0] in ('-h','--help'): print(__doc__); return
    k,r=v[0],v[1:]
    if k in G:
        u,d=G[k]; d=os.path.join(A,d)
        if os.path.exists(d): print('已经有了：',d); return
        run('git','clone','--depth','1',u,d)
    elif k=='cmu':
        d=os.path.join(A,'cmu-mocap')
        if not os.path.exists(d): run('git','clone','--depth','1','--filter=blob:none','--no-checkout','https://github.com/una-dinosauria/cmu-mocap.git',d); run('git','checkout','HEAD','--','READMEFIRST.txt','cmu-mocap-index-text.txt',cwd=d)
        for n in r or ['35']: run('git','checkout','HEAD','--',f'data/{int(n):03d}',cwd=d); print('✓ 受试者',n)
    elif k=='polyhaven':
        H={'User-Agent':'photo-to-3d-agent'}; get=lambda u:q.urlopen(q.Request(u,headers=H),timeout=60).read(); d=os.path.join(A,'polyhaven'); os.makedirs(d,exist_ok=True)
        for n in r:
            f=json.loads(get('https://api.polyhaven.com/files/'+n)); i=json.loads(get('https://api.polyhaven.com/info/'+n))
            for a,b in (('Diffuse','diff'),('Rough','rough'),('nor_gl','nor')):
                if a in f:
                    p=os.path.join(d,f'{n}_{b}.jpg')
                    if not os.path.exists(p): open(p,'wb').write(get(f[a]['2k']['jpg']['url']))
            print('✓',n,'真实尺寸 mm：',i.get('dimensions'),'（铺贴时按这个尺寸）')
    elif k=='pano':
        H={'User-Agent':'photo-to-3d-agent'}; get=lambda u:q.urlopen(q.Request(u,headers=H),timeout=90).read(); d=os.path.join(A,'polyhaven'); os.makedirs(d,exist_ok=True)
        for n in r:
            p=os.path.join(d,f'pano_{n}.jpg')
            if not os.path.exists(p): open(p,'wb').write(get(json.loads(get('https://api.polyhaven.com/files/'+n))['tonemapped']['url']))
            print('✓ 全景',n)
    else: sys.exit('✗ 没有这个名字：'+k)
if __name__=='__main__': main(sys.argv[1:])
