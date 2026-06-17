---
name: aliyun-cms-dashboard-setup
description: 初始化或检查阿里云 CMS 2.0/SLS Dashboard 自动化环境；当用户要验证 aliyun CLI、cms2/sls 命令、凭证状态、region、workspace 或只读 smoke test 时使用。
---

```python
from skill_contract import *

skill(
    name="aliyun-cms-dashboard-setup",
    purpose="初始化和检查阿里云 CMS 2.0/SLS Dashboard 自动化所需的本地 CLI、凭证状态、region、workspace 和只读 smoke test。",
)

activate_when([
    "用户要求初始化阿里云 CMS 2.0 或 SLS Dashboard 自动化环境",
    "用户要求检查 aliyun CLI、cms2/sls 命令、凭证状态、region 或 workspace 是否可用",
    "用户在创建或维护阿里云看板前要求做环境检查、状态检查或 smoke test",
])

do_not_activate_when([
    "用户要探索具体数据源、指标、label 或 source id；应使用 aliyun-cms-dashboard-prepare",
    "用户要生成、创建、更新、部署或删除 dashboard；应使用 aliyun-cms-dashboard-create-and-deploy",
    "用户只询问普通阿里云 CLI 用法且不涉及 CMS/SLS Dashboard 自动化环境",
])

inputs(
    required=[
        input("region", type=Text, description="目标 region；缺失时从用户上下文或 aliyun profile 推断，仍不确定则询问。"),
    ],
    optional=[
        input("workspace", type=Text, description="可选 CMS 2.0 workspace 名称。", required=False),
        input("allow_install", type=Text, description="用户是否允许安装缺失 CLI 或辅助工具。", required=False),
        input("credential_source", type=Text, description="凭证来源说明；不得要求用户粘贴 secret。", required=False),
    ],
)

outputs(
    required=[
        output("setup_report", type=Text, description="环境检查摘要、可用命令、workspace 可见性和风险。"),
        output("available_commands", type=Text, description="已验证的 aliyun/cms2/sls 命令和版本。"),
        output("workspace_smoke_test", type=Text, description="workspace、prometheus instance 或 dashboard list 的只读 smoke test 结果。"),
    ],
    optional=[
        output("setup_warnings", type=Text, description="权限、版本、缺失工具或未验证项。"),
    ],
)

resources(
    references=[
        reference("../aliyun-cms-dashboard-use/references/workflow-model.md", when="开始环境检查前", read_strategy="on_demand"),
        reference("../aliyun-cms-dashboard-use/references/cli-and-openapi-inventory.md", when="检查 CLI 和 smoke test 命令前", read_strategy="on_demand"),
    ],
)

environment(
    variables=[
        env("ALIBABA_CLOUD_ACCESS_KEY_ID", when="检查环境变量凭证是否存在", required=False, secret=True),
        env("ALIBABA_CLOUD_ACCESS_KEY_SECRET", when="检查环境变量凭证是否存在", required=False, secret=True),
        env("ALIBABA_CLOUD_SECURITY_TOKEN", when="检查临时凭证是否存在", required=False, secret=True),
    ],
    commands=["aliyun", "python3", "rg"],
    dependencies=["jq optional", "uvx optional"],
    network="required",
    filesystem="workspace",
)

decision_rules([
    when("公共资源目录 ../aliyun-cms-dashboard-use 缺失", then="提示先安装 aliyun-cms-dashboard-use，再运行本 Skill"),
    when("region 缺失且无法从上下文或 profile 推断", then="询问用户目标 region"),
    when("aliyun CLI 缺失且 allow_install 未明确允许", then="报告缺失并询问是否安装，不自行安装"),
    when("secret-like 环境变量存在", then="只报告 present，不打印值"),
    when("workspace 未指定", then="列出可见 workspace 并把候选写入 setup_report"),
    when("只读 smoke test 失败", then="记录命令、错误摘要和下一步建议，不继续假装环境可用"),
])

workflow([
    step("read_references", "读取 aliyun-cms-dashboard-use 中的公共 workflow 和 CLI inventory，确认 setup 只做环境检查，不做指标探索或 dashboard 写入。"),
    step(
        "check_cli",
        f"""
        检查本机命令和版本。使用 {call_tool(
            "shell",
            how="运行 aliyun version、python3 --version，并用 command -v 或等价命令检查 rg、jq、uvx 是否存在",
            expect="命令存在性、版本和缺失项",
            on_failure="记录缺失工具并区分必需和可选",
        )}。
        """,
        writes=["available_commands"],
    ),
    step(
        "inspect_cms2_sls",
        f"""
        检查 CMS2 和 SLS 命令面。使用 {call_tool(
            "shell",
            how="运行 aliyun cms2 help、aliyun sls help，必要时运行 aliyun cms2 commands -o json 并搜索 workspace、prometheus、metric promql、sls dashboard 命令",
            expect="可用命令列表或明确错误",
            on_failure="记录 CLI 不支持的命令和替代检查路径",
        )}。
        """,
        reads=["available_commands"],
        writes=["available_commands", "setup_warnings"],
    ),
    step(
        "inspect_credentials",
        "检查 aliyun configure list 和凭证环境变量存在性；只报告 profile、region hint 和 present/missing，不输出任何 secret 值。",
        writes=["setup_report", "setup_warnings"],
    ),
    step(
        "run_read_only_smoke_test",
        f"""
        执行只读 smoke test。使用 {call_tool(
            "shell",
            how="按 region 运行 aliyun cms2 workspace list -o json；如果 workspace 可用，再尝试 prometheus instance list；如果 slsProject 已知，再尝试 aliyun sls ListDashboard",
            expect="可解析的 JSON 或明确权限/参数错误",
            on_failure="记录失败命令、错误摘要和是否阻塞后续 prepare/create-and-deploy",
        )}。
        """,
        reads=["region", "workspace"],
        writes=["workspace_smoke_test", "setup_warnings"],
    ),
    step("report_setup", "输出 setup_report、available_commands、workspace_smoke_test 和 setup_warnings；明确哪些后续 Skill 可以继续，哪些需要用户修复。", writes=["setup_report"]),
])

quality_bar(
    must=[
        "只执行只读检查，不创建、更新或删除云资源。",
        "不打印 AccessKey Secret、SecurityToken、Cookie 或任何 secret-like 值。",
        "CLI 缺失或 smoke test 失败时报告具体失败命令和可行动下一步。",
        "setup_report 明确 region、workspace 候选、CLI 版本和后续是否可进入 prepare。",
        "frontmatter description 不覆盖 prepare 或 create-and-deploy 的触发场景。",
        "如果 aliyun-cms-dashboard-use 未安装，必须报告公共资源缺失并停止。",
    ],
    should=[
        "优先使用 JSON 输出，便于后续 Agent 解析。",
        "把可选工具缺失标为 warning，而不是直接阻塞。",
    ],
    must_not=[
        "不要探索业务指标或生成 dashboard JSON。",
        "不要自行安装工具，除非用户明确允许。",
        "不要使用浏览器 Cookie 或控制台内部接口作为 setup 主路径。",
    ],
)

examples([
    example(
        user="帮我检查一下阿里云云监控看板自动化环境，region 是 cn-beijing",
        expected_behavior="读取 aliyun-cms-dashboard-use 中的 CLI reference，检查 aliyun/cms2/sls 命令、凭证存在性和 workspace list，输出 setup_report，不创建任何 dashboard。",
        output="setup_report",
    ),
])
```
