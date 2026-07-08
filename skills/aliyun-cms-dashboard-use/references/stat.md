# 统计图

Official doc: https://help.aliyun.com/zh/sls/single-value-chart/

## Use When

- You need a large KPI number: total requests, current QPS, avg latency, error count, error rate, active pods.
- You need several compact single-value tiles from one or multiple queries.
- You need optional trend sparkline or comparison value.

## Expected Data Shape

- One or more numeric values.
- For a single KPI, return a single row/single numeric column or a PromQL instant result.
- For multiple values, keep labels stable and set display fields explicitly.

## Important Options

- Show mode: calculated value or all values.
- Calculation function such as last not null, max, min, avg, sum.
- Layout orientation, min item width/height.
- Text mode, color mode, graph mode, thresholds, value mapping.

## JSON/API Notes

- Observed API type: `statpro`.
- Observed through Chrome UI chart picker item `统计图Pro`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- For real KPI panels, prefer real instant or reduced range queries instead of the console builtin sample query.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "stat"`.

## TypeScript Shape

```ts
type StatProConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface StatProObservedChart {
  title: string;
  type: "statpro";
  display: StatProObservedDisplay;
  search: {
    chartQueries: StatProConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface StatProObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  basicOptions?: Record<string, unknown>;
  dataOption?: Record<string, unknown>;
  displayName?: string;
  graphOptions?: Record<string, unknown>;
  isTimeSeries?: boolean;
  legendOption?: Record<string, unknown>;
  standardOption?: Record<string, unknown>;
  statStyleOptions?: Record<string, unknown>;
  statValueOption?: Record<string, unknown>;
  thresholdOption?: Record<string, unknown>;
  tooltipOption?: Record<string, unknown>;
  version?: string;
  xAxisOption?: Record<string, unknown>;
  yAxisOption?: Record<string, unknown>;
}
```

## Related Local Docs

- [bar-gauge.md](bar-gauge.md)
- [line.md](line.md)
