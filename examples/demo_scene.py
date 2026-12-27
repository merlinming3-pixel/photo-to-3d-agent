"""演示：一座虚构的小拱廊，走完“白模 → 光线 → 成图”。用来确认环境能跑，也示范 kit 的写法。
  python examples/demo_scene.py 输出目录"""
import os,sys; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(R,'scripts','scene')); from kit import *
out=sys.argv[1] if len(sys.argv)>1 else os.path.join(R,'projects','_demo_scene'); os.makedirs(out,exist_ok=True); s=reset()
W,D_,H=12.,6.,5.2; plaster=clay('灰泥',(214,200,178)); tile=clay('屋瓦',(150,84,62)); stone=clay('石材',(150,146,138)); wood=clay('木门',(84,58,40)); dark=clay('室内',(60,54,48))
holes=[arch(x,1.25,3.6,.25) for x in (-3.8,0,3.8)]; wall('拱廊正面',[(-W/2,0),(W/2,0),(W/2,H),(-W/2,H)],holes,-D_/2,-D_/2+.55,plaster)
box('后墙',-W/2,W/2,D_/2-.4,D_/2,0,H,plaster); [box('侧墙',x,x+.4,-D_/2+.55,D_/2-.4,0,H,plaster) for x in (-W/2,W/2-.4)]; box('台基',-W/2-.5,W/2+.5,-D_/2-1.2,D_/2+.3,-.4,.25,stone,.03); box('台阶',-3,3,-D_/2-1.9,-D_/2-1.2,-.4,-.08,stone,.03); hip_roof('屋顶',-W/2,W/2,-D_/2,D_/2,H,1.7,tile); box('檐线',-W/2-.15,W/2+.15,-D_/2-.15,-D_/2+.1,H-.35,H,plaster,.03); box('门',-.9,.9,D_/2-.5,D_/2-.4,.25,2.9,wood,.02)
box('地面',-60,60,-60,60,-.6,-.4,clay('地面',(168,160,146)))
daylight(34.05,-118.24,'2026-11-05',15.6,-8,north=(-.35,.94)); camera((-7.5,-16.5,1.25),(.3,0,2.5),30); save(os.path.join(out,'拱廊.blend')); shoot(os.path.join(out,'拱廊.png'),50,48); print('✓',out)
