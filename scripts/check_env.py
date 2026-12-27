#!/usr/bin/env python3
"""检查这台电脑能跑哪些步骤。缺什么、怎么装，一次说清。"""
import importlib.util as u,json,os,platform,shutil,subprocess,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ok=lambda b,t,f='':print(('✓ ' if b else '✗ ')+t+('' if b else '  → '+f)); py=os.path.expanduser(os.environ.get('BPY_PYTHON',sys.executable))
print(f'系统 {platform.system()} {platform.machine()}，Python {platform.python_version()}，空闲磁盘 {shutil.disk_usage(R).free/1e9:.0f} GB')
base=True
for m,n in (('numpy','numpy'),('scipy','scipy'),('cv2','opencv-python')): b=u.find_spec(m) is not None; base&=b; ok(b,n,f'pip install {n}')
try: r=subprocess.run([py,'-c','import bpy;print(bpy.app.version_string)'],capture_output=True,text=True); b=r.returncode==0
except OSError: b=False; print(f'  BPY_PYTHON 指向的文件打不开：{py}')
base&=b; ok(b,'Blender Python 模块 '+(r.stdout.strip().split('\n')[-1] if b else ''),'pip install bpy（需要 Python 3.13，见 README）；装在别的环境时设 BPY_PYTHON=那个 python 的路径')
ok(shutil.which('ffmpeg') is not None,'ffmpeg（合成视频）','Mac：brew install ffmpeg'); ok(shutil.which('git') is not None,'git（下载素材）','Mac：xcode-select --install')
A=os.path.join(R,'assets'); e=lambda *q:os.path.exists(os.path.join(A,*q)); print('\n素材（按需下载：python3 scripts/fetch_assets.py 名字）')
ok(e('mpfb2','src'),'mpfb2：身体和骨架，人物和动作线要用','fetch_assets.py mpfb2'); ok(e('cmu-mocap','data'),'cmu-mocap：真人动捕，动作线要用','fetch_assets.py cmu'); ok(e('GNM','gnm'),'GNM：人头模型，人物线要用','fetch_assets.py gnm'); ok(e('GarmentCode','pygarment'),'GarmentCode：衣服纸样，人物线要用','fetch_assets.py garmentcode')
P=json.load(open(os.path.join(R,'config','providers.json'),encoding='utf-8')); print('\n外部生成服务（可选，默认关闭）')
for k,v in P.items():
    if not isinstance(v,dict): continue
    if not v['enabled']: print(f'– {k}：未启用'); continue
    ok(not v['env'] or bool(os.environ.get(v['env'])),k+'：已启用',f"环境变量 {v['env']} 没有设置")
print('\n'+('基础环境齐了，可以开始。' if base else '先补齐上面打 ✗ 的基础项。')); sys.exit(0 if base else 1)
