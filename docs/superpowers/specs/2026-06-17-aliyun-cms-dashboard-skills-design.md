# 阿里云 CMS/SLS Dashboard Skills 设计

## Source Manifest

### Sources

- 用户目标：将阿里云创建看板、创建仪表盘的工作流提取成通用 Skills，目标项目为 `/Users/ivan/workspace/ai/aliyun-cms-dashboard`。
- 用户确认的拆分：`setup`、`prepare`、`create-and-deploy` 三个 skills。
- 用户约束：使用 `/Users/ivan/.agents/skills/create-dsl-skills/SKILL.md` 创建 DSL-backed Skills，并放在目标项目 `skills/` 目录下。
- Brainstorming 约束：`/Users/ivan/.agents/skills/brainstorming/SKILL.md`，要求先设计、确认、写 spec，再进入实现计划。
- DSL 规范来源：
  - `/Users/ivan/.agents/skills/create-dsl-skills/SKILL.md`
  - `/Users/ivan/.agents/skills/create-dsl-skills/references/contract.pyi`
  - `/Users/ivan/.agents/skills/create-dsl-skills/examples/resources-and-calls.md`
  - `/Users/ivan/.agents/skills/create-dsl-skills/examples/decisions-modes-gates.md`
  - `/Users/ivan/.agents/skills/create-dsl-skills/examples/frontmatter-description.md`
  - `/Users/ivan/.agents/skills/create-dsl-skills/examples/cli-backed-skill.md`
  - `/Users/ivan/.agents/skills/create-dsl-skills/examples/iteration-aggregation.md`
  - `/Users/ivan/.agents/skills/create-dsl-skills/examples/human-review-vocabulary.md`
- 已沉淀的阿里云看板自动化资料：
  - `/Users/ivan/workspace/sharge/ai_glass/docs/observability/cloudmonitor-dashboard-automation.md`
  - `/Users/ivan/workspace/sharge/ai_glass/docs/observability/schema/sls-dashboard-subset.schema.json`
  - `/Users/ivan/workspace/sharge/ai_glass/scripts/observability/validate_sls_dashboard.py`
  - `/Users/ivan/workspace/sharge/ai_glass/docs/observability/import-runs/20260617-ai-service-prod-interface-p50-p95/converted-sls-dashboard.json`
- 全局交接规范：
  - `/Users/ivan/.agents/docs/agents/workflows.md`
  - `/Users/ivan/.agents/docs/agents/handoff-policy.md`
- 当前目标项目状态：`/Users/ivan/workspace/ai/aliyun-cms-dashboard` 是空仓库，只有 `.gitignore` 和空 `.claude/` 目录，`main` 分支尚无提交。

### Produced Artifacts

- 本设计文档：`docs/superpowers/specs/2026-06-17-aliyun-cms-dashboard-skills-design.md`

### Key Decisions

- 采用一个套件入口 Skill 加三个执行子 Skill：`aliyun-cms-dashboard-use`、`setup`、`prepare`、`create-and-deploy`。
- 通用资料集中放在可安装的 `aliyun-cms-dashboard-use` Skill 目录下，而不是不可安装的 `skills/shared/`。
- 三个执行子 Skill 通过 sibling 路径引用 `aliyun-cms-dashboard-use` 中的 references、schema、script 和 examples，避免重复复制。
- 初始只支持已验证的 SLS Dashboard 子集：`row`、`statpro`、`linepro`、`tablepro` 和 Prometheus `chartQueries`。
- 真实云端写入必须显式授权；默认 dry-run 或只读检查。

### Verification Evidence

- 已读取目标项目结构和 git 状态。
- 已读取 `brainstorming` 与 `create-dsl-skills` 的主要规范和相关 examples。
- 已在来源项目中验证过 SLS Dashboard schema 子集与 `validate_sls_dashboard.py` 能通过真实 converted dashboard。

### Open Questions / Risks

- 安装时应把 `aliyun-cms-dashboard-use` 和需要的执行子 Skill 一起安装，否则子 Skill 会缺公共资源。
- 是否要把四个 Skill 发布为用户级 skills，还是只作为仓库内 skills 供后续手动安装。
- 阿里云 CLI 和 CMS2 命令参数可能随版本变化；Skill 必须要求 Agent 先跑 `help` 或 `commands` 确认当前接口。

## Goal

