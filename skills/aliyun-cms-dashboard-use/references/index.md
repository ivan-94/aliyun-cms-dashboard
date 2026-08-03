# SLS Chart References Index

Source: Alibaba Cloud SLS statistical charts documentation, checked on 2026-06-24. API type observations were collected through console-created dashboard charts and SLS `GetDashboard` read-back on 2026-07-08. The CMS/Grafana-compatible `bargauge` shape was additionally confirmed through SLS `GetDashboard` read-back on 2026-08-03.

Use this index when choosing or implementing an SLS dashboard chart. The local pages are navigation and design notes, not an official JSON schema. For exact console options, open the linked official document.

## How To Use

1. Pick the chart by intent and expected query result shape.
2. Read the local chart page for fields, common options, and JSON/API notes.
3. If creating dashboard JSON, read `chart-shape-registry.json` for the observed API type, display keys, and query placeholder shape.
4. If a future chart API type is missing from the registry, create or import a small panel, then run `GetDashboard` and update the registry with the observed `type` and option keys.

## Chart List

| Chart | Local ref | Official doc | Use when | Query result shape |
| --- | --- | --- | --- | --- |
| 表格 | [table.md](table.md) | https://help.aliyun.com/zh/sls/table/ | 明细、TopN、字段检查、多列对比 | rows with arbitrary columns |
| 线图 | [line.md](line.md) | https://help.aliyun.com/zh/sls/line-chart/ | 趋势、时间序列、延迟/QPS/错误率 | time + one or more numeric series |
| 流图 | [flow.md](flow.md) | https://help.aliyun.com/zh/sls/flow-chart/ | 多分类随时间变化的堆叠/河流趋势 | time + category + numeric value |
| 柱状图 | [column.md](column.md) | https://help.aliyun.com/zh/sls/column-chart | 分类比较、TopN 条形/柱形 | category + numeric value |
| 统计图 | [stat.md](stat.md) | https://help.aliyun.com/zh/sls/single-value-chart/ | 单值 KPI、总量、当前值、趋势小图 | one or more numeric values |
| 计量图 | [bar-gauge.md](bar-gauge.md) | https://help.aliyun.com/zh/sls/bar-gauge/ | TopN 排行、百分比、进度条 | label + numeric value |
| 饼图 | [pie.md](pie.md) | https://help.aliyun.com/zh/sls/pie-chart/ | 占比、组成结构、少量分类 | category + numeric value |
| Markdown 图表 | [markdown.md](markdown.md) | https://help.aliyun.com/zh/sls/manage-a-markdown-chart | 说明文本、链接、图片、看板注释 | static markdown, optionally query-backed |
| 雷达图 | [radar.md](radar.md) | https://help.aliyun.com/zh/sls/radar-chart | 多指标同维度对比 | category + multiple numeric metrics |
| 拓扑图 | [topology.md](topology.md) | https://help.aliyun.com/zh/sls/topology-chart | 服务依赖、调用关系、架构拓扑 | child/parent node ids and types |
| 交叉表 | [cross-table.md](cross-table.md) | https://help.aliyun.com/zh/sls/cross-table | 行列透视、多维交叉分析 | aggregate column + category column + metric |
| 散点图 | [scatter.md](scatter.md) | https://help.aliyun.com/zh/sls/scatter-chart | 两变量关系、异常点、气泡散点 | x + y + optional category/size |
| 直方图 | [histogram.md](histogram.md) | https://help.aliyun.com/zh/sls/histogram | 连续数值分布、时间桶分布 | bucket/time + count or numeric metric |
| 高德地图 | [gaud-map.md](gaud-map.md) | https://help.aliyun.com/zh/sls/gaud-map | 地理位置点图/热力图 | longitude/latitude or `ip_to_geo` result + value |
| 桑基图 | [sankey.md](sankey.md) | https://help.aliyun.com/zh/sls/display-query-results-in-a-sankey-diagram | 流量流向、来源到目标关系 | source + target + value |
| 词云 | [word-cloud.md](word-cloud.md) | https://help.aliyun.com/zh/sls/display-query-results-on-a-word-cloud | 文本关键词频率 | word + numeric weight |
| 矩形树图 | [treemap.md](treemap.md) | https://help.aliyun.com/zh/sls/display-query-results-on-a-treemap-chart | 部分-整体关系、面积占比 | category + numeric value |
| 漏斗图 | [funnel.md](funnel.md) | https://help.aliyun.com/zh/sls/display-query-results-on-a-funnel-chart | 阶段转化、流失漏斗 | ordered stage + numeric value |

## Common Configuration Families

Most SLS chart docs share these configuration families:

- Basic options: title, title visibility, border, background, query time display, fixed time.
- Standard options: format, unit, decimals, display name, color scheme.
- Query analysis options: map result columns to chart-specific roles.
- Field config: override one query, series, or column.
- Interaction events: open Logstore, saved search, dashboard, Trace analysis/detail, or custom HTTP link.
- Variable replacement: add chart-level filters that replace variables in the query.

## API Type Policy

Do not invent `type` values from English chart names. Only mark a value as observed after reading it from SLS `GetDashboard` output and, for generated paths, after a successful `UpdateDashboard`/read-back loop. The machine-readable list of known values lives in `chart-shape-registry.json`.

Validator behavior:

- The machine-readable chart registry is `chart-shape-registry.json`; the validator reads chart types and display keys from it.
- Generated/write-path JSON uses `validate_sls_dashboard.py` default mode and rejects unobserved chart types.
- Existing cloud read-back JSON may use `validate_sls_dashboard.py --mode readback`; unknown chart types become warnings so the sample can be inspected.
- After confirming a new API `type`, update `chart-shape-registry.json`, this index, and the chart reference page together.
