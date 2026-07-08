# 流图

Official doc: https://help.aliyun.com/zh/sls/flow-chart/

## Use When

- You need a theme-river or centered stacked-area view.
- You want to show how multiple categories contribute to a changing total over time.
- You care about relative composition and motion more than exact point values.

## Expected Data Shape

- Time field, category field, numeric value.
- Example shape: `__time__`, `request_method`, `pv`.
- Keep category count bounded; too many categories make the river unreadable.

## Important Options

- Time-series mode and x-axis time formatting.
- Maximum category count.
- Graph type alternatives may overlap with line, area, column, and cross-table views.

## JSON/API Notes

- Observed API type: `aggpro`.
- Observed through Chrome UI chart picker item `流图Pro`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- The chart reference name is flow, but the observed Dashboard API type is `aggpro`.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "flow"`.

## TypeScript Shape

```ts
type AggProConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface AggProObservedChart {
  title: string;
  type: "aggpro";
  display: AggProObservedDisplay;
  search: {
    chartQueries: AggProConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface AggProObservedDisplay {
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
  standardOption?: Record<string, unknown>;
  tooltipOption?: Record<string, unknown>;
  version?: string;
  xAxisOption?: Record<string, unknown>;
  yAxisOption?: Record<string, unknown>;
}
```

## Related Local Docs

- [line.md](line.md)
- [column.md](column.md)
