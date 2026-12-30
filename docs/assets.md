# Fourteen 2.0 S · 车辆与图片

**peigongdh** · [v1.0.0](https://github.com/peigongdh/fourteen/releases/tag/v1.0.0) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## 把车放进自己的场景

`Vehicle.blend` 是可追加的车辆库。直接打开它可能只看到空场景。请在 Blender 5.2.2 LTS 中新建空场景，按以下步骤导入。

1. 解压整个素材包，选择 **文件 → 追加（Append）**，打开 `Vehicle.blend`。
2. 进入 `Collection`，选中 **14 / Touring • complete vehicle**，点击追加。
3. 设置起止帧为 **0 至 864**，帧率为 **24 fps**。在视图中选中车辆，用小键盘句点聚焦，播放时间线。无需启用脚本。
4. 车辆库不含相机、灯光或地面。可以切换到材质预览，或者给自己的场景布光。要整体移动车辆，可用外层空物体作为父级，保留原车的动画。

| 帧 | 观察点 |
| ---: | --- |
| 0 → 224 | 一挡直行。后轮转一圈，曲轴转十四圈。 |
| 270 | 离合器分离，变速箱经过空挡，车轮仍在转。 |
| 440 | 车辆左转，两个后轮转速不同。 |
| 797 | 车体与动力总成分开，便于观察装配位置。 |

动作已写入关键帧。齿数、传动比和运动规律由[项目源码](https://github.com/peigongdh/fourteen)计算，直接拖动一个零件不会自动带动其余零件。拆解动画仅为展示结构，不代表维修步骤。

## 素材与署名

下表中的四件作品均来自 **Fourteen 2.0 S v1.0.0**。车辆由程序生成，三张图用同版场景渲染，已移除渲染路径、时间等元数据。每件文件的 SHA-256 在包内 `SHA256SUMS` 中。

| 文件 | 内容 |
| --- | --- |
| `Vehicle.blend` | 5,642 个对象，含车身、座舱、动力链、车轮和动画 |
| `Front.png` | 整车 · 3840 × 2160 |
| `Wheel.png` | 前轮、轮辋与黄色标记 · 3840 × 2160 |
| `Parts.png` | 分层拆解 · 3840 × 2160 |

© 2026 peigongdh。以上四件素材按 [Creative Commons 署名 4.0 国际许可协议](https://creativecommons.org/licenses/by/4.0/)提供，完整条款随包附在 `CC-BY-4.0.txt`。可以商用及改编。分享时请合理保留作者、来源、许可及有关声明，注明改动。请勿暗示作者为你的使用背书。

改色后用于短片的署名示例

> 车辆模型 [Fourteen 2.0 S](https://github.com/peigongdh/fourteen/releases/tag/v1.0.0) · © 2026 peigongdh · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 已修改车漆并重新布光。

在解压目录运行 `shasum -a 256 -c SHA256SUMS` 或 `sha256sum -c SHA256SUMS` 可核对全部六份文件。
