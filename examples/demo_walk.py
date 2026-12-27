"""演示：虚构人物（MakeHuman 底模，灰色白模）套 CMU 真人走路，自动检查后渲几帧。
  python examples/demo_walk.py 输出目录 [--frames 6]
需要先下载：fetch_assets.py mpfb2；fetch_assets.py cmu 35"""
import os,sys,subprocess,numpy as np; R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[os.path.join(R_,'scripts','motion'),os.path.join(R_,'scripts','scene')]
import human,bvh; from retarget import Motion; from anatomy import walk_report,pops
out=sys.argv[1] if len(sys.argv)>1 and sys.argv[1][0]!='-' else os.path.join(R_,'projects','_demo_walk'); nf=int(sys.argv[sys.argv.index('--frames')+1]) if '--frames' in sys.argv else 6; os.makedirs(out,exist_ok=True)
F=os.path.join(R_,'assets','cmu-mocap','data','035','35_06.bvh'); c=bvh.cadence(bvh.load(F)); print(f'源动作步频 {c:.0f} 步/分'); assert 80<c<135,'帧率可能标错'
H=human.build('male','caucasian',height=1.76); m=Motion(H).from_bvh(F).torso(lean=3.).spread(l=3,r=9); [m.wrist(s) for s in 'lr']; [m.fingers(s) for s in 'lr']; m.finish().ground().lock()
print('和健康人步行实测对照：'); P=m.P(); bad=walk_report(P); j=pops(P); s=m.slide(); print(f'着地滑动 中位 {s[0]*1000:.1f} mm/帧，90% {s[1]*1000:.1f} mm/帧'); print('\n'.join(['! '+b+'（个人差异，看画面决定要不要调）' for b in bad]+['✗ '+x for x in j]) or '✓ 角度都在正常范围'); print('✓ 没有逐帧突变') if not j else None
import bpy; from kit import *; sc=reset(); parts=[('头和手','body',clay('皮肤',(196,190,182))),('连体衣','helper-tights',clay('衣服',(128,132,140)))]; keep=np.linspace(4,len(m.root)-5,nf).astype(int); C=lambda X:np.c_[X[:,0],-X[:,2],X[:,1]]; V=H['V'].copy(); q=H['F'][H['G']=='helper-tights']; tv=np.unique(q); n=np.zeros_like(V); f=np.cross(V[q[:,2]]-V[q[:,0]],V[q[:,3]]-V[q[:,1]]); [np.add.at(n,q[:,k],f) for k in range(4)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; V[tv]+=n[tv]*.003*np.sign((n[tv]*(V[tv]-V[tv].mean(0))*[1,0,1]).sum()); full=m.skin(V,H['W']); obs=[]
for nm,g,mt in parts:
    q=H['F'][H['G']==g]
    if g=='body': from scipy.spatial import cKDTree as KT; q=q[(KT(V[tv]).query(V[q].mean(1))[0]>.010)|(V[q].mean(1)[:,1]>H['T'][H['names'].index('neck_01')][1]-.03)]
    u=np.unique(q); mp=-np.ones(len(V),int); mp[u]=np.arange(len(u)); me=bpy.data.meshes.new(nm); me.from_pydata(C(full[0][u]).tolist(),[],[list(dict.fromkeys(x)) for x in mp[q].tolist()]); me.shade_smooth(); me.materials.append(mt); o=link(bpy.data.objects.new(nm,me)); o.modifiers.new('细分','SUBSURF').render_levels=1; obs.append((o,u))
for s_ in ('l','r'):
    q=H['F'][H['G']==f'helper-{s_}-eye']; u=np.unique(q); mp=-np.ones(len(V),int); mp[u]=np.arange(len(u)); me=bpy.data.meshes.new('眼'); me.from_pydata(C(full[0][u]).tolist(),[],[list(dict.fromkeys(x)) for x in mp[q].tolist()]); me.shade_smooth(); me.materials.append(clay('眼睛',(70,68,66),.3)); obs.append((link(bpy.data.objects.new('眼',me)),u))
box('地面',-80,80,-80,80,-.1,0,clay('地面',(188,187,183))); daylight(34,-118,'2026-06-01',10,-7,north=(.3,-.95),strength=3.2,sky=.7); cam=None; from sheet_util import tile
for k in keep:
    for o,u in obs: o.data.vertices.foreach_set('co',C(full[k][u]).astype(np.float32).ravel()); o.data.update()
    r=C(m.root[k:k+1])[0]; tg=(r[0],r[1],.86); lc=(r[0]+2.6,r[1]-3.9,1.15)
    if cam is None: cam=camera(lc,tg,50,size=(700,1000)); 
    cam.location=lc; cam.rotation_euler=(Vector(tg)-Vector(lc)).to_track_quat('-Z','Y').to_euler(); shoot(os.path.join(out,f'{k+1:04d}.png'),60,12)
tile([os.path.join(out,f'{k+1:04d}.png') for k in keep],os.path.join(out,'走路.png')); print('✓',os.path.join(out,'走路.png')); sys.exit(1 if j else 0)