把阿里云 CMS 2.0 / SLS Dashboard 的看板自动化流程做成通用 Agent Skill 包。它不耦合 `ai-service`、具体 workspace、具体 region、具体指标名或具体 dashboard，而是提供一套可迁移的方法论：

```text
setup -> prepare -> create-and-deploy
```

`aliyun-cms-dashboard-use` 是推荐入口，负责解释和路由三段式工作流；三个执行子 Skill 也可以被直接触发。

## Non-Goals

- 不把 AI Service 的具体指标、PromQL、source id 或 dashboardName 写死进 Skill。
- 不实现完整 Grafana 到 SLS Dashboard 的通用转换器。
- 不依赖浏览器 Cookie 或控制台内部接口作为主路径。
- 不在未授权时创建、更新或删除云上 dashboard。
- 不使用不可安装的 `skills/shared/` 目录。

## Target Layout

```text
skills/
  aliyun-cms-dashboard-use/
    SKILL.md
    references/
      workflow-model.md
      cli-and-openapi-inventory.md
      sls-dashboard-json-model.md
      validation-and-feedback-loop.md
    schemas/
      sls-dashboard-subset.schema.json
    scripts/
      validate_sls_dashboard.py
    examples/
      minimal-inventory.json
      minimal-sls-dashboard.json
  aliyun-cms-dashboard-setup/
    SKILL.md
  aliyun-cms-dashboard-prepare/
    SKILL.md
  aliyun-cms-dashboard-create-and-deploy/
    SKILL.md
```

`aliyun-cms-dashboard-use` 是公共资源安装单元。安装执行子 Skill 时应同时安装它。

## Skill: aliyun-cms-dashboard-use

Purpose: 作为套件入口，说明 `setup -> prepare -> create-and-deploy` 的串联方式，并承载公共 references、schema、validator 和 examples。

Activation examples:

- 用户要求用整套阿里云 CMS Dashboard Skills 从零创建或维护看板。
- 用户要求了解三个子 Skill 如何串联。
- 用户需要公共 CLI/OpenAPI、SLS Dashboard JSON 模型或校验资料。

Outputs:

- `workflow_route`: 推荐的子 Skill 顺序。
- `handoff_context`: 传给下一步的输入和阻塞项。
- `common_reference_summary`: 公共资料说明。

## Skill: aliyun-cms-dashboard-setup

Purpose: 初始化和检查阿里云 CMS/SLS Dashboard 自动化环境。

Activation examples:

- 用户要求初始化阿里云 CMS 2.0 dashboard 自动化环境。
- 用户要求检查 `aliyun cms2`、`aliyun sls`、凭证、region、workspace 是否可用。
- 用户在创建看板前要求做环境状态检查或 smoke test。

Inputs:

- `region`: 目标 region，可由用户指定或从 CLI/profile 推断。
- `workspace`: 可选 CMS 2.0 workspace。
- `allow_install`: 是否允许安装缺失 CLI/辅助工具。
- `credential_source`: 可选说明，不能要求用户粘贴 secret。

Outputs:

- `setup_report`: 环境检查结果。
- `available_commands`: 已验证命令和版本。
- `workspace_smoke_test`: workspace/project/dashboard list 的最小查询结果。
- `setup_warnings`: 权限、版本、缺失工具或未验证项。

Workflow:

1. 检查本机 `aliyun`、`python3`、`jq`、`uvx` 等命令。
2. 检查 `aliyun cms2`、`aliyun sls` 是否存在，并读取 `help` 或 `commands`。
3. 检查认证状态，只报告存在性和 profile，不打印 secret。
4. 查询 workspace、Prometheus instance、SLS dashboard list 做 smoke test。
5. 输出 setup report，供 prepare 和 create-and-deploy 读取。

Safety:

