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

各类本体共用详情模板。分型号详情存放在 `*-profiles.json`，其中 `humanoid-profiles.json` 收录三类人形，`arm-profiles.json` 收录单臂，`bimanual-profiles.json` 收录双臂，`legged-profiles.json` 收录四足和轮足。每条记录用条目 ID 关联目录，包含国家、官网入口、六项整机概览、共有参数和具体型号。共有参数适用于该记录下所有型号，型号字段优先显示。

每个已核实参数都带来源链接，空缺显示为「暂无可核实的公开资料」。固定供电、无移动底盘及无机械臂等情况按本体适用范围标注。机械性能还可补充本体尺寸、重量、工作半径、重复定位精度与整机负载。机型配图在 `media.json` 标注官方产品图或实机画面及其来源。

## 首页配图

图片使用内置 ImageGen 生成，站点以 WebP 发布。概念图中的本体为虚构设计。

```text
Use case: stylized-concept.
Asset type: original landscape hero artwork for a bilingual embodied AI robot catalog website, approximately 5:4 or 4:3 framing.
Scene: an editorial studio photograph of three invented robotic embodiments in a dark robotics lab. A graphite and brushed-aluminum compact biped with a narrow rectangular sensor visor stands in the central-right middle distance. A wheel-legged field robot lower left and a single white and dark-metal bench manipulator farther right make the montage read as a varied hardware collection. Make the mechanisms plausible and distinct. The entire robots and important details fit with breathing room; allow safe overscan at every edge for responsive crops. Strong tonal depth against a near-black studio, cool metallic surfaces, restrained warm coral-red edge lighting, soft haze only in the far background, subtle hard-floor reflections. Sophisticated engineered realism, sharp hardware photography, sculptural silhouettes, crisp readable image at small screen width. Use no visual identity of any real product or manufacturer. No Unitree G1 references, logos, lettering, diagrams, data overlays, watermarks, frames or borders. Do not place any text in the image.
```
