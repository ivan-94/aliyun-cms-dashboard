# Aliyun CMS Dashboard Skills

用于创建和维护阿里云云监控 2.0 / SLS 仪表盘的 Agent Skills 套件。

这套 skills 把看板自动化拆成一个稳定流程：

```text
setup -> prepare -> create-and-deploy
```

适合让 Agent 自动发现阿里云可观测数据源，生成 SLS Dashboard JSON，在本地校验，通过 OpenAPI/CLI 部署，读回线上看板，并在发现问题后进入有限次数的修复循环。

## 安装

使用 `npx skills` 安装全部 skills：

```bash
npx skills add ivan-94/aliyun-cms-dashboard --all
```

本地开发安装：

```bash
git clone git@github.com:ivan-94/aliyun-cms-dashboard.git
cd aliyun-cms-dashboard
npx skills add . --all --copy
```

安装前查看仓库内可用 skills：

```bash
npx skills add ivan-94/aliyun-cms-dashboard --list --full-depth
```

安装后请重启你的 Agent，让它加载新的 skills。

## 包含哪些 Skills

| Skill | 用途 |
| --- | --- |
| `aliyun-cms-dashboard-use` | 套件入口。说明完整工作流，并保存公共 references、schemas、examples 和 validators。 |
| `aliyun-cms-dashboard-setup` | 检查本地 CLI、凭证、region、workspace 可见性和只读 smoke test。 |
| `aliyun-cms-dashboard-prepare` | 发现 workspace、SLS project、Prometheus source、metric、label、series 和 probe 结果。 |
| `aliyun-cms-dashboard-create-and-deploy` | 生成、校验、部署、读回和修复 SLS Dashboard JSON。 |

## 快速开始

让 Agent 从入口 skill 开始执行完整流程：

```text
使用 aliyun-cms-dashboard-use 创建一个阿里云看板。
Region: cn-beijing。
目标：为我的服务创建一个接口 P50/P95 延迟看板。
请从 setup 开始，然后 prepare，最后 create-and-deploy。
在我明确授权前，不要写入云端资源。
```

如果你已经知道要执行哪个阶段，也可以直接调用子 skill：

```text
使用 aliyun-cms-dashboard-setup 检查我的阿里云看板自动化环境是否可用。
```

```text
使用 aliyun-cms-dashboard-prepare 探索 cn-beijing 中 api-prod 服务可用的指标和 source id。
```

```text
使用 aliyun-cms-dashboard-create-and-deploy 根据这个 inventory 生成 SLS Dashboard JSON。只 dry-run，不部署。
```

## 工作流

```mermaid
flowchart LR
  A["setup"] --> B["prepare"]
  B --> C["create-and-deploy"]
  C --> D["读回线上看板"]
  D --> E{"检查通过?"}
  E -- 是 --> F["完成"]
  E -- 否 --> C
```

推荐产物流：

```text
setup_report
-> inventory_json + inventory_report + probe_results
-> dashboard_json + local_validation_report
-> deploy_result + readback_dashboard + feedback_loop_report
```

仓库中的 JSON、inventory 和验证报告应作为 source of truth。云端看板是部署结果，每次写入后都应该读回并与本地预期对比。

## 校验 Dashboard JSON

仓库内提供了一个 SLS Dashboard JSON 子集校验器：

```bash
python3 skills/aliyun-cms-dashboard-use/scripts/validate_sls_dashboard.py \
  skills/aliyun-cms-dashboard-use/examples/minimal-sls-dashboard.json
```

也可以使用 JSON Schema 子集做校验：

```bash
uvx --from check-jsonschema check-jsonschema \
  --schemafile skills/aliyun-cms-dashboard-use/schemas/sls-dashboard-subset.schema.json \
  skills/aliyun-cms-dashboard-use/examples/minimal-sls-dashboard.json
```

## 环境要求

- Node.js 和 `npx`
- Python 3
- 阿里云 CLI：`aliyun`
- 通过本地 profile 或环境变量提供阿里云凭证

不要把 AccessKey Secret、SecurityToken、浏览器 Cookie 或控制台登录态粘贴到 prompt 里。相关 skills 只会检查凭证是否存在，不会打印 secret 值。

## 仓库结构

```text
skills/
  aliyun-cms-dashboard-use/
    SKILL.md
    examples/
    references/
    schemas/
    scripts/
  aliyun-cms-dashboard-setup/
  aliyun-cms-dashboard-prepare/
  aliyun-cms-dashboard-create-and-deploy/
```

公共工作流说明、schema、示例和校验脚本都放在 `aliyun-cms-dashboard-use` 中。这样子 skills 可以保持自包含，同时避免不可安装的共享目录。

## License

暂未指定 License。