- 不输出 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`。
- 不创建或删除任何云资源。
- 安装 CLI 或依赖前必须有用户授权。

## Skill: aliyun-cms-dashboard-prepare

Purpose: 根据用户目标探索可用数据源、指标、label 和 source id，产出 dashboard inventory。

Activation examples:

- 用户要求“看食材”或探索阿里云云监控可用数据。
- 用户想知道某个服务、环境或资源有哪些 Prometheus/SLS/CMS 指标可用。
- 用户要求为后续看板创建准备 inventory 或 probe 结果。

Inputs:

- `dashboard_goal`: 用户的观测目标。
- `region`、`workspace`: 目标范围。
- `hints`: 可选 service/env/resource/namespace/metric hint。
- `time_range`: 探测时间窗，默认可从 15m、1h、6h、24h 逐步扩大。
- `setup_report`: 可选 setup 产物；缺失时先做轻量 CLI 检查。

Outputs:

- `inventory_json`: 机器可读素材清单。
- `inventory_report`: 人类可读素材报告。
- `source_mapping`: Grafana import uid、CMS Prometheus instance id、SLS/CMS converted source id 的映射。
- `metric_candidates`: 候选 metric、label、series。
- `probe_results`: PromQL/SQL/SPL 探测结果和 keep/drop/needs-review 决策。

Workflow:

1. 读取 setup report 或执行轻量环境确认。
2. 列 workspace 和 workspace 对应 SLS project。
3. 列 Prometheus instance、SLS project/store、CMS meta namespace/metric。
4. 根据用户目标搜索 metric name、label name、label value、series。
5. 对候选查询执行 `query` 或 `query-range`。
6. 记录 result count、sample labels、sample values、warnings。
7. 输出 inventory，不创建 dashboard。

Decision Rules:

- 指标 24 小时无数据时标记 `drop` 或 `needs-review`，不要悄悄放进正式 dashboard。
- CLI 参数不确定时先跑 `help` 或 `commands`。
- 发现多个可能 source 时记录候选和证据，不用猜一个。

## Skill: aliyun-cms-dashboard-create-and-deploy

Purpose: 基于 inventory 创建、校验、部署并审查阿里云 SLS/CMS Dashboard。

Activation examples:

- 用户要求创建或更新阿里云 CMS/SLS dashboard。
- 用户要求把 dashboard JSON 部署到云上并读回检查。
- 用户要求根据 inventory 和看板目标生成 SLS Dashboard JSON。
- 用户要求执行“创建 -> 部署 -> 检查 -> 修复 -> 再部署”的闭环。

Inputs:

- `dashboard_goal`: 看板目标。
- `inventory`: prepare 输出或用户提供的 source mapping。
- `dashboard_source`: 可选 SLS Dashboard JSON、Grafana JSON 或高层需求。
- `target_project`: SLS project。
- `dashboard_name`: 新建或更新的 dashboardName。
- `write_authorization`: 真实 create/update/delete 的明确授权。
- `max_repair_iterations`: 默认 3。

Outputs:

- `dashboard_json`: 生成或修复后的 dashboard JSON。
- `local_validation_report`: JSON、schema、语义校验结果。
- `deploy_result`: dry-run 或真实部署结果。
- `readback_dashboard`: `GetDashboard` 读回产物。
- `feedback_loop_report`: diff、query probe、修复循环和剩余问题。

Workflow:

1. 读取 inventory 和 `aliyun-cms-dashboard-use` 中的 JSON model。
2. 生成 SLS Dashboard JSON；若输入是 Grafana JSON，只转换受支持子集。
3. 执行本地 JSON/schema/语义校验。
4. 未授权时输出 dry-run 包并停止云端写入。
5. 已授权时调用 `aliyun sls CreateDashboard` 或 `UpdateDashboard`。
6. 调用 `GetDashboard` 读回，比较 source/current。
7. 对关键 query 做数据探测，检查无数据、source id 错误和结构丢失。
8. 失败时最多修复和重试 3 次；仍失败则输出阻塞原因。

Safety:

- 没有 `write_authorization` 不执行真实写入。
- 删除 dashboard 需要额外明确授权，不能由 update 流程隐式触发。
- 不读取浏览器 Cookie，不依赖控制台内部接口作为主路径。

## Common References

以下 reference 放在 `aliyun-cms-dashboard-use/references/`，供入口 Skill 和三个子 Skill 使用。

### workflow-model.md

解释三段式流程、阶段输入输出和 source of truth：

```text
setup report -> inventory/probe results -> dashboard source/json -> deployed dashboard -> read-back evidence
```

仓库里的 inventory、generator/source JSON 和验证记录是 source of truth；云上 dashboard 是部署产物；read-back JSON 是审查证据。

### cli-and-openapi-inventory.md

记录通用发现命令和公开 OpenAPI 结论：

- `aliyun cms2 workspace list`
- `aliyun cms2 prometheus instance list`
- `aliyun cms2 metric promql labels`
- `aliyun cms2 metric promql label-values`
- `aliyun cms2 metric promql series`
- `aliyun cms2 metric promql query`
- `aliyun cms2 metric promql query-range`
- `aliyun cms2 meta namespaces`
- `aliyun cms2 meta metrics`
- `aliyun sls ListDashboard`
- `aliyun sls GetDashboard`
- `aliyun sls CreateDashboard`
- `aliyun sls UpdateDashboard`
- `aliyun sls DeleteDashboard`

同时说明：阿里云公开 dashboard/chart schema 只到顶层，`search/display/action` 是 object/map，不能替代本项目子集 schema。

### sls-dashboard-json-model.md

记录支持的 SLS Dashboard JSON 子集：

- dashboard: `dashboardName`、`displayName`、`description`、`attribute`、`charts`
- chart: `title`、`type`、`search`、`display`、`action`
- supported chart types: `row`、`statpro`、`linepro`、`tablepro`
- Prometheus query: `search.chartQueries[]`
- layout: `display.xPos/yPos/width/height`
- source identity: `clusterId + datasource.uid + regionId`

### validation-and-feedback-loop.md

定义部署反馈循环：

```text
generate
-> local validate
-> dry-run or deploy
-> read back
-> inspect shape/diff/query data
-> repair
-> redeploy
-> record
```

失败分类包括 schema 不支持、source id 不存在、PromQL 无数据、权限不足、云端读回结构不一致。

## Common Scripts And Schemas

`aliyun-cms-dashboard-use/schemas/sls-dashboard-subset.schema.json` 从已验证的 schema 初版复制而来。它是项目支持子集，不是 SLS 全量 schema。

`aliyun-cms-dashboard-use/scripts/validate_sls_dashboard.py` 从已验证脚本复制而来。它不依赖第三方库，检查：

- 必填字段。
- unknown keys。
- chart type 白名单。
- row 不能有 query，非 row 必须有 query。
- Prometheus datasource shape。
- 24 列 grid 越界和重叠。
- chart title 重复。

`aliyun-cms-dashboard-use/examples/minimal-sls-dashboard.json` 应作为脚本 fixture，确保 validator 有稳定样本。

## Mechanical Validation

每个 Skill 写入后运行：

```bash
python3 /Users/ivan/.agents/skills/create-dsl-skills/scripts/validate_contract.py \
  /Users/ivan/workspace/ai/aliyun-cms-dashboard/skills/<skill-name> \
  --examples
