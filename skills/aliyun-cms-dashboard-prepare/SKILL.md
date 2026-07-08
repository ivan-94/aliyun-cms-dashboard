---
name: aliyun-cms-dashboard-prepare
description: 探索阿里云 CMS 2.0/SLS Dashboard 可用素材；当用户要“看食材”、发现 workspace、Prometheus/SLS 数据源、source id、metric、label、series 或 probe 结果时使用。
---

```python
from skill_contract import *

skill(
    name="aliyun-cms-dashboard-prepare",
    purpose="根据用户的看板目标探索阿里云 CMS 2.0/SLS 可用数据源、指标、label、series 和查询探针，产出可供 dashboard 创建使用的 inventory。",
)

activate_when([
    "用户要求探索阿里云云监控或 SLS 看板可用数据源、指标、label 或 source id",
    "用户要求为后续 dashboard 创建准备 inventory、素材清单、探针结果或数据源映射",
    "用户说要看食材、找素材、查看能调用哪些阿里云 CMS/SLS/Prometheus 数据",
])

do_not_activate_when([
    "用户只要求检查本地 CLI、凭证或 workspace 是否可用；应使用 aliyun-cms-dashboard-setup",
    "用户要求生成、部署、更新或删除 dashboard；应使用 aliyun-cms-dashboard-create-and-deploy",
    "用户只问普通 PromQL 语法且不涉及阿里云数据源发现",
])

inputs(
    required=[
        input("dashboard_goal", type=NaturalLanguage, description="用户的看板或观测目标，例如某服务、资源、接口、SLO 或指标域。"),
        input("region", type=Text, description="目标 region。"),
    ],
    optional=[
        input("workspace", type=Text, description="CMS 2.0 workspace。", required=False),
        input("hints", type=Text, description="service、env、resource、namespace、metric、project、store 等提示。", required=False),
        input("time_range", type=Text, description="探测时间窗；默认从 15m、1h、6h、24h 逐步扩大。", required=False),
        input("setup_report", type=File | Text, description="setup skill 输出，可缺省。", required=False),
    ],
)

outputs(
    required=[
        output("inventory_json", type=Text, description="机器可读 inventory，包含 region、workspace、project、source、metrics、labels、probe。"),
        output("inventory_report", type=Text, description="人类可读素材报告和推荐使用方式。"),
        output("probe_results", type=Text, description="查询、时间窗、结果数量、样本、warning 和 keep/drop/needs-review 决策。"),
    ],
    optional=[
        output("source_mapping", type=Text, description="CMS Prometheus instance id、SLS project/logstore、dashboard datasource uid 等映射。"),
        output("metric_candidates", type=Text, description="候选 metric、label、series 和取舍原因。"),
    ],
)

resources(
    references=[
        reference("../aliyun-cms-dashboard-use/references/workflow-model.md", when="确认 prepare 阶段边界时", read_strategy="on_demand"),
        reference("../aliyun-cms-dashboard-use/references/cli-and-openapi-inventory.md", when="执行数据源和指标发现时", read_strategy="on_demand"),
    ],
    assets=[
        asset("../aliyun-cms-dashboard-use/examples/minimal-inventory.json", when="需要 inventory 输出形状示例时"),
    ],
)

environment(
    variables=[
        env("ALIBABA_CLOUD_ACCESS_KEY_ID", when="通过 aliyun CLI 查询 CMS/SLS 数据", required=False, secret=True),
        env("ALIBABA_CLOUD_ACCESS_KEY_SECRET", when="通过 aliyun CLI 查询 CMS/SLS 数据", required=False, secret=True),
        env("ALIBABA_CLOUD_SECURITY_TOKEN", when="通过临时凭证查询 CMS/SLS 数据", required=False, secret=True),
    ],
    commands=["aliyun", "python3", "rg"],
    dependencies=["jq optional"],
    network="required",
    filesystem="workspace",
)

decision_rules([
    when("公共资源目录 ../aliyun-cms-dashboard-use 缺失", then="提示先安装 aliyun-cms-dashboard-use，再运行本 Skill"),
    when("setup_report 缺失", then="先做轻量 CLI 只读检查，但不要展开完整 setup"),
    when("workspace 缺失", then="列 workspace 候选并按用户目标或唯一候选选择；无法判断时询问用户"),
    when("发现多个可能 source", then="保留候选、探测证据和推荐排序，不静默猜测"),
    when("候选指标在当前窗口无数据", then="按 15m、1h、6h、24h 扩大窗口后再决定 drop 或 needs-review"),
    when("PromQL 探测返回 warning 或 slsStatus", then="记录 warning/code/retryPolicy，不只记录成功或失败"),
    when("metric、label 或 source 与用户目标不匹配", then="标记 drop 并说明证据"),
])

workflow([
    step("read_references", "读取 aliyun-cms-dashboard-use 中的 workflow 和 CLI inventory；确认 prepare 只发现素材，不生成或部署 dashboard。"),
    step(
        "check_minimum_environment",
        f"""
        如果没有 setup_report，执行轻量只读检查。使用 {call_tool(
            "shell",
            how="运行 aliyun version、aliyun cms2 help、aliyun sls help，以及目标 region 的 workspace list",
            expect="CLI 可用和 workspace 候选",
            on_failure="停止 prepare 并建议先运行 setup skill",
        )}。
        """,
        reads=["setup_report", "region"],
        writes=["inventory_report"],
    ),
    step(
        "discover_sources",
        f"""
        发现 workspace、SLS project、Prometheus instance 和可用 source。使用 {call_tool(
            "shell",
            how="运行 aliyun cms2 workspace list、prometheus instance list，并在需要时运行 sls list project/store 或相关只读命令；命令参数先以当前 CLI help 为准",
            expect="source 候选列表、region、workspace、project、prometheusInstanceId",
            on_failure="记录失败 source 类型并继续处理其他可用 source",
        )}。
        """,
        reads=["dashboard_goal", "region", "workspace", "hints"],
        writes=["source_mapping", "inventory_json", "inventory_report"],
    ),
    step(
        "discover_metrics_and_labels",
        f"""
        根据用户目标搜索 metric、label value 和 series。使用 {call_tool(
            "shell",
            how="对候选 Prometheus source 运行 metric promql label-values __name__、labels、label-values <label>、series；用 hints 缩小 service/env/resource/namespace",
            expect="候选 metric、label、series 和样本标签",
            on_failure="记录失败查询并标记该 source 为 needs-review",
        )}。
        """,
        reads=["source_mapping", "dashboard_goal", "hints"],
        writes=["metric_candidates"],
    ),
    step(
        "probe_queries",
        f"""
        对候选查询做 query 或 query-range 探测。使用 {call_tool(
            "shell",
            how="按 15m、1h、6h、24h 或用户指定窗口运行 aliyun cms2 metric promql query/query-range，记录 status、resultType、result count、sample labels、sample values、warnings",
            expect="每个候选查询的 keep/drop/needs-review 决策证据",
            on_failure="记录错误码和失败原因，不把无结果直接当作可用素材",
        )}。
        """,
        reads=["metric_candidates", "time_range"],
        writes=["probe_results"],
    ),
    step("write_inventory", "输出 inventory_json、inventory_report、source_mapping、metric_candidates 和 probe_results；明确哪些素材推荐进入 create-and-deploy，哪些需要人工确认。", writes=["inventory_json", "inventory_report", "probe_results"]),
])

quality_bar(
    must=[
        "不创建、更新或删除 dashboard。",
        "inventory_json 至少包含 region、workspace、可用 source、metric/label 候选和 probe 结果。",
        "每个推荐素材都有查询证据，包含时间窗、结果数量或明确失败原因。",
        "多个 source 候选必须保留证据和选择理由，不静默丢弃。",
        "无数据的指标必须经过扩大时间窗或说明为什么没有扩大。",
        "不打印 secret、Cookie 或 token。",
        "如果 aliyun-cms-dashboard-use 未安装，必须报告公共资源缺失并停止。",
    ],
    should=[
        "输出同时适合人读和机器读取。",
        "优先使用 JSON CLI 输出并保留关键命令。",
        "把 drop 和 needs-review 的原因写清楚，方便后续修复。",
    ],
    must_not=[
        "不要把未探测过的指标作为正式推荐。",
        "不要把 CMS Prometheus instance id、SLS project/logstore 和 dashboard datasource uid 混为一个字段。",
        "不要依赖浏览器内部接口作为主发现路径。",
    ],
)

examples([
    example(
        user="帮我看看 cn-beijing 里能给订单服务做延迟看板的素材有哪些",
        expected_behavior="检查 CLI 可用性，发现 workspace/source，搜索 latency 相关 metric 和 service label，运行 PromQL probe，输出 inventory_json 和 probe_results，不创建 dashboard。",
        output="inventory_json",
    ),
])
```
