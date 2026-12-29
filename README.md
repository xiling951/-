# 东南大学 · 九龙湖校区

**Blender 外景模型与离线漫游　｜　精细版 2.1**

[下载全部成品](https://github.com/xiling951/-/releases/tag/v2.1.0)　·　[14 页图册](https://github.com/xiling951/-/releases/download/v2.1.0/Jiulonghu-Album.pdf)　·　[建模依据](工作流与来源.md)　·　[使用与重建](使用说明.md)　·　[检查记录](验收记录.md)

![月牙湾与李文正图书馆](preview/03.jpg)

从月牙湾看图书馆，穿过扇形大草坪和中央大道，再到九曲桥、至善亭和生活区。这个独立学习项目用 Blender 4.5 LTS 制作，选取了约 2.46 平方千米的校园范围。可在 Blender 里编辑场景，也可以下载单个网页离线浏览。

## 选择文件

| 用途 | 下载 | 文件内容 |
| --- | --- | --- |
| 修改模型 | [Jiulonghu.blend](https://github.com/xiling951/-/releases/download/v2.1.0/Jiulonghu.blend) | 3 个原生场景、54 个静态机位、46 张在用内嵌图像 |
| 直接体验 | [Jiulonghu-Walkthrough.html](https://github.com/xiling951/-/releases/download/v2.1.0/Jiulonghu-Walkthrough.html) | 双击后用 Chrome 或 Edge 打开，支持选点、步行、天气、飞览和水晶特效 |
| 对比改动 | [Jiulonghu-Compare.html](https://github.com/xiling951/-/releases/download/v2.1.0/Jiulonghu-Compare.html) | 在 27 个相同机位拖动分隔线，对照第一版和本版 |
| 导入其他软件 | [Jiulonghu.glb](https://github.com/xiling951/-/releases/download/v2.1.0/Jiulonghu.glb) | 静态外景，查看器需支持 EXT_mesh_gpu_instancing 才能显示完整配景 |
| 课堂展示 | [图册 PDF](https://github.com/xiling951/-/releases/download/v2.1.0/Jiulonghu-Album.pdf) | 14 页，含总图、建筑细节、新旧对照与操作提示 |
| 获取大图 | [54 张 PNG](https://github.com/xiling951/-/releases/download/v2.1.0/Jiulonghu-Renders.zip) | 每张 2688 × 1792，另附编号总览及机位表 |

网页请先下载到本机再打开。上面的两个 HTML 可独立使用。仓库提供源码、冻结的地图、授权构件、材质和预览，原生工程等成品单独放在 **Releases**。可用 [SHA-256 清单](build/RELEASE-SHA256.txt) 核对下载文件。

## 看看修改的地方

![李文正图书馆同机位新旧对照](preview/comparison.png)

| 46 · 中央大道 | 47 · 金智楼 |
| --- | --- |
| ![中央大道圆形拼花](preview/46.jpg) | ![金智楼转角塔](preview/47.jpg) |
| 51 · 梅园食堂 | 52 · 橘园食堂 |
| ![梅园食堂](preview/51.jpg) | ![橘园食堂](preview/52.jpg) |
| 31 · 南大门 | 33 · 至善亭 |
| ![双塔与校名石](preview/31.jpg) | ![八角藻井](preview/33.jpg) |
| 06 · 九曲桥 | 11 · 人文社科综合楼 |
| ![九曲桥](preview/06.jpg) | ![社科楼临水立面](preview/11.jpg) |

[查看 54 张渲染图总览](preview/contact.jpg)　·　[查看 201 条源轮廓目录](data/建筑目录.csv)

## 怎样体验

- 在 Blender 里打开第一个场景，用左右方向键切换机位，按 F12 渲染。第二场景保留 14 组动画镜头。第三场景中的 48 块水晶散开后重新合拢，建筑保持原样。
- 在网页里按 **M** 展开地点与检索，**V** 步行，**WASD** 行走，拖动转身。**T** 自动飞览，**E** 播放水晶特效，**R** 返回沙盘。右上角切换五种天气及光照。
- 本次交付停在当前版本。**未附单独导出的 MP4、完整球面全景页及其依赖的综合导览页**。相关源脚本保留在仓库中，已完成的飞览与水晶动画可在 Blender 或漫游页内查看。

| 雪景漫游 | 可复原的水晶特效 |
| --- | --- |
| ![雪景漫游截图](preview/winter.png) | ![水晶特效截图](preview/crystal.png) |

## 范围与来源

201 条记录包括楼栋分段和连廊。15 条采用开源构件改造，13 条单独塑形，110 条按照片归纳类型，63 条依据轮廓表现体量。树木使用 8,014 个实例。场景以公开地图和照片为依据，楼高、背立面、植物、局部铺装和地形有估算。没有实地测绘或室内模型。作品不代表校方。

- 建筑与景观构件改编自 © dongbaiwei 的[东南大学九龙湖校区数字重建 v1.0.0](https://github.com/dongbaiwei/SEU-Jiulonghu)，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。修改包括网格选择、坐标、外立面、材质、场景组装与配景。
- 地图和衍生数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。材质与配景采用 [Poly Haven](https://polyhaven.com/license) CC0 资源。
- 参考[东南大学规划总图](https://jbjsc.seu.edu.cn/2025/0630/c44712a534647/page.htm)、[竣工项目](https://jbjsc.seu.edu.cn/18724/list.htm)和[总务处餐饮资料](https://zwc.seu.edu.cn/cyfw_61983/list.htm)。完整出处、修改范围和分项授权见[来源与许可](来源与许可.md)。
