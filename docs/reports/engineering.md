# Fourteen 的重建与验证

[返回首页](../../README.md) · [机械约定](../mechanics.md) · [许可范围](../../LICENSING.md)

## 从读数开始

在源码根目录运行下列命令。第一组检查传动比、点火次序、转向、离合、轮胎半径和故障反例，第二组检查文档读数、许可、封包和文件清单。仅需要 Python 3.14 标准库。请保留 Python 的断言检查，勿使用 `-O`。

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m unittest -v test_docs
```

换挡时，发动机和变速箱输入轴会短暂地以不同速度旋转。第 244 帧开始降转，第 270 帧处于空挡，第 294 帧转入二挡，第 307 帧两者同速。读数取整如下。

| 帧 | 挡位 | 曲轴 rpm | 输入轴 rpm |
| ---: | ---: | ---: | ---: |
| 244 | 1 | 2100 | 2100 |
| 270 | N | 1789 | 1844 |
| 294 | 2 | 1353 | 1260 |
| 307 | 2 | 1260 | 1260 |

## 选一个构建范围

使用 Blender 5.2.2 LTS，带内置 NumPy。命令行先找环境变量 `BLENDER`，再找 PATH 中的 `blender`，最后尝试 macOS 默认安装路径。以下命令相互独立。每次指定一个**尚不存在、位于源码树外**的输出目录。失败后请检查日志，并为下次运行换一个新目录。

| 想得到什么 | 运行命令 |
| --- | --- |
| 车辆库和三幅图 | `python3 -B tools/rebuild.py ../fourteen-output --assets` |
| 五份 Blender 工程和机械检查 | `python3 -B tools/rebuild.py ../fourteen-scenes` |
| 完整离线图册，含影像与源码 | `python3 -B tools/rebuild.py ../fourteen-book --all` |
| 与已有场景对比 | `python3 -B tools/rebuild.py ../fourteen-repeat --compare ../fourteen-scenes` |

**素材包。** `--assets` 用 `car` 模式建立整车、道路、车辆集合，检查车辆的外部依赖、文本、驱动器和场景组成。它把车辆追加到空场景后另存、重开，回读 865 帧，并与整车的抽样结果比较。然后用 Cycles、16 个采样渲染 Front、Wheel、Parts 三个机位。打包时从图片中剔除路径和时间等附加字段，保留颜色信息和像素数据。此过程需要 Python 3.14 的 `compression.zstd`。输出根目录只取 `fourteen-assets-v1.0.0.zip` 作为独立素材包，其他文件留作本地检查。更改素材后再分享时请更新说明、版本和署名。

**五份场景。** 默认重建先生成 `Drive.blend` 动力链和 `GearLab.blend` 台架，再生成 `Fourteen.blend` 整车、`Road.blend` 道路和 `Vehicle.blend` 车辆库。检查文件保存在 `checks/`。场景文件和渲染记录可能记住本机路径，分享前应单独检查。

| 检查文件 | 读法 |
| --- | --- |
| `complete.json`、`appended.json` | 整车及追加后的车辆各 865 帧。`failures` 和 `external` 应为空，`samples` 应相同。 |
| `power.json`、`ratios.json` | 动力链以及六个独立台架段。台架每 80 帧重置一次，共 480 帧。 |
| `instruments.json` | 查看方向盘、踏板、仪表与挡杆的运动偏差。 |
| `teeth.json`、`clearance.json` | 11 对齿轮共 546 次采样，以及机盖和轮拱等六组间隙抽查。只检查指定位置，不推断承载能力。 |

**完整图册。** `--all` 会执行默认重建，再生成 4K 图册、无声镜头、带读数的短片和本地网页。需要 macOS、Swift、AppKit、FFmpeg（含 libx264）和 ffprobe。会产生大量中间帧，请留足磁盘空间。编码工具默认在解码和摘要检查后删除对应的临时帧，单独调用 `src/encode.py` 时可用 `--keep` 保留。源码快照要求干净目录，新增文件时请同步核对 [文件清单](../../tools/manifest.py)。生成后从输出根的 `README.md` 开始。用 `shasum -a 256 -c SHA256SUMS` 核对整包。仅在 `source/` 里核对 `../SOURCE.sha256` 无法发现其他文件缺失。

如需检查网页，另装 Node.js、Playwright 和 Chrome，创建空的截图目录，再从源码根执行 `node tests/screen.cjs ../fourteen-book ../screenshots full`。本次 Linux 验证覆盖车辆和图片，未验证 macOS 完整出片或图册的浏览器交互。

**复拍对比。** `--compare` 要求参考目录含 `world/Fourteen.blend`、`world/Drive.blend` 及 `checks/complete.json`，还需要 FFmpeg。它在同机对两套文件做固定 CPU 采样，对比四个机位的解码 RGB 和整车读数，结果见 `checks/rebuild.json`。不同软件版本、设备或采样设置可能得到不同字节。