```

dashboard validator 写入后运行：

```bash
python3 skills/aliyun-cms-dashboard-use/scripts/validate_sls_dashboard.py \
  skills/aliyun-cms-dashboard-use/examples/minimal-sls-dashboard.json
```

如果存在 `uvx`，可选运行 JSON Schema 校验：

```bash
uvx --from check-jsonschema check-jsonschema \
  --schemafile skills/aliyun-cms-dashboard-use/schemas/sls-dashboard-subset.schema.json \
  skills/aliyun-cms-dashboard-use/examples/minimal-sls-dashboard.json
```

## Implementation Plan Shape

后续实现应分成小步：

1. 创建 `aliyun-cms-dashboard-use` 的公共 references、schema、script、examples 和 `SKILL.md`。
2. 创建 `aliyun-cms-dashboard-setup/SKILL.md` 并机械校验。
3. 创建 `aliyun-cms-dashboard-prepare/SKILL.md` 并机械校验。
4. 创建 `aliyun-cms-dashboard-create-and-deploy/SKILL.md` 并机械校验。
5. 跑 `aliyun-cms-dashboard-use` validator fixture。
6. 做语义自检：frontmatter 是否比 activate_when 更宽、四个 Skill 是否重复定义行为、是否存在 `skills/shared` 依赖。

## Acceptance Criteria

- 四个 Skill 都是 DSL-backed `SKILL.md`。
- 四个 Skill 都位于目标项目 `skills/` 目录下。
- 公共资料只在 `aliyun-cms-dashboard-use` 中维护一份。
- 每个 Skill 的 frontmatter description 能独立触发正确场景。
- 每个 Skill 的 contract 只使用 `contract.pyi` 中存在的 DSL API。
- 三个 Skill 的输入输出能通过文件产物衔接。
- 安装执行子 Skill 时，需同时安装 `aliyun-cms-dashboard-use`，其公共资源路径在仓库内可解析。
- `aliyun-cms-dashboard-use` validator 能通过 minimal fixture。
- 真实云端写入路径有明确授权 gate。
