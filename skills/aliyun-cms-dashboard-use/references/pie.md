# 饼图

Official doc: https://help.aliyun.com/zh/sls/pie-chart/

## Use When

- You need a part-to-whole breakdown with a small number of categories.
- You need browser/device/status-code/service share.
- Use ring chart when total value should remain visible.
- Use rose chart only when category count is larger but still bounded.

## Expected Data Shape

- Category plus numeric value.
- Keep normal pie categories under roughly 10; rose charts can handle more but still become noisy.

## Important Options

- Pie, ring, or Nightingale rose mode.
- Category and numeric value mapping.
- Legend and label placement.
- Color scheme, thresholds, and value mapping.

## JSON/API Notes

- Observed API type: `piepro`.
- Observed through Chrome UI chart picker item `饼图Pro`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- Keep category counts bounded; for high-cardinality outputs prefer table, bar/column, or bar-gauge panels.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "pie"`.

## TypeScript Shape

```ts
type PieProConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface PieProObservedChart {
  title: string;
  type: "piepro";
  display: PieProObservedDisplay;
  search: {
    chartQueries: PieProConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface PieProObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  basicOptions?: Record<string, unknown>;
  displayName?: string;
  graphOptions?: Record<string, unknown>;
  isTimeSeries?: boolean;
  legendOption?: Record<string, unknown>;
  pieDataMode?: string;
  pieOption?: Record<string, unknown>;
  standardOption?: Record<string, unknown>;
  thresholdOption?: Record<string, unknown>;
  tooltipOption?: Record<string, unknown>;
  valueMappingOption?: unknown[];
  version?: string;
  xAxisOption?: Record<string, unknown>;
  yAxisOption?: Record<string, unknown>;
}
```

## Related Local Docs

- [treemap.md](treemap.md)
- [funnel.md](funnel.md)
