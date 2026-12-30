# Fourteen · 十四圈

**车轮转一圈，发动机的曲轴转几圈？**

![墨绿色的 Fourteen 2.0 S 四门轿车，前轮与后轮胎肩各有一枚黄色标记](docs/images/Front.jpg)

在《车轮转一圈｜汽车工作原理简介》里，左后轮上的小黄点用 0.4 秒转了一圈。这段时间里，车头的曲轴已经转了 **14 圈**。

这辆 2.0 S 是一辆八十年代风格的原创轿车，发动机纵置，四挡手动，后轮驱动。你可以用 Python 算出这 14 圈，也可以把车放进 Blender，拆开车身，看每一根轴怎样转动。

[下载车辆与三张 4K 图](https://github.com/peigongdh/fourteen/releases/tag/v1.0.0) · [导入车辆](docs/assets.md) · [机械结构](docs/mechanics.md) · [重建与验证](docs/reports/engineering.md) · [使用许可](LICENSING.md)

## 用一分钟数一圈

下载并解压项目源码，在含有 `README.md` 的目录里运行。只用 Python 标准库，示例已在 Python 3.14 上验证。

```sh
python3 -B -c "from src.drive import solve, TAU; q = solve()[224]; print(*(round(q[k]/TAU, 3) for k in ('crank', 'main', 'rl', 'rr')))"
```

| 曲轴 | 变速箱输出轴 | 左后轮 | 右后轮 |
| ---: | ---: | ---: | ---: |
| 14.0 | 4.0 | 1.0 | 1.0 |

**第一步，14 圈变成 4 圈。** 一挡时，两对齿轮的减速比相乘，得到 `(42 ÷ 24) × (44 ÷ 22) = 3.5`。曲轴转 14 圈，变速箱输出轴转 4 圈。

**第二步，4 圈变成 1 圈。** 后桥的 12 齿小齿轮带动 48 齿大齿轮。直行时，两个后轮各转一圈。

这个答案取决于这辆车的齿数与挡位。换成二挡，再让车轮转一圈呢？在离合器完全接合、直行且没有打滑的条件下，运行下面这条命令比较四个前进挡。

```sh
python3 -B -c "from src.drive import G, P; print([round(G.ratio(i)*P.final, 3) for i in range(1, 5)])"
```

你会得到 `[14.0, 8.4, 5.833, 4.0]`。计算过程见 [drive.py](src/drive.py)。

## 在 Blender 里拆开看

![车身抬起，发动机、底盘、车轮和后桥留在下方](docs/images/Parts.jpg)

从 [Releases](https://github.com/peigongdh/fourteen/releases) 下载 `fourteen-assets-v1.0.0.zip` 并解压。在 Blender 的空场景里，选 **文件 → 追加 → Vehicle.blend → Collection → 14 / Touring • complete vehicle**。车辆库里没有摄影机和灯光。直接打开库文件可能只会看到空场景。

把帧范围设为 **0–864**，帧率设为 **24 fps**。动作已存进关键帧，无需运行脚本。下面的帧号属于模型演示时间线。

| 拖到哪一帧 | 看什么 |
| ---: | --- |
| 0 → 224 | 盯住轮胎上的黄点，转满一圈时停下。 |
| 270 | 此刻是空挡。离合器分离了，车轮为什么还能带着输出轴转？ |
| 440 | 左转时内侧后轮约 136.8 rpm，外侧约 163.2 rpm。两者的平均数仍是 150 rpm。 |
| 797 | 车身抬起，从发动机沿着传动轴找到后桥。 |

![前轮近景，轮辋中心有数字 14，胎肩上有黄色标记](docs/images/Wheel.jpg)

*前轮近景。黄色标记用来辨认轮胎的旋转角度。*

## 自己生成车辆和图片

先跑运动测试。可用 [机械约定](docs/mechanics.md) 对照参数、坐标和零件编号。

```sh
python3 -B -m unittest discover -s tests -v
```

重建需要 Python 3.14（含 `compression.zstd`）及 Blender 5.2.2 LTS（含 NumPy）。让 `blender` 在 PATH 中可用，也可以把环境变量 `BLENDER` 设置为可执行文件的完整路径。选择源码目录以外、尚不存在的输出目录。

```sh
python3 -B tools/rebuild.py ../fourteen-output --assets
```

脚本生成整车和道路场景，核对车辆在空场景中的运动，再渲染三张 3840 × 2160 静帧。最后在输出目录中生成 `fourteen-assets-v1.0.0.zip`。只想用车可以直接下载素材包，跳过渲染。

[重建与验证](docs/reports/engineering.md) 还介绍了动力总成、换挡台架和可选的离线图册。源码中的 `gallery/` 是模板，完整图册另需生成数据和影像。

这是按给定工况制作的运动学演示。它不计算燃烧、负载、轮胎打滑或真实加速时间，拆解过程只用来展示部件关系。

## 制作与许可

创意、策划与审定 · **peigongdh**

三维建模与制作 · 使用 OpenAI GPT-6.3 Astra 辅助完成

- 代码与项目文档采用 [GPL-3.0-or-later](LICENSE)。
- 独立车辆、三张渲染图及这里的缩略图采用 [CC BY 4.0](LICENSES/CC-BY-4.0.txt)。可商用和改编，请保留署名与来源，注明改动。
- [许可范围与署名示例](LICENSING.md) 列明了各文件的使用条件。正片、旁白、配乐、字幕与封面不在本次授权范围内。
