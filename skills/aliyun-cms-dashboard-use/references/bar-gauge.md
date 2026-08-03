# 计量图

Official doc: https://help.aliyun.com/zh/sls/bar-gauge/

## Use When

- You need a TopN ranking rendered as horizontal bars.
- You need progress-like bars for percentage or quota usage.
- You want a visual ranking that is easier to scan than a table.

## Expected Data Shape

- Label/category plus numeric value.
- For TopN API panels, the label often comes from a Prometheus label such as `rpc` or an SLS SQL category column.
- Keep TopN bounded; use 5 or 10 for dashboard readability.

## Important Options

- Calculation type, show mode, limit count, min rows/item size.
- Gauge title and label visibility.
- Unit and numeric format.
- Unfilled area, gradient/display mode, threshold style.

## JSON/API Notes

- Observed SLS native API type: `burgauge`.
- Observed through Chrome UI chart picker item `计量图Pro`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- The console default read-back type is `burgauge`.
- Observed CMS/Grafana-compatible API type: `bargauge`.
- `bargauge` was confirmed through SLS `GetDashboard` read-back of
  `ai-service-stage1-basic-resource` on 2026-08-03; its display shell uses
  `options` and `panels` rather than the SLS native `burGauge*` option family.
- Keep `burgauge` and `bargauge` as separate registry entries; do not rewrite one
  to the other without matching the dashboard's display and query shape.

## Registry Entry

- Machine-readable native shape: [chart-shape-registry.json](chart-shape-registry.json),
  `chartRef: "bar-gauge"`.
- Machine-readable CMS/Grafana-compatible shape: the same registry,
  `chartRef: "bar-gauge-cms-grafana"`.

## TypeScript Shape

```ts
type BurGaugeConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface BurGaugeObservedChart {
  title: string;
  type: "burgauge";
  display: BurGaugeObservedDisplay;
  search: {
    chartQueries: BurGaugeConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface BurGaugeObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  basicOptions?: Record<string, unknown>;
  burGaugeStylesOption?: Record<string, unknown>;
  burGaugeValueOption?: Record<string, unknown>;
  dataOption?: Record<string, unknown>;
  displayName?: string;
  graphOptions?: Record<string, unknown>;
  isTimeSeries?: boolean;
  legendOption?: Record<string, unknown>;
  standardOption?: Record<string, unknown>;
  thresholdOption?: Record<string, unknown>;
  tooltipOption?: Record<string, unknown>;
  version?: string;
  xAxisOption?: Record<string, unknown>;
  yAxisOption?: Record<string, unknown>;
}
```

## Related Local Docs

- [table.md](table.md)
- [column.md](column.md)
