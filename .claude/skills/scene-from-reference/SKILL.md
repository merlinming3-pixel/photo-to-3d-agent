---
name: scene-from-reference
description: 按照片和实测资料搭建筑、街道、室内和自然环境。做 S1 到 S5 任一步时使用。
---

# 场景（成熟）

标准案例是 `examples/union_station/`，成图见 `docs/union_station.jpg`。工具箱是 `scripts/scene/kit.py`，写法见 `examples/demo_scene.py`。

## S1 白模

1. 用 `match_camera.py` 从主照片反推相机。至少 6 个点，分布在不同深度。选棱角，不选拱顶最高点。误差超过画幅 0.3% 先查坐标。没资料的尺寸用 `--solve` 一起解。
2. 按实测尺寸搭大体块：墙、洞口、屋顶、柱子、地面高差。先对比例，再对细节。
3. 同机位渲染，和照片叠着比。洞口位置、屋脊线、地平线要对上。
4. 量轮廓误差：照片用 `scripts/photo_mask.py` 描一圈抠出来，渲染用 `kit.mask(路径, ground=[地面])`，两张一起给 `compare.py`。

过关：主要轮廓对得上，没有比例不对的体块。

5. 出多角度图：`scripts/views.py 场景.blend --out 多角度.png --clay`。室内加 `--inside`；周围东西多时用 `--focus` 指定主体。

块多时先做底稿再分工，写法：

```python
from kit import *
part('植物','work/base.blend')      # 打开底稿，之后建的都进“植物”
box(...)
draft('work/parts/植物/草稿.png'); save('work/parts/植物/植物.blend')
```

合并：`python3 scripts/scene/merge.py work/base.blend 主楼=... 植物=... --out work/合并.blend`

## S2 材质

- 用扫描材质（`fetch_assets.py polyhaven 名字`），**按打印出来的真实尺寸铺**。砖、瓦、铺地的大小不对，一眼就假。
- 颜色以照片阴影外的中间亮度为准，不取高光和阴影。
- 大面积墙面叠一层很淡的雨痕、色差，避免一整片同色。

## S3 光线

- 有时间地点就用 `kit.daylight` 算太阳，正北方向按图纸或地图。算完核对影子方向和长度。
- 先调到亮面和暗面的比例跟照片接近，再调整体明暗。

## S4 细节

按离镜头远近分配：近处做倒角、缝隙、五金；中景做窗格、线脚；远景只要轮廓。植物、灯、长椅、行人按真实间距摆，不要等距复制。行人用 `scripts/motion` 的动捕姿势，不手摆。

## S5 镜头和成片

- 手持镜头：步频约 1.9 次/秒，每步上下起伏一次，左右摆是它的一半；视线有看路、看上方的变化。参考 `examples/union_station/mv.py`。
- 先低清看整段运动，再定清晰度。用 `render.py --preview` 隔帧先出，评审过了再补另一半。

## 常见错误

- 凭印象做尺寸。没有出处的尺寸要标“估计”，优先去查。
- 光调好看了，但和当天太阳方向对不上。
- 只看主照片那个角度。侧面、背面的缝和穿模只有多角度图能看出来。
