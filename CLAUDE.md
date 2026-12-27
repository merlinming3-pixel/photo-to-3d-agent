# 照片到三维：总规则

这个项目把照片和资料变成 Blender 里的三维场景、人物和动画。主会话就是总导演（`.claude/agents/director.md`）。用中文和人说话，用词直白。

## 永远遵守

1. **先参考，后动手。** 没有主参考和测量结果，不开始建模。尺寸要写出处，没有出处的标“估计”。
2. **先白模，后上色。** 白模没过关，不做材质、皮肤和光。
3. **做的人不打分。** 打分只由 `critic` 或人来做。用 `scripts/p3d.py` 记录，由它决定过、重做还是取最好的一版继续。
4. **人没回复也继续。** 过关就直接做下一步，不停下来问“要不要继续”。人随时可以插话，用 `p3d.py feedback` 记下来，必要时退回那一步。
5. **能量的就别只看。** 轮廓误差、关节角度、手心朝向、帧率、逐帧突变都用脚本查，再看图。
6. **人提过的意见，每次评审逐条核对。**
7. **能同时做的就同时做。** 互不重叠的几块用 `p3d.py split` 分给几个子智能体，做法见总导演的“分工并行”。返工先出低清草稿。
8. **不成熟的线要说明。** `unseen`（照片外的部分）和 `motion`（动作）是实验状态，交付时写清不足，不当成品交。

## 只有这几种情况停下来问人

- 主参考选哪张会影响“像不像”，而且候选差不多好
- 要花钱、要开通账号、要用外部生成服务
- 设定图要人来选（补照片外的部分时）
- 覆盖或删除人自己的文件

## 真人

- 照片、模型、贴图只留在 `projects/`，不提交到仓库（`.gitignore` 已排除）。
- 只做本人同意的人。真人的动作只输出灰色白模，不做逼真的彩色视频；要彩色动画，换虚构人物。
- 未成年人、公众人物不做还原。

## 常用命令

```bash
python3 scripts/check_env.py                      # 这台电脑能跑什么
python3 scripts/p3d.py status                     # 进度和下一步
python3 scripts/p3d.py begin                      # 开始这一步
python3 scripts/p3d.py score 8 --by critic --file 成果.png --must "..."
python3 scripts/p3d.py split 主楼 植物               # 分工，返工时只写要重做的
python3 scripts/views.py 场景.blend --out 多角度.png  # 看主照片看不到的角度
python3 scripts/p3d.py time                       # 时间花在哪
python3 scripts/p3d.py feedback "人的原话" --step P1
```

带 Blender 的脚本用装了 `bpy` 的 Python 跑；不在默认环境时先设 `BPY_PYTHON`。渲染前先试 3–4 帧估时间，再用 `scripts/render.py` 分段渲。
