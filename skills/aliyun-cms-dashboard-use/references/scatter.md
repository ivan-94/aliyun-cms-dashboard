# 散点图

Official doc: https://help.aliyun.com/zh/sls/scatter-chart

## Use When

- You need to inspect the relationship between two variables.
- You need anomaly clusters or bubble scatter by category/size.
- Example: average request time by time bucket, with point size as request count.

## Expected Data Shape

- X field, Y field, optional category field, optional point size field.
- Example shape: `time`, `duration`, `request_method`, `pv`.

## Important Options

- X-axis field.
- Y-axis field.
- Category column.
- Point size column.
- Thresholds, axis labels, legend, and tooltip.

## JSON/API Notes

- Observed API type: `scatterchart`.
- Observed through Chrome UI chart picker item `散点图`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- The observed option family for point rendering is `scatterGraphOptions`.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "scatter"`.

## TypeScript Shape

```ts
type ScatterChartConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface ScatterChartObservedChart {
  title: string;
  type: "scatterchart";
  display: ScatterChartObservedDisplay;
  search: {
    chartQueries: ScatterChartConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface ScatterChartObservedDisplay {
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
  scatterGraphOptions?: Record<string, unknown>;
  standardOption?: Record<string, unknown>;
  version?: string;
  xAxisOption?: Record<string, unknown>;
  yAxisOption?: Record<string, unknown>;
}
```

## Related Local Docs

- [line.md](line.md)
- [radar.md](radar.md)
