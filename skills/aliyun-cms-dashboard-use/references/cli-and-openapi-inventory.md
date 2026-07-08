# CLI And OpenAPI Inventory

Use current CLI help before relying on any command shape. Alibaba Cloud CLI and CMS2 command parameters may change.

## Required Local Commands

- `aliyun`
- `python3`
- `rg`

Useful optional commands:

- `jq`
- `uvx`

## Environment And Credentials

Check credential presence without printing secrets:

```bash
aliyun version
aliyun configure list
env | rg '^ALIBABA_CLOUD_(ACCESS_KEY_ID|ACCESS_KEY_SECRET|SECURITY_TOKEN)='
```

When reporting environment status, show only whether a secret-like variable exists. Never print `ALIBABA_CLOUD_ACCESS_KEY_SECRET` or token values.

## CMS2 Discovery

Common read-only discovery commands:

```bash
aliyun cms2 commands -o json
aliyun cms2 workspace list --region <region> -o json
aliyun cms2 prometheus instance list --region <region> --workspace <workspace> -o json
```

PromQL discovery and probing:

```bash
aliyun cms2 metric promql label-values __name__ \
  --region <region> \
  --prometheus-id <prometheusInstanceId> \
  -o json

aliyun cms2 metric promql labels \
  --region <region> \
  --prometheus-id <prometheusInstanceId> \
  --match '<selector_or_metric>' \
  -o json

aliyun cms2 metric promql label-values <label> \
  --region <region> \
  --prometheus-id <prometheusInstanceId> \
  --match '<selector_or_metric>' \
  -o json

aliyun cms2 metric promql series \
  --region <region> \
  --prometheus-id <prometheusInstanceId> \
  --match '<selector>' \
  --start <unix_seconds> \
  --end <unix_seconds> \
  -o json

aliyun cms2 metric promql query \
  --region <region> \
  --prometheus-id <prometheusInstanceId> \
  --query '<promql>' \
  -o json

aliyun cms2 metric promql query-range \
  --region <region> \
  --prometheus-id <prometheusInstanceId> \
  --query '<promql>' \
  --start <unix_seconds> \
  --end <unix_seconds> \
  --step <seconds> \
  -o json
```

CMS meta discovery:

```bash
aliyun cms2 meta namespaces --region <region> -o json
aliyun cms2 meta metrics --region <region> --namespace <namespace> -o json
```

## SLS Dashboard API

SLS Dashboard API is the stable path for converted or directly generated SLS Dashboard JSON:

```bash
aliyun sls ListDashboard --project <slsProject> --region <region>
aliyun sls GetDashboard --project <slsProject> --dashboardName <dashboardName> --region <region>
aliyun sls CreateDashboard --project <slsProject> --body '<dashboard-json>' --region <region>
aliyun sls UpdateDashboard --project <slsProject> --dashboardName <dashboardName> --body '<dashboard-json>' --region <region>
aliyun sls DeleteDashboard --project <slsProject> --dashboardName <dashboardName> --region <region>
```

Create, update, and delete require explicit user authorization.

## OpenAPI Metadata Finding

Alibaba Cloud OpenAPI metadata and SDK models expose only the top-level SLS dashboard model:

```text
dashboardName
displayName
description
attribute
charts[]

chart.title
chart.type
chart.search
chart.display
chart.action
```

The important chart internals, especially `search`, `display`, and `action`, are public `object` or SDK `map` fields. Treat public metadata as top-level evidence, not as a strict local contract for Pro chart internals.

Use `references/chart-shape-registry.json` for observed chart shape facts and `scripts/validate_sls_dashboard.py` for local validation.
