# 可执行编辑题与判分说明

## 题面 · 在静水中延迟伞叶

输入是 `Luminara.blend`。生成一个新文件 `Practice.blend`，只改下述三项。输出应保持原来的四条 NLA 轨、32 个片段和 16 个动作，保留原生绑定、关键曲线、其余片段、材质和机位。禁止烘焙替换。

1. 在 Fan 轨互换第 1 段和第 3 段使用的动作。第 1 段引用 `Fan • Chase`，第 3 段引用 `Fan • Flourish`。时间边界保持 1、37、73、109。
2. 把 `Mixer` 对象的自定义属性 `Fan` 调至 0.65，其他三项保留 1。第 91 帧八片伞叶控制骨局部 X 旋转应同为 50°，输出骨局部增量约 32.5°。不要缩放源关键帧。
3. 在 Trail 轨把前两段的共享边界从 37 移到 55。第 1 段仍为 Jet，在 1–55 播放源动作 0–36，缩放 1.5。第 2 段仍为 Tuck，在 55–73 播放 0–36，缩放 0.5。不要裁掉两端或改变循环次数。第 28 帧和第 64 帧分别采到两个源动作的局部第 18 帧。

**操作提示**　先另存。在 NLA 编辑器选中片段，从侧栏的动作片段面板更换对应的 Action 数据块，保持同名骨架槽位。变速时可以先缩短第二段至 18 帧并移动到 55，再把第一段拉长至 54 帧。保持源区间、替换混合、无外推、无混入混出。保存后重开验证。

## 判定与反例

| 检查 | 通过条件 |
| --- | --- |
| 结构 | 4 轨均启用，片段对应的动作、槽位、源区间、时间边界、缩放及重复次数与题意相符。时间数值差小于 0.0001 |
| 源资产 | `channels.json` 逐动作核对 F-Curve 通道、索引、关键点、插值、控制柄和柄型。坐标舍入到小数点后 6 位，使用 SHA-256 摘要 |
| 运动 | 从第 1 至 289 帧独立将场景时间映射到每段局部时间，核对每帧 45 个控制值与 38 个输出矩阵。控制值绝对误差小于 0.00005 |
| 输出 | 对比输出骨局部矩阵各元素，差值小于 0.00005。改题后的 Fan 在接近中立位时有小幅约束插值误差，单独使用 0.0005 的矩阵阈值。增益本身仍须在 0.00001 内 |
| 完整性 | 骨架、挂件数、可见性、驱动、灯光数量、材质连接和细分等自动检查通过。另用相机视图复核外观、接触与槽位，自动评分不覆盖所有美术修改 |

原件直接送评应失败。测试还分别注入了增益改为 0.67、静音一段、挪动源关键点、隐藏灯头、错换动作、错误时间缩放及禁用驱动的错误副本，逐项核查是否被拒绝。

## 运行步骤

以下所有命令都从解压目录执行，使用 Blender 5.0.0。将命令中的 `blender` 替换为本机可执行文件名或路径即可。只运行你信任的脚本。命令关闭自动执行嵌入脚本，显式运行指定测试文件。示范和配方命令只允许写入尚不存在的目标文件。

```text
blender -b --factory-startup --disable-autoexec Luminara.blend --python-exit-code 2 -P verify.py
blender -b --factory-startup --disable-autoexec Luminara.blend --python-exit-code 2 -P exercise.py -- demo Practice.blend
blender -b --factory-startup --disable-autoexec Practice.blend --python-exit-code 2 -P exercise.py -- grade
```

依次查找 `PASS REFERENCE`、`PASS EXAMPLE` 和 `PASS GRADE`，退出码应为 0。手动完成题目时跳过第二条。将第三条命令中的文件换成原始工程即可观察负例，预期非零退出并指出 `gain Fan`。评分命令只读待测文件，评测方应自行保留原始脚本和指纹清单。

## 进阶复用 · 四组动作任意配对

```text
blender -b --factory-startup --disable-autoexec Luminara.blend --python-exit-code 2 -P matrix.py -- matrix
blender -b --factory-startup --disable-autoexec Luminara.blend --python-exit-code 2 -P matrix.py -- compose 2031 Remix.blend
blender -b --factory-startup --disable-autoexec Remix.blend --python-exit-code 2 -P matrix.py -- check 2031
```

四位编码参见 [README.md](README.md)。第一条在内存中逐一替换首段四个动作，检测 256 种组合，每种取场景帧 1、5.5、10、14.5、19、23.5、28、32.5 和 37。以 45 维信号序列区分不同组合，同时验证局部输出。第二条只改首段的动作引用和首个时间标记。第三条针对新配方重新打开并核对首段全部 37 个整数采样点。配方判定仅覆盖首段，编辑主考题仍使用原版及 `exercise.py`。

## 可选的空间复查

```text
blender -b --factory-startup --disable-autoexec Luminara.blend --python-exit-code 2 -P spatial.py -- 4
```

该只读检查需要几分钟。每个整数帧核对部件、网格或曲线结构、材质、骨骼挂接和可见性。以 0.25 帧间隔采样到第 289 帧，核对刚性挂接矩阵、四边取景、台座间隙与跨骨零件接触。先用包围盒剔除分离对，再检查实际多边形相交。相同刚体内部的装配、轴座、镶嵌件与眼罩等刻意连接处按脚本 `connects` 处理。输出 `REPORT` 中的 `unintended` 应为空。此为指定采样间隔的几何检查，无法推断任意两个采样点之间的绝对连续安全性。
