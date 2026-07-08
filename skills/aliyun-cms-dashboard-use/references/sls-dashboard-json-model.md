# SLS Dashboard JSON Model

This reference describes the project-supported SLS Dashboard JSON lint subset for Alibaba Cloud CMS/SLS dashboard automation.

It is not a full SLS Dashboard schema and is not an official Alibaba Cloud contract. Treat it as a local guardrail for common dashboard shapes; cloud write/read-back and query probes remain the final checks.

## Dashboard

Supported top-level fields:

```json
{
  "dashboardName": "dashboard-example",
  "displayName": "Example Dashboard",
  "description": "",
  "attribute": {
    "type": "grid"
  },
  "charts": []
}
```

Rules:

- `dashboardName` is the stable internal ID in the SLS project.
- `displayName` is user-visible.
- `attribute` may contain normal SLS dashboard JSON values such as strings, numbers, arrays, and objects.
- Cloud read-back may return `charts: []` for an empty dashboard. Generated dashboards should keep `charts` non-empty unless intentionally clearing a dashboard.

## Chart

Supported chart shell:

```json
{
  "title": "panel-example",
  "type": "linepro",
  "action": {},
  "display": {},
  "search": {}
}
```

Supported `type` values and observed display key families live in `chart-shape-registry.json`. Human-oriented chart pages explain intent; the local validator consumes the registry.

Chart `title` is an internal panel ID, not the user-facing title. The Dashboard API rejected mixed-case generated titles during verification, so generated titles should use lowercase letters, digits, hyphens, or underscores, start/end with alphanumeric characters, and stay within 64 characters. User-visible names live in display/basic option fields.

## Layout

Layout lives in `display`:

```json
{
  "xPos": 0,
  "yPos": 0,
  "width": 12,
  "height": 6
}
```

Rules:

- grid width is 24 columns
- `xPos + width <= 24`
- height must be at least 1
- charts must not overlap

## Query Sources

Prometheus queries live in `search.chartQueries[]` and usually include `clusterId`, `regionId`, and a Prometheus datasource UID:

```json
{
  "clusterId": "prometheus-instance-id",
  "datasource": {
    "type": "prometheus",
    "uid": "prometheus-datasource-uid"
  },
  "expr": "sum(rate(http_requests_total[5m]))",
  "format": "time_series",
  "legendFormat": "{{service}}",
  "range": true,
  "refId": "A",
  "regionId": "cn-beijing"
}
```

Rules:

- `row` charts must not contain queries.
- Observed non-row charts must contain at least one query.
- `clusterId` is the CMS/Prometheus instance ID used by CMS2/SLS execution.
- `datasource.uid` is the converted dashboard datasource UID.
- `regionId` must match the target region.
- query probes should be validated before deploy.

SLS metricstore/logstore queries also live in `search.chartQueries[]`, but their execution identity is usually `project` + `logstore` plus a datasource of `metricstore` or `logstore`:

```json
{
  "datasource": {
    "type": "metricstore",
    "uid": "metricstore-source"
  },
  "project": "proj-xtrace-example-cn-beijing",
  "logstore": "metricstore-apm-metrics",
  "query": "topk(10, sum by (rpc) (sum_over_time_lorc(metric[300s])))",
  "tokenQuery": "topk(10, sum by (rpc) (sum_over_time_lorc(metric[300s])))",
  "format": "time_series",
  "legendFormat": "{{rpc}}",
  "range": false,
  "instant": true,
  "queryType": "instant",
  "refId": "A"
}
```

Rules:

- `metricstore` and real-data `logstore` queries should include `project`, `logstore`, `refId`, and at least one of `query`, `tokenQuery`, or `expr`.
- `datasource` may be an object with `type`/`uid`, or a string such as `"metricstore"` in console-copied fragments.
- Do not force `clusterId` or `regionId` on `metricstore`/`logstore` queries.

Console-created placeholder charts often use builtin random data while the user is still configuring a chart:

```json
{
  "datasource": "builtin",
  "name": "A",
  "type": "random_time_line"
}
```

The Dashboard API accepts this shape and it is useful for chart-type exploration. Replace it with a real Prometheus, metricstore, or logstore query when the panel must show real data.

The console default topology chart used a different placeholder:

```json
{
  "datasource": "logstore",
  "name": "A",
  "tokenQuery": ""
}
```

The API accepted that placeholder as part of a generated verification dashboard. The local validator warns on it because topology panels that must show real data should use explicit `project`, `logstore`, and query text.

## Datasource Identity

Track three identities separately when available:

```text
cms_prometheus_instance_id
dashboard_datasource_uid
sls_project_and_logstore
```

Do not assume one datasource identity is enough for every CMS/SLS execution path. After deploy, read the dashboard back and record `chartQueries[].clusterId`, `chartQueries[].datasource.uid`, and `chartQueries[].regionId`.

For SLS metricstore/logstore queries, also record `chartQueries[].project`, `chartQueries[].logstore`, and `chartQueries[].datasource`.
