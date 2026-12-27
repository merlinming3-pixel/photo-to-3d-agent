#!/usr/bin/env python3
"""从照片拟合头骨、脸型、表情和相机（Google GNM，Apache-2.0）。
  fit_head.py 照片目录 输出目录 --glr 模型目录 --gmr 模型目录 --head gnm_head.npz [--focal 名字=像素 ...]
- 照片目录里放同一个人的裁好的头像（png），文件名就是照片名。第一张应是主参考（原片，不要美颜）。
- 一起拟合同一个人的多张照片：脸型共用一份，表情和角度各算各的。脸型因此不会被某一张的表情带歪。
- focal：知道手机焦距时给出，能避免“脸被拉宽或压扁”。
输出 fit.npz：id 脸型、ex 每张的表情、rot/tr 每张的姿势、f 焦距。模型怎么下载见 GNM 仓库 gnm/prediction/README.md（GLR 约 1.6 GB，GMR 约 1.9 GB；内存建议 16 GB，8 GB 时 GLR 可换 edge_xxs）。"""
import argparse,dataclasses,gc,glob,os,sys,time
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('photos'); p.add_argument('out')
for k in ('glr','gmr','head'): p.add_argument('--'+k,required=True)
p.add_argument('--gnm',default=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'assets','GNM')); p.add_argument('--focal',nargs='*',default=[]); a=p.parse_args(); sys.path.insert(0,a.gnm)
import cv2,numpy as np,jax.numpy as jnp
from gnm.prediction import gnm_loader
from gnm.prediction.fitter import collection as C,first_order_fitter as FF,forward,parameters as PM
from gnm.prediction.fitter.losses import face_losses
from gnm.prediction.fitter.processors import box as BX,gmr as GP,intrinsics as IN,landmark_weights as LW,landmarks as LP,pipeline as PL,pnp_initializer as PNP,image_io
from gnm.prediction.fitter.scenarios import collection_builder as CB,presets,scenario
from gnm.prediction.predictors import gmr,landmarks
from gnm.prediction.predictors.detectors import iterative_detector
from gnm.shape import gnm_jax,gnm_numpy
F=sorted(glob.glob(os.path.join(a.photos,'*.png'))); N=[os.path.basename(f)[:-4] for f in F]
if not F: sys.exit('✗ 目录里没有 png')
os.makedirs(a.out,exist_ok=True); t0=time.time(); say=lambda s:print(f'[{time.time()-t0:.0f}s] {s}',flush=True); ims=[cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB) for f in F]
g=gnm_numpy.GNM.from_custom_file(a.head); gnm_loader.register_fitter_vertex_groups(g); gj=gnm_jax.GNM.from_gnm(g); sc=scenario.Scenario.SINGLE_PERSON_IMAGES; b=CB.CollectionBuilder.from_scenario(sc,gnm_np=g,image_processor=image_io.ImageProcessor.from_images(ims)); lm=landmarks.LandmarkModel.from_custom_dir(a.glr)
ob,pa=PL.ProcessorPipeline(processors=(b.processors[0],BX.IndependentImageBoxProcessor(detector=iterative_detector.IterativeDetector(model=lm)),LP.DenseLandmarksProcessor(model=lm,refinement_steps=0),*b.processors[1:],LW.OutOfFrameWeightsProcessor(),IN.IntrinsicsFromImageSizeProcessor())).process(C.Collection(),PM.FittingParameters()); say('脸部关键点'); fo=pa.camera.focal_length; v=np.array(fo.value,np.float32).reshape(1,len(N),1,-1).copy() if np.size(fo.value)>=len(N) else np.tile(np.array(fo.value,np.float32).reshape(1,1,1,-1),(1,len(N),1,1)); v=v if v.shape[-1]==2 else np.repeat(v[...,:1],2,-1)
for s in a.focal:
    k,x=s.split('=')
    if k not in N: sys.exit(f'✗ focal 里的名字不对：{k}，可选 {N}')
    v[0,N.index(k)]=float(x)
if a.focal: pa=dataclasses.replace(pa,camera=dataclasses.replace(pa.camera,focal_length=fo.update(jnp.asarray(v))))
del lm; gc.collect(); gm=gmr.GMRModel.from_custom_dir(a.gmr,signature='inference_with_camera_to_image'); ob,pa=GP.GMRProcessor(model=gm,gnm_np=g).process(ob,pa); del gm; gc.collect(); say('初值'); ob,pa=PNP.GNMPnPInitializer(gnm_np=g).process(ob,pa)
ob,pa=FF.FirstOrderFitter(stages=presets.same_person_preset(),forward_fn=lambda parameters,collection:forward.landmark_fitting_forward(gnm_jnp=gj,parameters=parameters,collection=collection),losses=face_losses.build_face_loss(gnm_np=g),verbose=False).process(ob,pa); q=pa.gnm; np.savez(os.path.join(a.out,'fit.npz'),names=N,id=np.asarray(q.identity.value),ex=np.asarray(q.expression.value),rot=np.asarray(q.rotations.value),tr=np.asarray(q.translation.value),f=np.asarray(pa.camera.focal_length.value)); say('✓ '+os.path.join(a.out,'fit.npz'))
