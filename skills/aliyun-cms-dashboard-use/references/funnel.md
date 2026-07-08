# 漏斗图

Official doc: https://help.aliyun.com/zh/sls/display-query-results-on-a-funnel-chart

## Use When

- You need stage-by-stage conversion or drop-off.
- You need to compare ordered business or request pipeline phases.

## Expected Data Shape

- Ordered stage field and numeric value field.
- Sort stages deliberately in SQL or chart config; unordered stages weaken the chart.

## Important Options

- Stage/category field.
- Numeric value field.
- Label and conversion display options.
- Thresholds and color scheme.

## JSON/API Notes

- Observed API type: `funnelpro`.
- Observed through Chrome UI chart picker item `漏斗图 Pro`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- The observed funnel-specific option key is spelled `funnelGrapOptions` in read-back JSON.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "funnel"`.

## TypeScript Shape

```ts
type FunnelProConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface FunnelProObservedChart {
  title: string;
  type: "funnelpro";
  display: FunnelProObservedDisplay;
  search: {
    chartQueries: FunnelProConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface FunnelProObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  basicOptions?: Record<string, unknown>;
  dataOption?: Record<string, unknown>;
  displayName?: string;
  funnelGrapOptions?: Record<string, unknown>;
  graphOptions?: Record<string, unknown>;
  isTimeSeries?: boolean;
  legendOption?: Record<string, unknown>;
  standardOption?: Record<string, unknown>;
  tooltipOption?: Record<string, unknown>;
  valueMappingOption?: unknown[];
  version?: number;
  xAxisOption?: Record<string, unknown>;
  yAxisOption?: Record<string, unknown>;
  zIndex?: number;
}
```

## Related Local Docs

- [pie.md](pie.md)
- [column.md](column.md)
