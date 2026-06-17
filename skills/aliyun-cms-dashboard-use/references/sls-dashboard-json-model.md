# SLS Dashboard JSON Model

This reference describes the project-supported SLS Dashboard JSON subset for Alibaba Cloud CMS/SLS dashboard automation.

It is not a full SLS Dashboard schema.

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
- `attribute` values are strings.
- `charts` must be non-empty for useful dashboards.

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

Supported `type` values:

- `row`
- `statpro`
- `linepro`
- `tablepro`

## Layout

Layout lives in `display`:

```json
{
  "xPos": 0,
  "yPos": 0,
  "width": 12,
  "height": 6,
  "options": {}
}
```

Rules:

- grid width is 24 columns
- `xPos + width <= 24`
- height must be at least 1
- charts must not overlap

## Prometheus Query

Prometheus queries live in `search.chartQueries[]`:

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
- `statpro`, `linepro`, and `tablepro` charts must contain at least one query.
- `clusterId` is the CMS/Prometheus instance ID used by CMS2/SLS execution.
- `datasource.uid` is the converted dashboard datasource UID.
- `regionId` must match the target region.
- query probes should be validated before deploy.

## Datasource Identity

Track three identities separately when available:

```text
grafana_import_uid
cms_prometheus_instance_id
cms_or_sls_converted_source_id
```

Do not assume a UID observed in Grafana import JSON is enough for CMS/SLS execution. After deploy, read the dashboard back and record `chartQueries[].clusterId`, `chartQueries[].datasource.uid`, and `chartQueries[].regionId`.
