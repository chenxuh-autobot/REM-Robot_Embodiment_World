# 数据维护与查阅指南

目录将本体系列和具体型号分开。每个系列有一个稳定的条目 ID，每种配置在该系列下有独立的型号 ID。分享链接可直接定位型号，例如 [G1+ EDU](https://chenxuh-autobot.github.io/REM-Robot_Embodiment_World/robots/unitree-g1/?model=plus-edu)。

## 维护一个条目

1. 在对应分类 JSON 中填写系列名称、机构、分类、事件、产品页、开发资源、备注和搜索别名。事件日期可以精确到年、月或日，必须写明事件性质和出处。演示日期与上市日期应分别表述。
2. 在对应的 `*-profiles.json` 中维护具体型号。每条事实保留数值、单位、测试条件和原始网址。系列内的通用事实放入 `common`，配置特有值放入 `variants[].fields`，后者优先。只有确认适用于所有型号的事实才能共用。
3. 升级版可用 `predecessor` 指向同系列基础型号，并用 `change` 说明有来源的变化。两版在同一参数行对齐，共用证据仍需保留。一项只在旧版披露时，不自动外推。整机重量、臂重、单臂和双臂负载分别核实。
4. `overview` 记录系列范围、用途和公开供货情况。单一配置的明确物理量可以沿用到参数表。多配置系列的范围只显示在系列概览。历史 `specs` 和 `variants` 文本保留为研究记录，网页的配置事实来自对应的 profile。
5. 在 `i18n/en.json` 中为中文原文提供英文译文。没有对应译文时构建会报错。界面默认英文，切换后在本机保存偏好。新增厂商或型号时核对构建脚本中的英文名。
6. 将图片放在 `docs/assets/media`，在 `media.json` 中填写图像来源、作者和权利说明。G1 卡片另用[厂商目录图](https://www.unitree.com/images/fb1eee1cce424ca0893a3d426a55e004_428x404.png)。首页使用 X30、X2 和 UR5e 的原产品素材。
7. 执行 `python3 scripts/build.py` 和 `python3 scripts/build.py --check`，同时提交数据和生成文件。

## 使用数据

页面逐项标注来源编号，文末列出完整来源。对比表按配置展开，缺少可比值时明确说明。差异筛选按记录文本比较，同义表述和单位换算也可能触发差异。软件链接按系列收录，权限以型号、交付合同及固件为准。目录 CSV 导出所有匹配系列的当前配置，包括尚未滚动加载的结果。详情页导出当前配置，对比页导出选中的全部配置。

## 核查记录

[2026-12-13 复核清单](../research/verification-2026-12-13.json) 覆盖全部条目。HTTP 响应只说明当次请求的返回状态。数值文本扫描用于发现潜在差异，不能证明数值准确。单位换算、图片表格、动态页面和长手册均可能导致漏检。待复核网址没有被当成无效产品或不支持某功能的证据。

- [智元 2026 年产品手册](https://cms-tos.agibot.com/manuals/20261029/20261112/AGIBOT-Product-Brochure-ZH-20261029-16f7592ab69b.pdf) 与 [G2 用户手册](https://www.agibot.com/DOCS/OS/g2-user-manual) 给出的整机自由度存在差异，条目保留双方说明。
- [宇树机型描述索引](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/README.md) 列出 G1+、H2 Plus 及 As2 资产的关节构型。[robot_lab](https://github.com/fan-ziqi/robot_lab) 提供 B2、B2-W 和 Go2-W 的社区训练任务。
- 新增 [Atlas 产品版](https://bostondynamics.com/products/atlas/) 与 [As2 四足版](https://www.unitree.com/As2/)。其他历史核查记录保留在 research 目录。
