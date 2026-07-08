---
name: aliyun-cms-dashboard-create-and-deploy
description: 创建、校验、部署并审查阿里云 CMS 2.0/SLS Dashboard；当用户要生成 SLS Dashboard JSON、dry-run、CreateDashboard/UpdateDashboard、读回检查或修复部署循环时使用。
---

```python
from skill_contract import *

skill(
    name="aliyun-cms-dashboard-create-and-deploy",
    purpose="基于 inventory 和用户目标生成受支持的 SLS Dashboard JSON，执行本地校验，并在明确授权后部署、读回、检查和修复阿里云 CMS/SLS Dashboard。",
)

activate_when([
    "用户要求创建、更新、部署或审查阿里云 CMS/SLS Dashboard",
    "用户要求生成或校验 SLS Dashboard JSON",
    "用户要求根据 inventory 和看板目标执行 dry-run、CreateDashboard、UpdateDashboard 或读回检查",
    "用户要求执行 dashboard 创建、部署、检查、修复、再部署的反馈循环",
])

do_not_activate_when([
    "用户只要求检查 aliyun CLI、凭证或 workspace 环境；应使用 aliyun-cms-dashboard-setup",
    "用户只要求探索数据源、指标、label 或 probe；应使用 aliyun-cms-dashboard-prepare",
    "用户要求第三方 dashboard 转换器或非阿里云 dashboard 系统",
])

resources(
    scripts=[
        script(
            "../aliyun-cms-dashboard-use/scripts/validate_sls_dashboard.py",
            when="对生成或读回的 SLS Dashboard JSON 做本地 lint",
            interface="python3 skills/aliyun-cms-dashboard-use/scripts/validate_sls_dashboard.py [--mode generated|readback] <dashboard.json>",
            run_help_first=True,
            black_box=True,
            requires=["python3"],
            outputs=["local_validation_report"],
        ),
    ],
    references=[
        reference("../aliyun-cms-dashboard-use/references/workflow-model.md", when="确认 create-and-deploy 阶段边界时", read_strategy="on_demand"),
        reference("../aliyun-cms-dashboard-use/references/cli-and-openapi-inventory.md", when="部署或读回 dashboard 前", read_strategy="on_demand"),
        reference("../aliyun-cms-dashboard-use/references/sls-dashboard-json-model.md", when="生成或审查 SLS Dashboard JSON 前", read_strategy="on_demand"),
        reference("../aliyun-cms-dashboard-use/references/chart-shape-registry.json", when="选择或生成 SLS chart type、display key 和 query placeholder 外形时", read_strategy="on_demand"),
        reference("../aliyun-cms-dashboard-use/references/index.md", when="需要选择或实现具体 SLS 统计图表类型时", read_strategy="on_demand"),
        reference("../aliyun-cms-dashboard-use/references/validation-and-feedback-loop.md", when="执行本地校验、部署、读回和修复循环时", read_strategy="on_demand"),
    ],
    assets=[
        asset("../aliyun-cms-dashboard-use/references/chart-shape-registry.json", when="需要机器可读图表外形 registry 时"),
        asset("../aliyun-cms-dashboard-use/examples/minimal-sls-dashboard.json", when="需要 dashboard JSON 形状示例时"),
    ],
)

environment(
    variables=[
        env("ALIBABA_CLOUD_ACCESS_KEY_ID", when="通过 aliyun CLI 部署或读回 dashboard", required=False, secret=True),
        env("ALIBABA_CLOUD_ACCESS_KEY_SECRET", when="通过 aliyun CLI 部署或读回 dashboard", required=False, secret=True),
        env("ALIBABA_CLOUD_SECURITY_TOKEN", when="通过临时凭证部署或读回 dashboard", required=False, secret=True),
    ],
    commands=["aliyun", "python3", "rg"],
    dependencies=["jq optional", "uvx optional"],
    network="required",
    filesystem="workspace",
)

modes(
    [
        mode(
            "dry_run",
            trigger="用户要生成、转换或校验 dashboard JSON，但未明确授权真实云端写入",
            inputs=[
                input("dashboard_goal", type=NaturalLanguage, description="看板目标。"),
                input("inventory", type=File | Text, description="prepare 输出或用户提供的 source mapping。"),
                input("dashboard_source", type=File | Text | NaturalLanguage, description="SLS Dashboard JSON 或高层需求。", required=False),
                input("target_project", type=Text, description="目标 SLS project。", required=False),
                input("dashboard_name", type=Text, description="目标 dashboardName。", required=False),
            ],
            outputs=[
                output("dashboard_json", type=Text, description="生成或修复后的 SLS Dashboard JSON。"),
                output("local_validation_report", type=Text, description="JSON 解析和本地 lint 结果；validator 不是官方 schema。"),
                output("deploy_result", type=Text, description="dry-run 结果和将要执行的命令，不包含真实写入。"),
            ],
            workflow=[
                step("read_model", "读取 aliyun-cms-dashboard-use 中的 workflow、SLS JSON model 和 validation loop。"),
                step("generate_dashboard", "基于 inventory、dashboard_goal 和 chart-shape-registry 生成 SLS Dashboard JSON；高层需求可选择 registry 中已验证的 SLS chart type。", reads=["dashboard_goal", "inventory", "dashboard_source"], writes=["dashboard_json"]),
                step(
                    "validate_dashboard",
                    f"""
                    执行本地 JSON 解析和 lint。使用 {call_script(
                        "../aliyun-cms-dashboard-use/scripts/validate_sls_dashboard.py",
                        how="from the host project root, run python3 skills/aliyun-cms-dashboard-use/scripts/validate_sls_dashboard.py <dashboard.json>; also run python3 -m json.tool first",
                        expect="no ERROR output; WARN output is reviewed against the intended cloud shape",
                        on_failure="修复 dashboard_json；无法修复时输出 local_validation_report 并停止",
                    )}。
                    """,
                    reads=["dashboard_json"],
                    writes=["local_validation_report"],
                ),
                step("report_dry_run", "输出 dashboard_json、local_validation_report、target_project/dashboardName 和真实写入前需要用户确认的命令。", writes=["deploy_result"]),
            ],
            description="只生成和校验，不写云端。",
        ),
        mode(
            "deploy",
            trigger="用户明确授权创建或更新阿里云 SLS/CMS dashboard",
            inputs=[
                input("dashboard_goal", type=NaturalLanguage, description="看板目标。"),
                input("inventory", type=File | Text, description="prepare 输出或用户提供的 source mapping。"),
                input("target_project", type=Text, description="目标 SLS project。"),
                input("dashboard_name", type=Text, description="目标 dashboardName。"),
                input("write_authorization", type=Text, description="用户对本次 CreateDashboard 或 UpdateDashboard 的明确授权。"),
                input("dashboard_source", type=File | Text | NaturalLanguage, description="SLS Dashboard JSON 或高层需求。", required=False),
                input("max_repair_iterations", type=Text, description="修复循环次数，默认 3。", required=False),
            ],
            outputs=[
                output("dashboard_json", type=Text, description="最终部署使用的 dashboard JSON。"),
                output("local_validation_report", type=Text, description="本地 JSON 解析和 lint 证据；validator 不是官方 schema。"),
                output("deploy_result", type=Text, description="CreateDashboard 或 UpdateDashboard 的结果。"),
                output("readback_dashboard", type=Text, description="GetDashboard 读回的当前云端结构。"),
                output("feedback_loop_report", type=Text, description="diff、query probe、修复循环和剩余问题。"),
            ],
            workflow=[
                step("read_model", "读取 aliyun-cms-dashboard-use 中的 references，确认部署、读回和修复循环规则。"),
                step("generate_dashboard", "基于 inventory、dashboard_goal 和 chart-shape-registry 生成 SLS Dashboard JSON；只使用 registry/index/model 中声明并验证过的 chart type 和 datasource 子集。", reads=["dashboard_goal", "inventory", "dashboard_source"], writes=["dashboard_json"]),
                step(
                    "validate_dashboard",
                    f"""
                    写入前必须本地 JSON 解析和 lint。使用 {call_script(
                        "../aliyun-cms-dashboard-use/scripts/validate_sls_dashboard.py",
                        how="from the host project root, run python3 -m json.tool <dashboard.json> and python3 skills/aliyun-cms-dashboard-use/scripts/validate_sls_dashboard.py <dashboard.json>",
                        expect="JSON syntax is valid and local lint has no ERROR output; WARN output is reviewed, not treated as official rejection",
                        on_failure="修复 dashboard_json；仍失败则停止真实写入",
                    )}。
                    """,
                    reads=["dashboard_json"],
                    writes=["local_validation_report"],
                ),
                step(
                    "confirm_write_scope",
                    f"""
                    在真实写入前确认授权只覆盖本次目标 project 和 dashboardName。使用 {call_human(
                        "confirm_dashboard_write",
                        how="展示 target_project、dashboard_name、操作类型 create/update、主要 chart 数量和风险；确认 write_authorization 是否明确覆盖本次写入",
                        expect="明确授权或拒绝",
                        on_failure="停止部署并返回 dry-run 结果",
                    )}。
                    """,
                    reads=["write_authorization", "target_project", "dashboard_name"],
                    ask_user="确认是否对指定 project/dashboardName 执行真实 create 或 update。",
                ),
                step(
                    "deploy_dashboard",
                    f"""
                    执行真实写入。使用 {call_tool(
                        "shell",
                        how="运行 aliyun sls CreateDashboard 或 UpdateDashboard，传入目标 project、dashboardName、region 和已校验 dashboard JSON；命令参数以当前 aliyun sls help 为准",
                        expect="API 成功或结构化错误",
                        on_failure="记录错误码、错误消息和是否可修复，不自动删除 dashboard",
                    )}。
                    """,
                    reads=["dashboard_json", "target_project", "dashboard_name", "write_authorization"],
                    writes=["deploy_result"],
                ),
                step(
                    "read_back_dashboard",
                    f"""
                    写入后读回云端结构。使用 {call_tool(
                        "shell",
                        how="运行 aliyun sls GetDashboard --project <target_project> --dashboardName <dashboard_name> --region <region>",
                        expect="readback dashboard JSON",
                        on_failure="记录读回失败；部署结果不得视为已审查通过",
                    )}。
                    """,
                    reads=["deploy_result"],
                    writes=["readback_dashboard"],
                ),
                step("inspect_and_repair", "比较本地 JSON 与读回结构，检查 chart 类型、数量、source id、layout、query 保留情况和代表性 query 数据；最多修复并重试 max_repair_iterations 次。", reads=["dashboard_json", "readback_dashboard"], writes=["feedback_loop_report"]),
            ],
            description="明确授权后部署、读回并检查。",
            forbidden=["delete without separate explicit authorization", "write without local validation"],
        ),
    ],
    default="dry_run",
    selection="没有明确 write_authorization 时必须选择 dry_run；只有用户明确授权 create/update 指定 project/dashboardName 时才选择 deploy。",
)

decision_rules([
    when("公共资源目录 ../aliyun-cms-dashboard-use 缺失", then="提示先安装 aliyun-cms-dashboard-use，再运行本 Skill"),
    when("输入已经是 SLS Dashboard JSON", then="直接做本地 lint/语义校验，必要时按 inventory 修复 source 字段"),
    when("输入不是 SLS Dashboard JSON 且不是高层需求", then="停止并要求提供 SLS Dashboard JSON 或明确 dashboard_goal/inventory；不做第三方 dashboard 自动转换"),
    when("dashboard_source 是高层需求", then="根据 inventory 和 chart-shape-registry 选择已验证的 SLS chart type 并生成 SLS Dashboard JSON，缺少 source 或 query 时返回 needs-prepare"),
    when("未明确授权真实写入", then="输出 dry-run 包，不调用 CreateDashboard 或 UpdateDashboard"),
    when("用户要求 delete", then="要求单独明确授权，并说明 DeleteDashboard 不属于默认 create/update 闭环"),
    when("读回结构与本地结构不一致", then="记录 diff，能安全修复则修复重试；不能修复则停止并报告阻塞原因"),
])

quality_bar(
    must=[
        "真实写入前必须有 write_authorization、target_project 和 dashboard_name。",
        "真实写入前必须通过 python3 -m json.tool，并运行 aliyun-cms-dashboard-use 中的 validate_sls_dashboard.py；validator 的 WARN 需复核，ERROR 才阻塞写入。",
        "生成或选择 chart type 前必须读取 chart-shape-registry.json 或 references/index.md，不要从图表英文名猜 API type。",
        "deploy 后必须 GetDashboard 读回并审查，不能只以 API 成功作为完成。",
        "feedback_loop_report 必须记录生成、校验、部署、读回、修复和剩余风险。",
        "最多按 max_repair_iterations 修复重试，默认 3 次。",
        "不打印 secret、Cookie 或 token。",
        "如果 aliyun-cms-dashboard-use 未安装，必须报告公共资源缺失并停止。",
    ],
    should=[
        "优先直接生成 SLS Dashboard JSON，而不是依赖浏览器导入。",
        "把 dashboard JSON、readback JSON 和验证报告保存为可追溯产物。",
        "对代表性 query 做数据探测并记录 result count。",
    ],
    must_not=[
        "不要在 dry_run 模式调用 CreateDashboard、UpdateDashboard 或 DeleteDashboard。",
        "不要删除 dashboard，除非用户对 DeleteDashboard 单独授权。",
        "不要自动转换第三方 dashboard JSON。",
        "不要依赖浏览器 Cookie 或控制台内部接口作为主部署路径。",
    ],
)

examples([
    example(
        user="根据这个 inventory 生成一个 SLS Dashboard JSON，先不要部署",
        expected_behavior="选择 dry_run，读取 aliyun-cms-dashboard-use model，生成 dashboard JSON，运行 json.tool 和 validate_sls_dashboard.py，输出 dry-run 包，不调用云端写入 API。",
        input_files=["../aliyun-cms-dashboard-use/examples/minimal-inventory.json"],
        output="dashboard_json",
    ),
    example(
        user="我授权你把这个 dashboard 更新到 project x 的 dashboard-y",
        expected_behavior="选择 deploy，确认授权范围，校验 JSON，通过 aliyun sls UpdateDashboard 写入，GetDashboard 读回，检查结构和代表性查询，输出 feedback_loop_report。",
        output="feedback_loop_report",
    ),
])
```
