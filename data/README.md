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

各类本体共用详情布局，详细参数按类别采用五套独立标准。分型号详情存放在 `*-profiles.json`，其中 `humanoid-profiles.json` 收录原有人形，`company-additions-profiles.json` 收录新增企业产品，`arm-profiles.json` 收录单臂，`bimanual-profiles.json` 收录双臂，`legged-profiles.json` 收录四足和轮足。每条记录用条目 ID 关联目录，包含国家、官网入口、分类整机概览、共有参数和具体型号。共有参数适用于该记录下所有型号，型号字段优先显示。

| 详情标准 | 适用类别 | 核心机械指标 |
|---|---|---|
| 双足人形 | 半尺寸、全尺寸人形 | 自由度、关节扭矩、单臂负载、步速、续航 |
| 机械臂 | 单臂、双臂机械臂 | 末端负载、工作半径／工作空间、重复定位精度、双臂遥操作或底盘配置 |
| 轮式人形 | 轮式人形 | 上身操作、作业高度、末端执行器、底盘驱动与续航 |
| 四足 | 四足机器人 | 腿部自由度、地形通过能力、整机负载、步速与续航 |
| 轮足 | 轮足机器人 | 腿部与轮轴自由度、轮径／轮端扭矩、越障能力、负载与续航 |

每套标准还列出适用的计算、感知、控制接口与开发能力。每个已核实参数都带来源链接，空缺显示为「暂无可核实的公开资料」。不同型号的参数及接口以对应型号为准。机型配图在 `media.json` 标注官方产品图或实机画面及其来源。

## 首页配图

图片使用内置 ImageGen 生成，站点以 WebP 发布。概念图中的本体为虚构设计。

```text
Use case: stylized-concept.
Asset type: original landscape hero artwork for a bilingual embodied AI robot catalog website, approximately 5:4 or 4:3 framing.
Scene: an editorial studio photograph of three invented robotic embodiments in a dark robotics lab. A graphite and brushed-aluminum compact biped with a narrow rectangular sensor visor stands in the central-right middle distance. A wheel-legged field robot lower left and a single white and dark-metal bench manipulator farther right make the montage read as a varied hardware collection. Make the mechanisms plausible and distinct. The entire robots and important details fit with breathing room; allow safe overscan at every edge for responsive crops. Strong tonal depth against a near-black studio, cool metallic surfaces, restrained warm coral-red edge lighting, soft haze only in the far background, subtle hard-floor reflections. Sophisticated engineered realism, sharp hardware photography, sculptural silhouettes, crisp readable image at small screen width. Use no visual identity of any real product or manufacturer. No Unitree G1 references, logos, lettering, diagrams, data overlays, watermarks, frames or borders. Do not place any text in the image.
```

首屏概览也使用五套类别标准（`OVERVIEW_STANDARDS`）。半尺寸与全尺寸人形共用一套，单臂与双臂共用一套，其余三类各自独立；同类条目字段和顺序保持一致。优先采用明确的家族概览，再使用各型号共有值；型号不同或资料不齐时指向本体参数，避免把单个配置当成全系列。售价与供货折叠展示，保留来源。机械臂集成平台引用部件性能时明确标明部件口径。

2026-11-30 进行了全站缺项核实，覆盖59个条目与149个配置，新增325项带来源资料，修订24项既有资料。按型号展开后补齐441个详细参数单元格，概览缺项由62项降至41项。计数包括明确的不适用、开发权限和版本条件，并非全部为实测数值。[核实范围、来源与剩余缺项](../research/verification-2026-11-30.json) 可用于后续维护。缺项不等于产品不支持该功能。

越疆产品分组存放在 `dobot-*.json` 及对应的 `*-profiles.json` 中。系列内按型号切换参数；Atom D 与双足 Atom 分开收录，Rover X1 按轮腿结构归入轮足。RoboPilot 作为兼容机械臂的开发方案链接。公开演示数据、首发价格与额定规格分别注明口径，未核实的 SKU 权限与参数不作推断。

### 地形与防护的独立字段

四足及轮足参数标准额外提供 `step_height`（越障高度）、`max_slope`（爬坡角度）、`protection`（防护等级）；轮足另有 `ground_clearance`（离地间隙）。保留原 `terrain` 综合描述及其来源。厂商给出的 >45° 是能力下界，不写成精确最大值；单次正向跨越与连续爬楼梯的台阶高度分开说明。缺少公开资料的字段保持未知，不在型号间套用防护等级或通过能力。
