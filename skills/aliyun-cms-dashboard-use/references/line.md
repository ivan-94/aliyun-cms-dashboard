# 线图

Official doc: https://help.aliyun.com/zh/sls/line-chart/

## Use When

- You need trends over time, such as QPS, latency, error rate, CPU, memory, queue depth, or pod counts.
- You need to compare one metric across services, endpoints, pods, nodes, or status classes.
- You need thresholds, hover details, or time-range zoom behavior.

## Expected Data Shape

- Time column plus one or more numeric series.
- For PromQL, use range queries and a stable `legendFormat`.
- For SLS SQL, aggregate by time bucket and order by time ascending.

## Important Options

- Line/area rendering, stack mode, point size, line width.
- Legend and tooltip sorting.
- X/Y axis visibility, units, bounds, and labels.
- Thresholds and field-specific overrides.

## JSON/API Notes

- Observed API type: `linepro`.
- Observed through Chrome UI chart picker item `线图Pro`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- For real trend panels, replace the console builtin query with a real time-series query and keep `format: "time_series"`/range semantics in the query layer.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "line"`.

## TypeScript Shape

```ts
type LineProConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface LineProObservedChart {
  title: string;
  type: "linepro";
  display: LineProObservedDisplay;
  search: {
    chartQueries: LineProConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface LineProObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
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

- [histogram.md](histogram.md)
- [flow.md](flow.md)
