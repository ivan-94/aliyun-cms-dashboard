# 雷达图

Official doc: https://help.aliyun.com/zh/sls/radar-chart

## Use When

- You need to compare multiple metrics across the same dimensions.
- You need profile comparison such as request method by total, avg latency, and avg length.

## Expected Data Shape

- Category/dimension field plus multiple numeric columns.
- Example shape: `request_method`, `total`, `avg_time`, `avg_length`.

## Important Options

- Category field and numeric columns.
- Radar shape: polygon or circle.
- Point size and line width.
- Legend position and interaction behavior.

## JSON/API Notes

- Observed API type: `radarchart`.
- Observed through Chrome UI chart picker item `雷达图`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- Keep both category and metric counts small; nested radar option bodies still need more variant sampling.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "radar"`.

## TypeScript Shape

```ts
type RadarChartConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface RadarChartObservedChart {
  title: string;
  type: "radarchart";
  display: RadarChartObservedDisplay;
  search: {
    chartQueries: RadarChartConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface RadarChartObservedDisplay {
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
  radarOption?: Record<string, unknown>;
  standardOption?: Record<string, unknown>;
  thresholdOption?: Record<string, unknown>;
  tooltipOption?: Record<string, unknown>;
  typeOption?: Record<string, unknown>;
  valueMappingOption?: unknown[];
  version?: string;
  xAxisOption?: Record<string, unknown>;
  yAxisOption?: Record<string, unknown>;
}
```

## Related Local Docs

- [scatter.md](scatter.md)
- [treemap.md](treemap.md)
