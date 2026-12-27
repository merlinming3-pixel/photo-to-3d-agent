# photo-to-3d-agent

把照片和资料变成 Blender 三维场景、人物和动画的 Claude Code 智能体。每一步先和主照片对比、独立打分，过关就自动往下走，人随时可以插话。

*A Claude Code agent team that rebuilds scenes and people from reference photos in Blender, with an independent critic, score gates and automatic retries. Docs are in Chinese.*

![示例：洛杉矶联合车站，由 examples/union_station 重建](docs/union_station.jpg)

## 现在能做到什么程度

| 内容 | 状态 | 说明 |
| --- | --- | --- |
| 建筑、街道、室内 | 成熟 | 有照片和尺寸资料时效果好，见上图 |
| 人物：头部和照片里看得到的上半身 | 成熟 | 需要清晰、没有美颜的原片，多张更好。头发、衣服、皮肤这几步目前是流程和要点，由智能体按照片现写脚本 |
| 人物：照片外的下半身、整套衣服 | **实验** | 没有参考时像通用假人 |
| 人物动作 | **实验** | 方向和节奏正确，仍偏僵硬 |

## 安装

需要 [Claude Code](https://code.claude.com/docs)、Python 3.13、git、ffmpeg。Mac 需要 Apple 芯片、macOS 13 以上。

```bash
cd photo-to-3d-agent
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/check_env.py          # 看还缺什么
python3 tests/test_all.py             # 应显示“全部 13 项通过”
python3 tests/test_blender.py         # 真的用 Blender 试一遍分工、合并、多角度图
```

每次都先 `source .venv/bin/activate`，再从同一个终端启动 `claude`，这样它用的才是装好 Blender 的 Python。

跑两个演示，确认能渲染：

```bash
python3 examples/demo_scene.py        # 虚构小拱廊
python3 scripts/fetch_assets.py mpfb2 && python3 scripts/fetch_assets.py cmu 35
python3 examples/demo_walk.py         # 虚构人物走路，自动对照健康人实测
```

## 使用

在这个文件夹里打开 Claude Code，直接说要做什么：

```
/start 按 ~/Desktop/station.jpg 做这座车站，要一段走进去的镜头
/start 把 ~/Desktop/me.jpg 里的我做成三维，先不用动起来
```

它会自己选参考、测量、建模、打分、返工。你可以：

- 不管它：过关自动继续，三次不过就取最好的一版并记下问题
- 随时提意见：直接说，它会记下来，退回对应步骤重做
- 只做到某一步：说“先做到白模”，它做完会停下给你看
- 暂停：说“先停一下”
- 看进度：`python3 scripts/p3d.py status`
- 看每一步用了多久：`python3 scripts/p3d.py time`

### 已有的私人代码

以前做过的人物项目代码（含真人数据）可以解压到 `private/reference_code/`，智能体会参考做法。这个文件夹不进仓库，不要公开。

### 关于权限提示

只预先放行了记分、对比这类安全的小脚本。渲染、下载素材、运行新写的建模脚本时，Claude Code 会先问你。看过没问题，可以选“以后不再问”，后面就能连着跑。

## 结构

| 位置 | 内容 |
| --- | --- |
| `CLAUDE.md` | 总规则 |
| `.claude/agents/` | 总导演、参考测量、场景、人物、动作、独立评审 |
| `.claude/skills/` | 每条线的做法、打分标准、素材来源、记经验 |
| `config/steps.json` | 步骤、过关线、最多重做几次 |
| `config/providers.json` | 可选的生图、图生三维服务，默认关闭 |
| `scripts/` | 关卡、分工合并、多角度图、对比、相机反推、太阳、渲染、检查、动作、布料 |
| `knowledge/经验.md` | 做得好的、不好的、踩过的坑 |
| `projects/` | 你的项目，不进仓库 |

想调严一点：改 `config/steps.json` 里的 `pass`。

## 硬件

8 GB 内存的 MacBook Air 可以跑建模和小图。场景工具会在 Mac 上自动启用显卡，这一点还没在真机上测过；出问题就设 `P3D_CPU=1`。几百帧要按小时算，先渲几帧估时间。头部拟合的模型文件共约 3.5 GB，内存建议 16 GB。

## 使用真人照片

只做本人同意的人。照片和模型只留在本机的 `projects/`。真人的动作只输出灰色白模。

## 许可

代码 MIT。素材各有许可，见 [ATTRIBUTIONS.md](ATTRIBUTIONS.md)。
