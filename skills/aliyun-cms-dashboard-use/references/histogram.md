# 直方图

Official doc: https://help.aliyun.com/zh/sls/histogram

## Use When

- You need distribution rather than category comparison.
- You need buckets for continuous values such as latency, size, duration, or time intervals.
- You need grouped or stacked bucket distributions.

## Expected Data Shape

- Bucket or time field plus count/value field.
- For time bucket distribution, return bucketed `__time__` and count.
- For continuous values, pre-bucket in SQL or use chart bucket options if verified.

## Important Options

- Direction: vertical or horizontal.
- Histogram coordinate unit size or bucket count.
- Time-series mode, time scale, and time interval.
- Grouping/stacking, line width, opacity, gradient.
- X/Y fields and axis options.

## JSON/API Notes

- Observed API type: `histogram`.
- Observed through Chrome UI chart picker item `直方图`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- The observed distribution-specific option family is `histogramOptions`.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "histogram"`.

## TypeScript Shape

```ts
type HistogramConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface HistogramObservedChart {
  title: string;
  type: "histogram";
  display: HistogramObservedDisplay;
  search: {
    chartQueries: HistogramConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface HistogramObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  basicOptions?: Record<string, unknown>;
  dataOption?: Record<string, unknown>;
  displayName?: string;
  graphOptions?: Record<string, unknown>;
  histogramOptions?: Record<string, unknown>;
  isTimeSeries?: boolean;
  legendOption?: Record<string, unknown>;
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

- [column.md](column.md)
- [scatter.md](scatter.md)
