# 数据源与字段

条目按本体类别存放在 JSON 文件中，图像来源在 media.json 中单列。每个机型都需要本地图片、替代文字、来源和署名。已核实的许可用 license 和 licenseUrl 记录，其他图片用 rights 说明出版和来源。每个机型的规格、版本和链接由 scripts/build.py 生成到 docs/robots/ 下。

| 字段 | 内容 |
|---|---|
| id | URL 使用的稳定标识，小写短横线 |
| short_name | 可选显示名，用于目录和详情标题。搜索同时匹配原始名称与显示名 |
| maker_zh | 厂商或研究机构的中文显示名。搜索同时匹配原始名称。海外机构采用中文译名，缺少通行译名时使用音译 |
| category | compact、humanoid、wheeled-humanoid、arm、bimanual、quadruped、wheeled |
| release | 事件日期、类型和来源链接。无法确认时日期为空 |
| official | 厂商产品页、官方项目页或官方资料 |
| specs | 指标、数值、同一口径的来源链接 |
| variants | 厂商版本或有资料支持的配置差异 |
| resources | 资源类别、直接链接及适用范围 |
| notes | 权限条件、型号匹配、开发注意事项 |
| tags | 目录可检索的别称和术语 |

资料优先采用厂商规格、文档、代码仓库，以及论文和数据项目原始页面。发布、商售和项目公开时间按事件文字区分。没有足够依据的数据保留为未确认，仿真链接标注模型使用范围。

新增企业产品记录存放在 `company-additions.json`，对应型号详情在 `company-additions-profiles.json`，与原有分类数据一同参与构建。

各类本体共用页面布局，参数由 `scripts/build.py` 中的分类标准决定。分型号详情存放在 `*-profiles.json`，其中 `humanoid-profiles.json` 收录三类人形，`arm-profiles.json` 收录单臂，`bimanual-profiles.json` 收录双臂，`legged-profiles.json` 收录四足和轮足。每条记录用条目 ID 关联目录，包含国家、官网入口、整机概览、共有参数和具体型号。共有参数适用于该记录下所有型号，型号字段优先显示。

每个已核实参数都带来源链接，空缺显示为「暂无可核实的公开资料」。固定供电、无移动底盘及无机械臂等情况按本体适用范围标注。机械性能还可补充本体尺寸、重量、工作半径、重复定位精度与整机负载。机型配图在 `media.json` 标注官方产品图或实机画面及其来源。

## 首页配图

图片使用内置 ImageGen 生成，站点以 WebP 发布。概念图中的本体为虚构设计。

```text
Use case: stylized-concept.
Asset type: original landscape hero artwork for a bilingual embodied AI robot catalog website, approximately 5:4 or 4:3 framing.
Scene: an editorial studio photograph of three invented robotic embodiments in a dark robotics lab. A graphite and brushed-aluminum compact biped with a narrow rectangular sensor visor stands in the central-right middle distance. A wheel-legged field robot lower left and a single white and dark-metal bench manipulator farther right make the montage read as a varied hardware collection. Make the mechanisms plausible and distinct. The entire robots and important details fit with breathing room; allow safe overscan at every edge for responsive crops. Strong tonal depth against a near-black studio, cool metallic surfaces, restrained warm coral-red edge lighting, soft haze only in the far background, subtle hard-floor reflections. Sophisticated engineered realism, sharp hardware photography, sculptural silhouettes, crisp readable image at small screen width. Use no visual identity of any real product or manufacturer. No Unitree G1 references, logos, lettering, diagrams, data overlays, watermarks, frames or borders. Do not place any text in the image.
```

## 分类参数标准

七个类别使用五套详细机械参数标准：

| 类别 | 主要参数 |
|---|---|
| 半尺寸、全尺寸人形 | 尺寸、重量、关节自由度、扭矩、单臂负载、行走速度、续航 |
| 单臂、双臂机械臂 | 尺寸、重量、机械臂自由度、单臂负载、工作半径、重复定位精度、运动速度、扭矩 |
| 轮式人形 | 尺寸、重量、关节自由度、单臂负载、工作半径、重复定位精度、整机负载、底盘移动速度、续航、转弯半径 |
| 四足 | 尺寸、重量、腿部关节自由度、扭矩、整机负载、行走速度、续航、越障高度、爬坡角度、防护等级 |
| 轮足 | 尺寸、重量、关节自由度（含轮驱口径）、扭矩、整机负载、轮足移动速度、续航、轮径、离地间隙、越障高度、爬坡角度、防护等级 |

计算、传感器、总线和开发资源继续使用共有分组。标准内未公开的参数始终显示「暂无可核实的公开资料」。有来源的额外配置参数单列在扩展配置中，例如 Spot Arm 的负载；不会丢弃已有来源或用推测填充新字段。固定机械臂不默认要求续航，四足与轮足不默认要求单臂负载。

概览也按类别选择字段：人形显示高度、自由度和重量；机械臂显示工作半径、机械臂自由度和单臂负载；轮式人形显示高度、单臂负载和底盘速度；四足与轮足显示重量、整机负载和移动速度。各类同时保留应用、售价和量产情况。概览仅使用 overview 或 common 的已核实数据，不从某个具体型号推断整个系列；型号差异在下方选择型号查看。

新增字段：`turning_radius`、`step_height`、`max_slope`、`protection`、`wheel_diameter`、`ground_clearance`。这些字段与现有参数一样必须提供 value 和 https 来源。此变更定义字段，不补造实机参数。

验证：`python3 -m unittest discover -s scripts -p 'test_*.py'`，再运行构建及 `--check`。
