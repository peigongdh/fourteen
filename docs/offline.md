# Fourteen · 离线图册

本说明配合 `tools/rebuild.py --all` 的完整输出使用。打开 `gallery/index.html` 可以在图册、剖面、机械与路试、工程与验证之间切换。用桌面版 Chrome 查看。网页在本地加载数据，无需登录。没有 WebGL 2 或浏览器不支持 gzip 解压时，可单独打开 `Fourteen.mp4` 和图片。

## 三个观察点

- 在 `gallery/index.html#live/train/224` 暂停。一挡直行时，曲轴转过 14 圈，变速箱输出轴转过 4 圈，左右后轮各转过 1 圈。
- 在 `gallery/index.html#live/box/270` 用方向键逐帧查看。第 244 帧开始降转，第 270 帧处于空挡，第 294 帧进入二挡，第 307 帧发动机和输入轴同速。
- 切到 `gallery/index.html#live/diff/440`。左弯中内轮较慢，外轮较快。把两边的转速相加除以二，看看差速器壳的转速。

可动剖面可拖动旋转、滚轮缩放、Shift 加拖动平移。它重放模型的逐帧变换，简化了倒角、反射和透明材质。

## 目录

| 位置 | 内容 |
| --- | --- |
| `world/` | 整车、道路、动力总成、变速箱台架和独立车辆库。使用 `Vehicle.blend` 时，请在空场景中追加 `Collection` 下的 `14 / Touring • complete vehicle`。 |
| `stills/`、`clay/` | 19 张彩色静帧和 11 张同机位灰模图。`proof/`、`shade/` 为缩略版。 |
| `motion/` | 八段无声独立镜头。动作和镜头有慢放，读数按机械时间计算。 |
| `checks/` | 运动、间隙、取景、影像与剪点检查结果。 |
| `source/` | 见 `source/README.md`、`source/LICENSING.md` 和 `source/LICENSE`。独立素材包的范围另见 `source/docs/assets.md`。 |

在本目录运行 `shasum -a 256 -c SHA256SUMS` 核对完整性。检查适用于本地生成的图册。若需对外分享，请单独检查本机路径、元数据和许可范围。
