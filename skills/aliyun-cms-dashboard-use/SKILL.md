---
name: aliyun-cms-dashboard-use
description: 使用阿里云 CMS 2.0/SLS Dashboard Skills 套件；当用户要串联 setup、prepare、create-and-deploy，或需要公共工作流、CLI/OpenAPI、SLS Dashboard JSON 模型和校验资料时使用。
---

```python
from skill_contract import *

skill(
    name="aliyun-cms-dashboard-use",
    purpose="作为阿里云 CMS 2.0/SLS Dashboard Skill 套件入口，说明 setup、prepare、create-and-deploy 的串联方式，并承载公共 references、chart shape registry、validator 和 examples。",
)

activate_when([
    "用户要求使用阿里云 CMS Dashboard Skills 套件完成端到端工作流",
    "用户要求了解 setup、prepare、create-and-deploy 三个子 Skill 如何串联",
    "用户需要阿里云 CMS/SLS Dashboard 自动化的公共工作流、CLI/OpenAPI、JSON 模型或校验资料",
])

do_not_activate_when([
    "用户只要求执行环境检查；可直接使用 aliyun-cms-dashboard-setup",
    "用户只要求探索数据源、指标或 label；可直接使用 aliyun-cms-dashboard-prepare",
    "用户只要求生成、部署或修复 dashboard；可直接使用 aliyun-cms-dashboard-create-and-deploy",
    "用户询问非阿里云 CMS/SLS Dashboard 的普通可观测实践",
])

inputs(
    required=[
        input("dashboard_workflow_goal", type=NaturalLanguage, description="用户想完成的阿里云 CMS/SLS Dashboard 工作流目标。"),
    ],
    optional=[
        input("region", type=Text, description="目标 region。", required=False),
        input("workspace", type=Text, description="目标 CMS 2.0 workspace。", required=False),
        input("dashboard_goal", type=NaturalLanguage, description="具体看板目标。", required=False),
        input("known_inventory", type=File | Text, description="已有 inventory 或 source mapping。", required=False),
        input("write_authorization", type=Text, description="真实 create/update/delete 的明确授权。", required=False),
    ],
)

outputs(
    required=[
        output("workflow_route", type=Text, description="应执行的子 Skill 顺序和每一步需要的输入输出。"),
        output("handoff_context", type=Text, description="传给下一个子 Skill 的上下文、文件、命令或阻塞项。"),
    ],
    optional=[
        output("common_reference_summary", type=Text, description="公共 references、chart shape registry、validator 或 examples 的使用说明。"),
    ],
)

resources(
    scripts=[
        script(
            "scripts/validate_sls_dashboard.py",
            when="create-and-deploy 或人工流程需要对 SLS Dashboard JSON 做本地 lint 时",
            interface="python3 scripts/validate_sls_dashboard.py [--mode generated|readback] <dashboard.json>",
            run_help_first=True,
            black_box=True,
            requires=["python3"],
            outputs=["local_validation_report"],
        ),
    ],
    references=[
        reference("references/workflow-model.md", when="解释套件阶段和产物交接时", read_strategy="on_demand"),
        reference("references/cli-and-openapi-inventory.md", when="解释 CLI/OpenAPI 发现路径时", read_strategy="on_demand"),
        reference("references/sls-dashboard-json-model.md", when="解释 SLS Dashboard JSON 子集时", read_strategy="on_demand"),
        reference("references/chart-shape-registry.json", when="需要机器可读 chart ref、API type、display key 和 query placeholder 外形时", read_strategy="on_demand"),
        reference("references/index.md", when="选择或实现具体 SLS 统计图表类型时", read_strategy="on_demand"),
        reference("references/validation-and-feedback-loop.md", when="解释本地校验、部署、读回和修复循环时", read_strategy="on_demand"),
    ],
    assets=[
        asset("references/chart-shape-registry.json", when="需要生成器、validator 或下游 Agent 消费的图表外形 registry 时"),
        asset("examples/minimal-inventory.json", when="需要 inventory 示例时"),
        asset("examples/minimal-sls-dashboard.json", when="需要 Prometheus dashboard 示例或 validator fixture 时"),
    ],
)

environment(
    variables=[
        env("ALIBABA_CLOUD_ACCESS_KEY_ID", when="子 Skill 需要通过 aliyun CLI 查询或写入阿里云资源", required=False, secret=True),
        env("ALIBABA_CLOUD_ACCESS_KEY_SECRET", when="子 Skill 需要通过 aliyun CLI 查询或写入阿里云资源", required=False, secret=True),
        env("ALIBABA_CLOUD_SECURITY_TOKEN", when="子 Skill 使用临时凭证", required=False, secret=True),
    ],
    commands=["aliyun", "python3", "rg"],
    dependencies=["jq optional", "uvx optional"],
    network="required",
    filesystem="workspace",
)

decision_rules([
    when("用户从零开始或环境未知", then="先路由到 aliyun-cms-dashboard-setup，再把 setup_report 交给 prepare"),
    when("已有 setup_report 但没有 inventory", then="路由到 aliyun-cms-dashboard-prepare"),
    when("已有 inventory 且未授权真实写入", then="路由到 aliyun-cms-dashboard-create-and-deploy 的 dry_run 模式"),
    when("已有 inventory 且用户明确授权 create/update 指定 project/dashboardName", then="路由到 aliyun-cms-dashboard-create-and-deploy 的 deploy 模式"),
    when("用户只要公共规范或命令说明", then="读取本 Skill references 并返回 common_reference_summary，不调用子 Skill"),
])

workflow([
    step("read_workflow_model", "读取 workflow-model.md，确认 setup -> prepare -> create-and-deploy 的阶段边界和产物交接。"),
    step("classify_entry_point", "根据用户已有信息判断从 setup、prepare 还是 create-and-deploy 开始。", reads=["dashboard_workflow_goal", "known_inventory", "write_authorization"], writes=["workflow_route"]),
    step(
        "route_setup",
        f"""
        当环境未知或用户要求初始化时，使用 {call_skill(
            "aliyun-cms-dashboard-setup",
            how="执行环境检查，产出 setup_report、available_commands 和 workspace_smoke_test",
            mode="delegate",
            expect="setup_report with no secrets printed",
            on_failure="停止后续写入路径，并把环境阻塞项写入 handoff_context",
        )}。
        """,
        when="需要环境检查",
        writes=["handoff_context"],
    ),
    step(
        "route_prepare",
        f"""
        当需要发现素材时，使用 {call_skill(
            "aliyun-cms-dashboard-prepare",
            how="根据 dashboard_goal、region、workspace 和 setup_report 发现 source、metric、label 和 probe 结果",
            mode="delegate",
            expect="inventory_json, inventory_report, probe_results",
            on_failure="停止 dashboard 生成路径，并写明缺失素材或权限问题",
        )}。
        """,
        when="需要 inventory 或 probe 结果",
        writes=["handoff_context"],
    ),
    step(
        "route_create_and_deploy",
        f"""
        当已有 inventory 且需要生成或部署 dashboard 时，使用 {call_skill(
            "aliyun-cms-dashboard-create-and-deploy",
            how="根据 inventory 和 dashboard_goal 生成 SLS Dashboard JSON；没有 write_authorization 时 dry-run，有明确授权时 deploy 并读回检查",
            mode="delegate",
            expect="dashboard_json, lint report, deploy/read-back evidence when authorized",
            on_failure="返回 lint 或 deployment 阻塞原因",
        )}。
        """,
        when="需要生成、校验、部署或修复 dashboard",
        writes=["handoff_context"],
    ),
    step("report_route", "输出 workflow_route 和 handoff_context；明确下一步应调用哪个子 Skill，以及需要传递哪些文件或结果。", writes=["workflow_route", "handoff_context"]),
])

quality_bar(
    must=[
        "清楚说明 setup、prepare、create-and-deploy 的顺序、输入输出和跳过条件。",
        "公共 references、chart shape registry、script 和 examples 只在本 Skill 目录内维护一份。",
        "路由到真实写入路径前必须确认 write_authorization 由 create-and-deploy 处理。",
        "不打印或要求用户粘贴 AccessKey Secret、token 或 Cookie。",
        "不把本 Skill 当成直接写云端的执行器；真实写入由 create-and-deploy 完成。",
    ],
    should=[
        "用户只问方法论时，只返回 workflow_route 和 common_reference_summary。",
        "用户要端到端执行时，按已有产物从正确阶段开始，避免重复 setup 或 prepare。",
    ],
    must_not=[
        "不要创建、更新或删除 dashboard。",
        "不要复制子 Skill 的完整工作流细节；这里只做路由和公共资料入口。",
        "不要依赖不可安装的 skills/shared 目录。",
    ],
)

examples([
    example(
        user="我想用这套阿里云看板 skills 从零创建一个应用看板，应该怎么跑？",
        expected_behavior="说明先运行 setup，再把 setup_report 给 prepare，最后把 inventory 给 create-and-deploy；没有写入授权时 create-and-deploy 只 dry-run。",
        output="workflow_route",
    ),
    example(
        user="我已经有 inventory 了，帮我生成 dashboard JSON 但不要部署",
        expected_behavior="直接路由到 aliyun-cms-dashboard-create-and-deploy dry_run，并提示使用本 Skill 中的 validator 进行本地 lint；validator 不是官方 schema。",
        output="handoff_context",
    ),
])
```
