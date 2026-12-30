# 潮汐冠 · Luminara

**一件可编辑的 Blender 5.0.0 动作库**　｜　四轨独立控制　·　16 个动作资产　·　8 段示范

[**下载完整题包**](Luminara.zip)　·　[原生工程](Luminara/Luminara.blend)　·　[12 秒演示](Luminara/Luminara.mp4)　·　[操作说明](Luminara/README.md)　·　[编辑题与评分](Luminara/TASKS.md)

![第 19 帧。珐琅水母向上漂浮，八片伞叶打开，垂须稍后回摆。](Luminara/Views/F019.png)

## 先试一次伞叶开合

在 Blender 5.0.0 打开解压后的 Luminara.blend，切到相机视图。选中 **Mixer**，在第 19 帧把自定义属性 **Fan** 从 1 换成 0。观察八片伞叶收起，其他三组局部动作保持原样。恢复 1 后按空格播放。选中 **Luminara** 骨架，在 NLA 编辑器按 Home 查看四轨和 32 个片段。

|定位|画面与操作|
|---|---|
|[第 1 帧](Luminara/Views/F001.png)|记录冠顶星环、双眼、伞缘饰钉和垂须末端的颜色与位置。第 289 帧回到此姿态。|
|[第 19 帧](Luminara/Views/F019.png)|伞叶齐开。适合单独测试 Fan 增益和垂须延迟。|
|[第 91 帧](Luminara/Views/F091.png)|原件为环波。完成编辑题后，同一帧八片伞叶应一起张开，输入为 50°，输出约 32.5°。|
|[第 163 帧](Luminara/Views/F163.png)|同样上浮，配合卷须和环波。按时间索引对照第一段。|

## 可编辑结构和使用范围

- 场景保留 76 根骨、38 项约束和 38 个驱动，16 种节点材质，269 个可编辑修改器。四条轨道分别控制漂移、伞叶、垂须、眼睛及仪表。源动作保留 180 条 F-Curve 和 3,420 个关键点。
- 无外链库、外部贴图、额外插件、几何节点或模拟缓存。打开与播放无需运行脚本。视频为 Cycles 预览，1280 × 960、24 fps、静音。
- [来源和许可](Luminara/ORIGIN.md)列明自制内容、使用的工具及客户用于内部分析、AI 模型训练、评测和改编造题的权限。

## 如何复验

进入解压后的 Luminara 目录，在可调用 Blender 的终端运行。前两项分别核查动作库和所有组合，第三项可用参数 4 增加帧间采样。完整答例生成、重新打开与评分命令见[编辑题](Luminara/TASKS.md)。

```text
blender -b --factory-startup --disable-autoexec -t 3 Luminara.blend --python-exit-code 2 -P verify.py
blender -b --factory-startup --disable-autoexec -t 3 Luminara.blend --python-exit-code 2 -P matrix.py -- matrix
blender -b --factory-startup --disable-autoexec -t 3 Luminara.blend --python-exit-code 2 -P spatial.py -- 1
```

[随包测试结果](Luminara/QA.json)含 256 种配方的信号测试和每四分之一帧的演示检查。实测复用 16 个动作，1,440 个对照值的最大误差为 0。交换片段、调整增益和重新计时后，正确答例重新打开通过，未编辑原件与七个故障副本均被拒绝。

交付复核另以每八分之一帧采样演示的 2,305 个姿态，逐帧比对 502 个角色挂件、材质和可见性，检查循环及跨骨零件。排除轴座、镶嵌和其他设计内的装配接触，未发现非预期相交。预览 288 帧均已解码并与源图逐帧对照，另重渲 15 个关键和衔接姿态。检查范围为这八段演示，新配方请另行查看片段衔接和碰撞。

从源码重新构建时，细分曲面的顶点编号和面存储顺序可能改变。本次按逐对象坐标和保留绕向的面比较，680 个网格或曲线对象、792,514 个求值顶点、805,025 个求值面及首帧世界矩阵均一致。传输校验请使用原包内的[清单](Luminara/SHA256SUMS.txt)。

原包 SHA-256 为 `7654e6d8152bcb7a9eb0fad6fb67bbf31e4d9dd12c472e4f2a839473c33030f6`。
