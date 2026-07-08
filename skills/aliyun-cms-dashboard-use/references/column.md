# 柱状图

Official doc: https://help.aliyun.com/zh/sls/column-chart

## Use When

- You need category comparison, TopN ranking, or grouped/stacked category metrics.
- Use vertical columns for category comparison.
- Use horizontal bars for TopN or long labels.

## Expected Data Shape

- Category field plus one or more numeric values.
- Example shape: `request_url`, `pv`.
- For grouped/stacked charts, return one category column and multiple numeric value columns or a category dimension with value.

## Important Options

- Direction: vertical column or horizontal bar.
- Grouping/stacking behavior.
- Legend, tooltip sorting, axis labels, units, and thresholds.
- Field overrides for color and display names.

## JSON/API Notes

- Observed API type: `barpro`.
- Observed through Chrome UI chart picker item `柱状图 Pro`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- The chart reference name is column, but the observed Dashboard API type is `barpro`.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "column"`.

## TypeScript Shape

```ts
type BarProConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface BarProObservedChart {
  title: string;
  type: "barpro";
  display: BarProObservedDisplay;
  search: {
    chartQueries: BarProConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface BarProObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  barOptions?: Record<string, unknown>;
  basicOptions?: Record<string, unknown>;
  dataOption?: Record<string, unknown>;
  displayName?: string;
  graphOptions?: Record<string, unknown>;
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

- [bar-gauge.md](bar-gauge.md)
- [histogram.md](histogram.md)
