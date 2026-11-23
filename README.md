# Peach · 可交互的 2D 全身角色

Peach 13 从一张角色设定图出发：头能转，衣袖随屈肘弯曲，两眉和嘴形可以分别手调。网页中保留了四段经过选片的表演和一张定格。正式的嘴形和脸型在原生网格中；表演时序在网页中。

![五组入选表情：上方是试镜，下方是正式模型](docs/qa/selected-vs-model.jpg)

## 从源码打开 Peach

在项目根目录用 **64 位 CPython 3.13** 打开 `cli.py`，进入交互菜单。首次同意准备私有运行环境后，选择构建正式模型；成功后双击 `dist/preview.html`，同目录 `peach13.inp` 是原生文件。网页无需服务、账号或网络。想先看构建所做的操作、锁定的依赖和故障恢复，见[构建手册](docs/build.md)。

第一次打开模型，可以先按「认出你了」，等它进入倾听循环，再结束表演，验证它回到先前的手调姿态。原生编辑器实际导入不在本次验证范围。

## 读哪份文档？

| 目的 | 入口 |
|---|---|
| 使用模型、绑定追踪参数 | [控制与表演](docs/using-peach.md) |
| 理解纹理、网格、绑定和 WebGL 的关系 | [模型架构](docs/architecture.md) |
| 修改画稿或表演后做回归检查 | [制作与验收](docs/authoring-and-qa.md) |
| 回看选择如何进入正式模型 | [五轮试镜的最后一轮（下载后离线打开）](auditions/05/index.html)；前四轮在同级目录 |
| 查看 01–13 版、审查与试镜的提交 | [版本史与原件对照](docs/provenance/HISTORY.md) |
| 验历史签名、区分原件与整理提交 | [签名说明](docs/signatures.md) |
| 区分纸色残留与微弱噪声 | [第 11 版诊断 A/B](docs/studies/v11/index.html) |
| 用同样方法制作其他角色 | [分层角色绑定 skill](skills/animate-layered-2d-puppets/SKILL.md) · [材质残差诊断 skill](skills/diagnose-grain-in-composited-art/SKILL.md) |
| 发布前核对资产范围 | [素材及权利说明](docs/art-and-rights.md) |

## 将这个仓库带到 GitHub

解压时保留隐藏的 **.git**。在 Git 客户端用「打开已有仓库」选择解压出的 `peach-rig`，检查 `main` 的历史，再由仓库持有人选择目标与可见性。不要新建一份仓库再只复制可见文件：那样会丢失提交和签名。仓库没有预设远端，也不需要 Git LFS；本仓历史内的画稿都是真实字节。未指定开源许可证，不要把提交签名当成画稿的再分发授权。
