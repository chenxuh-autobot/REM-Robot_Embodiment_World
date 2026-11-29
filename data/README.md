# 数据源与字段

条目按本体类别存放在 JSON 文件中，图像来源在 media.json 中单列。每个机型的规格、版本和链接由 scripts/build.py 生成到 docs/robots/ 下。

| 字段 | 内容 |
|---|---|
| id | URL 使用的稳定标识，小写短横线 |
| category | compact、humanoid、arm、bimanual、quadruped、wheeled |
| release | 事件日期、类型和来源链接。无法确认时日期为空 |
| official | 厂商产品页、官方项目页或官方资料 |
| specs | 指标、数值、同一口径的来源链接 |
| variants | 厂商版本或有资料支持的配置差异 |
| resources | 资源类别、直接链接及适用范围 |
| notes | 权限条件、型号匹配、开发注意事项 |
| tags | 目录可检索的别称和术语 |

资料优先采用厂商规格、文档、代码仓库，以及论文和数据项目原始页面。发布、商售和项目公开时间按事件文字区分。没有足够依据的数据保留为未确认，仿真链接标注模型使用范围。
